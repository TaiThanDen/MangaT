#!/usr/bin/env python3
"""MangaT - Respan Native Vision Client.

Calls Respan Gateway (https://gateway.respan.ai/v1/) with native multimodal vision models
(e.g., gemma-4-26b-a4b-it) to inspect, transcribe, and translate manga images directly.
"""

from __future__ import annotations

import argparse
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import random
from typing import Any, Dict, List, Optional, Tuple
import urllib.error
import urllib.request
import concurrent.futures

from respan_image_read import RefuseRedirect

DEFAULT_BASE_URL = "https://gateway.respan.ai/v1"
DEFAULT_MODEL = "gemma-4-26b-a4b-it"  # Hoặc qwen3.7-flash
DEFAULT_PROMPT = (
    "Đọc và trích xuất toàn bộ lời thoại và văn bản trong trang manga này theo đúng "
    "thứ tự đọc từ phải sang trái, trên xuống dưới. "
    "Phân biệt rõ lời thoại của từng bóng thoại và các chữ hiệu ứng âm thanh (SFX)."
)
MAX_IMAGE_SIZE_BYTES = 20 * 1024 * 1024  # 20 MiB


def load_env(env_path: Optional[Path] = None) -> None:
    """Load key-value pairs from .env into os.environ if not already present."""
    candidate_paths: List[Path] = []
    if env_path:
        candidate_paths.append(env_path)
    else:
        cwd_env = Path.cwd() / ".env"
        repo_env = Path(__file__).resolve().parent.parent / ".env"
        home_env = Path.home() / ".env"
        for p in (cwd_env, repo_env, home_env):
            if p not in candidate_paths:
                candidate_paths.append(p)

    for p in candidate_paths:
        if p.is_file():
            try:
                for line in p.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if line.startswith("export "):
                        line = line[7:].strip()
                    if "=" in line:
                        key, val = line.split("=", 1)
                        key = key.strip()
                        val = val.strip().strip("'\"")
                        if key.startswith("RESPAN_") and val:
                            os.environ.setdefault(key, val)
                break
            except OSError:
                pass


def detect_mime(data: bytes, path: Path) -> str:
    """Detect image MIME type from magic header or file extension."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
        return "image/gif"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"

    raise ValueError(f"Định dạng ảnh không được hỗ trợ: {path.name}")


def read_image(image_path: Path) -> bytes:
    if not image_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file ảnh: {image_path}")

    with image_path.open("rb") as f:
        data = f.read(MAX_IMAGE_SIZE_BYTES + 1)

    if not data:
        raise ValueError(f"File ảnh rỗng: {image_path}")
    if len(data) > MAX_IMAGE_SIZE_BYTES:
        raise ValueError(
            f"Kích thước ảnh vượt quá giới hạn 20 MiB: {image_path} ({len(data)} bytes)"
        )

    return data


def encode_image(image_path: Path) -> Tuple[str, str]:
    data = read_image(image_path)
    mime = detect_mime(data, image_path)
    b64 = base64.b64encode(data).decode("ascii")
    data_url = f"data:{mime};base64,{b64}"
    return mime, data_url


def call_respan_vision(
    image_path: Path,
    prompt: str,
    api_key: str,
    model: str = DEFAULT_MODEL,
    base_url: str = DEFAULT_BASE_URL,
    max_tokens: int = 1536,
    reasoning_effort: Optional[str] = "none",
    max_retries: int = 3,
    initial_backoff: float = 2.0,
    expected_image_sha256: Optional[str] = None,
) -> Dict[str, Any]:
    """Call Respan chat completions with native image_url vision payload."""
    if not api_key:
        raise ValueError("Chưa thiết lập RESPAN_API_KEY. Vui lòng cấu hình trong file .env")

    image_bytes = read_image(image_path)
    image_sha256 = hashlib.sha256(image_bytes).hexdigest()
    if expected_image_sha256 is not None and expected_image_sha256 != image_sha256:
        raise ValueError("Image changed after batch planning")
    mime = detect_mime(image_bytes, image_path)
    data_url = f"data:{mime};base64," + base64.b64encode(image_bytes).decode("ascii")
    endpoint = base_url.rstrip("/") + "/chat/completions"

    payload: Dict[str, Any] = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        ],
        "max_tokens": max_tokens,
    }
    if reasoning_effort is not None:
        payload["reasoning_effort"] = reasoning_effort

    req_data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "MangaT-Native-Vision/1.0",
    }

    backoff = initial_backoff
    last_err: Optional[Exception] = None

    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(endpoint, data=req_data, headers=headers, method="POST")
        try:
            with urllib.request.build_opener(RefuseRedirect()).open(req, timeout=90) as resp:
                raw = resp.read(4 * 1024 * 1024 + 1)
            if len(raw) > 4 * 1024 * 1024:
                raise ValueError("Respan response exceeds size limit")
            data = json.loads(raw.decode("utf-8"))
            choice = data["choices"][0]
            msg = choice.get("message", {})
            content = msg.get("content") or ""
            if (not isinstance(content, str) or not content.strip()
                    or choice.get("finish_reason") != "stop"):
                raise ValueError("Respan returned empty or incomplete transcription")
            usage = data.get("usage", {})
            return {
                "success": True,
                "image": str(image_path),
                "model": data.get("model", model),
                "content": content,
                "image_sha256": image_sha256,
                "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                "response_id": data.get("id"),
                "human_approved": False,
                "usage": usage,
                "finish_reason": choice.get("finish_reason"),
            }
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in {429, 500, 502, 503, 504}:
                if attempt < max_retries:
                    retry_after = exc.headers.get("Retry-After", "") if exc.headers else ""
                    if retry_after.isdecimal() and int(retry_after) > 60:
                        raise RuntimeError(f"Respan HTTP {exc.code}; retry deferred") from None
                    time.sleep(max(backoff, int(retry_after) if retry_after.isdecimal() else 0)
                               + random.uniform(0, 0.5))
                    backoff *= 2.0
                    continue
            raise RuntimeError(f"Respan API lỗi HTTP {exc.code}") from None
        except (urllib.error.URLError, TimeoutError) as exc:
            last_err = exc
            if attempt < max_retries:
                time.sleep(backoff)
                backoff *= 2.0
                continue
            raise RuntimeError(f"Lỗi kết nối tới Respan Gateway: {exc}") from exc
        except Exception as exc:
            raise RuntimeError(f"Lỗi không xác định khi gọi Respan: {exc}") from exc

    raise RuntimeError(f"Gọi Respan API thất bại sau {max_retries} lần thử: {last_err}")


def run_batch(
    image_paths: List[Path], prompt: str, api_key: str, model: str, base_url: str,
    max_tokens: int, workers: int, output_path: Optional[Path],
    reasoning_effort: Optional[str] = "none", *, skip_existing: bool = False,
    max_requests: int = 30, attempts: int = 3,
) -> int:
    """Read images in parallel and append complete, resumable evidence records."""
    if skip_existing and output_path is None:
        raise ValueError("--skip-existing requires --output")
    settings = [base_url.rstrip("/"), model, prompt, max_tokens, reasoning_effort]
    config_hash = hashlib.sha256(json.dumps(settings).encode()).hexdigest()
    if output_path and any(output_path.resolve() == p.resolve() or
                           (output_path.exists() and p.exists() and output_path.samefile(p))
                           for p in image_paths):
        raise ValueError("Output cannot be an input image")
    out_file = output_path.open("a+", encoding="utf-8") if output_path else None
    try:
        if out_file:
            fcntl.flock(out_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if out_file:
            # Drop only a torn final append, under the same exclusive lock.
            with output_path.open("r+b") as raw:
                size = raw.seek(0, os.SEEK_END)
                if size:
                    raw.seek(size - 1)
                    if raw.read(1) != b"\n":
                        end = size
                        while end:
                            start = max(0, end - 8192)
                            raw.seek(start)
                            index = raw.read(end - start).rfind(b"\n")
                            if index >= 0:
                                end = start + index + 1
                                break
                            end = start
                        raw.seek(end)
                        try:
                            json.loads(raw.read())
                        except (ValueError, UnicodeError):
                            raw.truncate(end)
                        else:
                            raw.write(b"\n")
        completed = set()
        if out_file and skip_existing:
            out_file.seek(0)
            for line in out_file:
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError("Invalid JSONL checkpoint record")
                if (row.get("request_config_sha256") == config_hash
                        and row.get("success") is True and row.get("finish_reason") == "stop"
                        and isinstance(row.get("content"), str) and row["content"].strip()):
                    completed.add((row.get("image"), row.get("image_sha256")))

        def write(result):
            if out_file:
                out_file.write(json.dumps(result, ensure_ascii=False) + "\n")
                out_file.flush()
            name = Path(result["image"]).name
            print(f"{name}: {'OK' if result['success'] else result['error']}")

        jobs, seen = [], set()
        failures = 0
        for path in image_paths:
            path = path.resolve()
            if path in seen:
                continue
            seen.add(path)
            try:
                data = read_image(path)
                detect_mime(data, path)
                image_hash = hashlib.sha256(data).hexdigest()
            except (ValueError, OSError) as exc:
                write({"image": str(path), "success": False, "error": str(exc),
                       "human_approved": False})
                failures += 1
                continue
            if (str(path), image_hash) not in completed:
                jobs.append((path, image_hash))
        quota = max_requests // attempts
        deferred = max(0, len(jobs) - quota)

        def worker(job):
            path, image_hash = job
            start = time.monotonic()
            try:
                result = call_respan_vision(
                    path, prompt, api_key, model, base_url, max_tokens, reasoning_effort,
                    max_retries=attempts, expected_image_sha256=image_hash,
                )
            except (ValueError, OSError, RuntimeError) as exc:
                result = {"success": False, "image": str(path), "error": str(exc),
                          "human_approved": False, "image_sha256": image_hash}
            result.update(request_config_sha256=config_hash, requested_model=model,
                          elapsed_sec=round(time.monotonic() - start, 2))
            return result

        print(f"Batch: {min(quota, len(jobs))} images, {deferred} deferred by request limit")
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
            scheduled = iter(jobs[:quota])
            pending = {executor.submit(worker, job) for _, job in zip(range(workers), scheduled)}
            while pending:
                done, pending = concurrent.futures.wait(
                    pending, return_when=concurrent.futures.FIRST_COMPLETED)
                for future in done:
                    result = future.result()
                    write(result)
                    failures += not result["success"]
                    job = next(scheduled, None)
                    if job is not None:
                        pending.add(executor.submit(worker, job))
        if out_file:
            os.fsync(out_file.fileno())
        return 1 if failures else (3 if deferred else 0)
    finally:
        if out_file:
            out_file.close()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="MangaT Native Vision CLI - Gọi trực tiếp Native Vision của Gemma-4-26B qua Respan"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--image", "-i", type=Path, help="Đường dẫn tới 1 file ảnh cần đọc")
    group.add_argument(
        "--dir", "-d", type=Path, help="Đường dẫn thư mục chứa nhiều ảnh manga để xử lý hàng loạt"
    )
    group.add_argument(
        "--list", "-l", type=Path, help="File text chứa danh sách đường dẫn ảnh (mỗi dòng 1 ảnh)"
    )

    parser.add_argument(
        "--prompt", "-p", default=DEFAULT_PROMPT, help="Câu lệnh prompt yêu cầu model xử lý ảnh"
    )
    parser.add_argument(
        "--model", "-m", default=None, help=f"Tên model trên Respan (mặc định: {DEFAULT_MODEL})"
    )
    parser.add_argument(
        "--output", "-o", type=Path, help="File .jsonl để ghi kết quả (chỉ định cho batch mode)"
    )
    parser.add_argument(
        "--workers", "-w", type=int, default=3, help="Số worker song song khi chạy batch (mặc định: 3)"
    )
    parser.add_argument(
        "--reasoning-effort",
        choices=["none", "low", "medium", "high"],
        default=None,
        help="Mức độ suy luận (mặc định: none để nhận kết quả trực tiếp)",
    )
    parser.add_argument(
        "--max-tokens", type=int, default=1536, help="Số lượng token tối đa trả về (mặc định: 1536)"
    )
    parser.add_argument("--env-file", type=Path, help="Chỉ định file .env riêng biệt")

    parser.add_argument("--skip-existing", action="store_true")
    parser.add_argument("--recursive", action="store_true")
    parser.add_argument("--max-requests", type=int, default=30, help="Batch request ceiling, including retries")
    parser.add_argument("--attempts", type=int, default=3, help="Maximum attempts per image")
    args = parser.parse_args()
    if not 1 <= args.workers <= 32 or not 1 <= args.attempts <= 5 or not 1 <= args.max_tokens <= 8192:
        parser.error("workers must be 1–32, attempts 1–5, and max-tokens 1–8192")
    if args.max_requests < args.attempts:
        parser.error("--max-requests must cover at least one image with retries")
    if args.recursive and not args.dir:
        parser.error("--recursive requires --dir")
    if args.skip_existing and (not args.output or args.image):
        parser.error("--skip-existing requires a batch with --output")

    # Nạp cấu hình từ .env
    load_env(args.env_file)

    api_key = os.environ.get("RESPAN_API_KEY", "").strip()
    if not api_key or api_key == "YOUR_RESPAN_API_KEY_HERE":
        print(
            "❌ LỖI: Chưa có RESPAN_API_KEY!\n"
            "👉 Hãy mở file .env và điền API key của bạn vào:\n"
            "   RESPAN_API_KEY=respan-...\n",
            file=sys.stderr,
        )
        return 1

    base_url = os.environ.get("RESPAN_BASE_URL", DEFAULT_BASE_URL).strip()
    model = args.model or os.environ.get("RESPAN_MODEL", DEFAULT_MODEL).strip()
    reasoning_effort = (
        args.reasoning_effort or os.environ.get("RESPAN_REASONING_EFFORT", "none").strip()
    )

    # Chế độ 1 ảnh lẻ
    if args.image:
        print(f"🔍 Đang phân tích ảnh: {args.image}")
        print(f"🤖 Model: {model} | Gateway: {base_url} | Reasoning: {reasoning_effort}")
        t0 = time.monotonic()
        try:
            res = call_respan_vision(
                image_path=args.image,
                prompt=args.prompt,
                api_key=api_key,
                model=model,
                base_url=base_url,
                max_tokens=args.max_tokens,
                reasoning_effort=reasoning_effort,
                max_retries=args.attempts,
            )
            elapsed = round(time.monotonic() - t0, 2)
            print(f"\n=== KẾT QUẢ TỪ NATIVE VISION CỦA {res['model']} ({elapsed}s) ===")
            print(res["content"])
            print("=" * 60)
            if res.get("usage"):
                print(f"Tokens sử dụng: {res['usage']}")
            return 0
        except Exception as exc:
            print(f"\n❌ LỖI: {exc}", file=sys.stderr)
            return 1

    # Chế độ nhiều ảnh (Batch)
    image_paths: List[Path] = []
    if args.dir:
        if not args.dir.is_dir():
            print(f"❌ Thư mục không tồn tại: {args.dir}", file=sys.stderr)
            return 1
        valid_exts = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
        for f in sorted(args.dir.rglob("*") if args.recursive else args.dir.iterdir()):
            if f.is_file() and f.suffix.lower() in valid_exts:
                image_paths.append(f)
    elif args.list:
        if not args.list.is_file():
            print(f"❌ File danh sách không tồn tại: {args.list}", file=sys.stderr)
            return 1
        for line in args.list.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                p = Path(line)
                image_paths.append(p)

    if not image_paths:
        print("❌ Không tìm thấy ảnh hợp lệ nào để xử lý.", file=sys.stderr)
        return 1

    return run_batch(
        image_paths=image_paths,
        prompt=args.prompt,
        api_key=api_key,
        model=model,
        base_url=base_url,
        max_tokens=args.max_tokens,
        workers=args.workers,
        output_path=args.output,
        skip_existing=args.skip_existing,
        max_requests=args.max_requests,
        attempts=args.attempts,
        reasoning_effort=reasoning_effort,
    )


if __name__ == "__main__":
    raise SystemExit(main())
