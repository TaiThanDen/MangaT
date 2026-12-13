import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np
from PIL import Image
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFileDialog, QHBoxLayout, QLabel,
                             QProgressBar, QPushButton, QVBoxLayout, QWidget)

from desktop_qt_ui.mangat_art_repair import (
    configured_repair_provider, context_box, local_patch, match_and_repair_seam, match_reference,
    read_rgb, recover_source_art, redraw_with_transition,
)
from desktop_qt_ui.mangat_store import database, settings_dir


class Selection(QLabel):
    def point(self, event):
        p = event.position()
        pic = self.pixmap()
        h, w = self.owner.mask.shape
        if pic.isNull():
            return None
        x = (p.x()-(self.width()-pic.width())/2)*w/pic.width()
        y = (p.y()-(self.height()-pic.height())/2)*h/pic.height()
        return (int(x), int(y)) if 0 <= x < w and 0 <= y < h else None

    def mousePressEvent(self, event):
        point = self.point(event)
        if point is None or self.owner.future:
            return
        self.owner.preview = None
        self.owner.status.setText("Đã chọn vùng. Bấm Sửa tự động để xử lý.")
        mode = self.owner.mode.currentIndex()
        if mode == 0:
            self.anchor = point
            self.start_pos = event.position()
            flood = self.owner.base.copy()
            area = np.zeros((flood.shape[0]+2, flood.shape[1]+2), np.uint8)
            cv2.floodFill(flood, area, point, 0, (15,)*3, (15,)*3,
                          cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8))
            self.owner.mask[:] = area[1:-1, 1:-1]
        else:
            self.last = point
            self.stroke(point)
        self.owner.draw()

    def stroke(self, point):
        cv2.line(self.owner.mask, self.last, point, 255 if self.owner.mode.currentIndex()==1 else 0,
                 max(5, min(self.owner.mask.shape)//70))
        self.last = point

    def mouseMoveEvent(self, event):
        point = self.point(event)
        if not event.buttons() or point is None or self.owner.future:
            return
        if getattr(self, "last", None) is not None:
            self.stroke(point)
        elif getattr(self, "anchor", None) is not None and (event.position()-self.start_pos).manhattanLength() >= 5:
            self.owner.mask.fill(0)
            cv2.rectangle(self.owner.mask, self.anchor, point, 255, cv2.FILLED)
        else:
            return
        self.owner.draw()

    def mouseReleaseEvent(self, event):
        self.last = self.anchor = None


class Repair(QDialog):
    def __init__(self, reader):
        super().__init__(reader)
        self.reader = reader
        self.index = reader.index
        self.chapter = reader.chapter_id
        self.language = reader.version.currentData()
        self.old = reader.saved_translation_paths(self.chapter, self.language).get(self.index)
        self.source = read_rgb(reader.pages[self.index])
        self.base = read_rgb(self.old) if self.old else self.source
        if self.base.shape != self.source.shape:
            raise ValueError("Kích thước bản nguồn và bản dịch khác nhau.")
        self.mask = np.zeros(self.base.shape[:2], np.uint8)
        self.preview = self.reference = self.future = None
        self.completion = self.show_patch
        self.job = uuid4().hex
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.setWindowTitle("Vẽ lại vùng tranh")
        layout = QVBoxLayout(self)
        self.canvas = Selection()
        self.canvas.owner = self
        self.canvas.setFixedSize(680, 580)
        self.canvas.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.canvas)
        self.status = QLabel("Bấm vào vùng hỏng hoặc kéo để khoanh vùng.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.hide()
        layout.addWidget(self.progress)

        def row(parent, actions):
            line = QHBoxLayout()
            parent.addLayout(line)
            buttons = []
            for title, action in actions:
                control = QPushButton(title)
                control.clicked.connect(lambda _, fn=action: self.run(fn))
                line.addWidget(control)
                buttons.append(control)
            return buttons

        self.auto_button, self.before_button, self.save_button = row(layout, [
            ("Sửa tự động", self.repair_automatically),
            ("Xem trước khi sửa", self.before), ("Áp dụng", self.save),
        ])
        self.auto_button.setDefault(True)

        advanced_toggle = QPushButton("Tùy chọn nâng cao")
        advanced_toggle.setCheckable(True)
        layout.addWidget(advanced_toggle)
        self.advanced = QWidget()
        detail = QVBoxLayout(self.advanced)
        detail.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.advanced)
        self.advanced.hide()

        self.mode = QComboBox()
        self.mode.addItems(["Chọn vùng bằng bấm hoặc kéo", "Tô thêm", "Bớt vùng"])
        detail.addWidget(self.mode)
        row(detail, [("Từ bản nguồn", lambda: self.show_patch(self.source)),
                     ("Tìm ảnh qua extension", self.search), ("Mở ảnh đối chiếu", self.pick),
                     ("Ghép ảnh", self.match)])
        row(detail, [("Ghép ảnh và vá mép bằng LaMa", self.match_with_lama), ("Vá bằng LaMa cục bộ", self.local)])
        self.provider = QComboBox()
        self.provider.addItems(["Tự chọn kết nối API ảnh", "OpenAI · API ảnh", "Gemini · API ảnh"])
        detail.addWidget(self.provider)
        self.context = QCheckBox("Gửi thêm hai trang trước và một trang sau nếu có")
        detail.addWidget(self.context)
        self.connect_edges = QCheckBox("Nối nét ở mép vùng chọn")
        self.connect_edges.setChecked(True)
        self.connect_edges.setToolTip("Cho AI sửa thêm một dải hẹp quanh vùng chọn để nối nét và chuyển sắc độ.")
        detail.addWidget(self.connect_edges)
        row(detail, [("Vẽ bằng AI", self.generate)])
        advanced_toggle.toggled.connect(self.toggle_advanced)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(500)
        self.draw()

    def toggle_advanced(self, expanded):
        self.advanced.setVisible(expanded)
        if not expanded:
            self.mode.setCurrentIndex(0)
            self.adjustSize()

    def refresh_actions(self):
        busy = self.future is not None
        self.progress.setVisible(busy)
        self.auto_button.setEnabled(not busy and bool(self.mask.any()))
        self.before_button.setVisible(self.preview is not None)
        self.save_button.setVisible(self.preview is not None)
        self.before_button.setEnabled(not busy)
        self.save_button.setEnabled(not busy)
        self.advanced.setEnabled(not busy)

    def draw(self):
        self.refresh_actions()
        image = self.preview
        if image is None:
            image = self.base.copy()
            if self.mask.any():
                image[self.mask == 0] //= 2
        h, w = image.shape[:2]
        pix = QPixmap.fromImage(QImage(image.data, w, h, image.strides[0], QImage.Format.Format_RGB888))
        self.canvas.setPixmap(pix.scaled(self.canvas.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                         Qt.TransformationMode.SmoothTransformation))

    def run(self, action):
        try:
            if self.future:
                return
            context_box(self.mask)
            action()
        except Exception as exc:
            self.status.setText(str(exc))
        finally:
            self.refresh_actions()

    def before(self):
        preview = self.preview
        self.preview = self.base
        self.draw()
        self.preview = preview
        QTimer.singleShot(1200, self.draw)

    def show_patch(self, patch):
        self.show_preview(np.where(self.mask[:,:,None] > 0, patch, self.base))

    def show_preview(self, image, reason=""):
        self.preview = image
        self.draw()
        self.status.setText(f"{reason} Chọn Áp dụng để lưu." if reason else "Bản xem trước. Chọn Áp dụng để lưu.")

    def pick(self):
        path, _ = QFileDialog.getOpenFileName(self, "Ảnh đối chiếu", "", "Images (*.png *.jpg *.jpeg *.webp)")
        if path:
            self.reference = read_rgb(path)
            self.status.setText(Path(path).name)

    def match(self):
        if self.reference is None:
            raise ValueError("Hãy chọn ảnh đối chiếu.")
        self.future = self.pool.submit(match_reference, self.source, self.reference, self.mask.copy())

    def match_with_lama(self):
        if self.reference is None:
            raise ValueError("Hãy chọn ảnh đối chiếu.")
        config = self.reader.logic.config_service.get_config()
        self.future = self.pool.submit(
            asyncio.run, match_and_repair_seam(self.source, self.base, self.reference, self.mask.copy(), config),
        )
        self.status.setText("Đang căn ảnh đối chiếu và vá mép bằng LaMa…")

    def local(self):
        config = self.reader.logic.config_service.get_config()
        self.future = self.pool.submit(asyncio.run, local_patch(self.source, self.mask.copy(), config))
        self.status.setText("Đang vá bằng LaMa trên CPU…")

    def repair_automatically(self):
        source_preview = recover_source_art(self.source, self.base, self.mask)
        if source_preview is not None:
            self.show_preview(source_preview, "Đã lấy lại nét từ bản nguồn.")
            return
        self.generate()

    def generate(self):
        refs = [] if self.reference is None else [self.reference]
        if self.context.isChecked():
            refs.extend(read_rgb(self.reader.pages[i]) for i in (self.index-2,self.index-1,self.index+1)
                        if 0 <= i < len(self.reader.pages))
        chosen = [None, "openai_renderer", "gemini_renderer"][self.provider.currentIndex()]
        config = self.reader.logic.config_service.get_config()
        selection = self.mask.copy()
        feather = self.connect_edges.isChecked()

        async def render():
            provider = chosen or configured_repair_provider(config)
            preview = await redraw_with_transition(
                config, provider, self.source, self.base, selection, refs, feather=feather,
            )
            label = "OpenAI" if provider == "openai_renderer" else "Gemini"
            return preview, f"{label} đã tạo bản xem trước."

        self.future = self.pool.submit(asyncio.run, render())
        self.completion = lambda result: self.show_preview(*result)
        self.status.setText("Đang vẽ lại bằng API ảnh đã cấu hình…")

    def search(self):
        x,y,r,b = context_box(self.mask)
        folder = settings_dir()/"art-search"
        folder.mkdir(parents=True, exist_ok=True)
        image = Image.fromarray(self.source[y:b,x:r])
        image.thumbnail((760,760))
        image.save(folder/(self.job+".jpg"), quality=80)
        (folder/"active").write_text(self.job, encoding="ascii")
        self.status.setText("Mở tiện ích MangaT và chọn Tìm ảnh đối chiếu.")

    def poll(self):
        if self.future and self.future.done():
            done, self.future = self.future, None
            show, self.completion = self.completion, self.show_patch
            try:
                show(done.result())
            except Exception as exc:
                self.status.setText(str(exc))
            self.refresh_actions()
        path = settings_dir()/"art-search"/(self.job+".result")
        if path.is_file():
            try:
                self.reference = read_rgb(path)
                if self.future is None:
                    self.status.setText("Đã nhận ảnh đối chiếu. Bấm Sửa tự động để dùng ảnh làm tham chiếu.")
            except Exception as exc:
                self.status.setText(str(exc))
            finally:
                path.unlink(missing_ok=True)

    def save(self):
        if self.preview is None:
            raise ValueError("Hãy tạo bản xem trước.")
        if not self.old:
            name, _ = QFileDialog.getSaveFileName(self, "Xuất bản vẽ lại", "trang-ve-lai.png", "PNG (*.png)")
            if name:
                if Path(name).resolve() in {Path(p).resolve() for p in self.reader.pages}:
                    raise ValueError("Hãy chọn tệp mới để giữ bản nguồn.")
                Image.fromarray(self.preview).save(name)
                self.accept()
            return
        old = Path(self.old)
        out = old.with_name(f"{old.stem}.repair-{self.job}.png")
        from manga_translator.utils.path_manager import find_json_path
        meta = old.with_suffix(".lettering.json")
        if not meta.exists():
            meta = find_json_path(self.reader.pages[self.index])
        try:
            Image.fromarray(self.preview).save(out)
            if meta:
                raw = json.loads(Path(meta).read_text(encoding="utf-8"))
                data = raw if "regions" in raw else next(iter(raw.values()))
                data.update(last_output_path=str(out), prior_lettering_output=str(old))
                out.with_suffix(".lettering.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            with database() as db:
                if db.execute("UPDATE translations SET path=? WHERE chapter=? AND language=? AND page=? AND path=?",
                              (str(out),self.chapter,self.language,self.index,str(old))).rowcount != 1:
                    raise ValueError("Bản dịch đã thay đổi.")
        except Exception:
            out.unlink(missing_ok=True)
            out.with_suffix(".lettering.json").unlink(missing_ok=True)
            raise
        self.accept()

    def done(self, result):
        self.timer.stop()
        self.pool.shutdown(wait=False, cancel_futures=True)
        folder = settings_dir()/"art-search"
        for ext in (".jpg", ".result"):
            (folder/(self.job+ext)).unlink(missing_ok=True)
        super().done(result)
