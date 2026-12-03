import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import respan_vision as vision


class VisionBatchTest(unittest.TestCase):
    @patch("respan_vision.urllib.request.build_opener")
    def test_resume_only_reuses_matching_complete_results(self, opener):
        def response(*args, **kwargs):
            return io.BytesIO(json.dumps({"choices": [{
                "message": {"content": "ĐÓ LÀ"}, "finish_reason": "stop",
            }]}).encode())

        send = opener.return_value.open
        send.side_effect = response
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "line.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\nimage")
            output = Path(temp) / "output.jsonl"

            def batch(prompt):
                return vision.run_batch([path], prompt, "test", "model",
                                        vision.DEFAULT_BASE_URL, 128, 1, output,
                                        skip_existing=True, attempts=1, max_requests=1)

            self.assertEqual(batch("read"), 0)
            with output.open("ab") as f:
                f.write(b'{"partial":"\xc3')
            self.assertEqual(batch("read"), 0)
            self.assertEqual(send.call_count, 1)
            self.assertEqual(batch("read unchanged"), 0)
            path.write_bytes(path.read_bytes() + b"changed")
            self.assertEqual(batch("read unchanged"), 0)
            self.assertEqual(send.call_count, 3)
            self.assertEqual(len(output.read_text().splitlines()), 3)

    @patch("respan_vision.urllib.request.build_opener")
    def test_truncation_and_reasoning_do_not_become_transcription(self, opener):
        for message, reason in [
            ({"content": "partial"}, "length"),
            ({"reasoning_content": "speculation"}, "stop"),
        ]:
            opener.return_value.open.return_value = io.BytesIO(json.dumps({
                "choices": [{"message": message, "finish_reason": reason}],
            }).encode())
            with patch("respan_vision.read_image", return_value=b"\x89PNG\r\n\x1a\nimage"):
                with self.assertRaisesRegex(RuntimeError, "empty or incomplete"):
                    vision.call_respan_vision(Path("line.png"), "read", "test")


if __name__ == "__main__":
    unittest.main()
