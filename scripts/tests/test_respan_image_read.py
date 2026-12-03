import importlib.util
import io
import json
import os
import tempfile
from pathlib import Path
import unittest
import urllib.error

path = Path(__file__).resolve().parents[1] / 'respan_image_read.py'
spec = importlib.util.spec_from_file_location('respan_image_read', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Response(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *args): self.close()


class Opener:
    def __init__(self, response): self.response = response; self.request = None
    def open(self, request, timeout):
        self.request = request
        return Response(json.dumps(self.response).encode())


class ImageReadTests(unittest.TestCase):
    def test_image_request_and_evidence_response(self):
        png = b'\x89PNG\r\n\x1a\nimage'
        body = m.build_body(png, m.detect_mime(png), 'model', 'read', 10)
        self.assertEqual(body['messages'][0]['content'][1]['image_url']['url'],
                         'data:image/png;base64,iVBORw0KGgppbWFnZQ==')
        opener = Opener({'id': 'x', 'model': 'model', 'choices': [{'message': {'content': 'hello'}}]})
        response, text = m.call_gateway(body, 'secret', opener=opener)
        self.assertEqual(text, 'hello')
        self.assertEqual(opener.request.full_url, m.ENDPOINT)
        self.assertEqual(opener.request.get_header('Authorization'), 'Bearer secret')
        self.assertNotIn('secret', json.dumps(body))
        self.assertEqual(m.build_body(png, 'image/png', 'model', 'read', 10, 'none')['reasoning_effort'], 'none')
        with self.assertRaises(ValueError):
            m.build_body(png, 'image/png', 'model', 'read', 10, 'invalid')

    def test_invalid_image_and_model_response_are_rejected(self):
        with self.assertRaises(ValueError): m.detect_mime(b'not an image')
        with self.assertRaises(ValueError): m.build_body(b'x', 'image/png', '', 'read', 5)
        with self.assertRaises(RuntimeError):
            m.call_gateway({}, 'secret', opener=Opener({'choices': []}))
        with self.assertRaises(ValueError): m.call_gateway({}, 'bad\nkey')

    def test_empty_output_exposes_only_safe_finish_reason(self):
        response = {'choices': [{'finish_reason': 'length', 'message': {'content': ''}}]}
        with self.assertRaisesRegex(RuntimeError, 'finish_reason=length'):
            m.call_gateway({}, 'secret', opener=Opener(response))
        response['choices'][0]['finish_reason'] = 'secret-token'
        with self.assertRaisesRegex(RuntimeError, 'finish_reason=unknown'):
            m.call_gateway({}, 'secret', opener=Opener(response))

    def test_http_error_body_is_not_exposed(self):
        class Failing:
            def open(self, request, timeout):
                raise urllib.error.HTTPError(request.full_url, 401, 'secret', {}, None)
        with self.assertRaisesRegex(RuntimeError, '^Respan returned HTTP 401; response body omitted$'):
            m.call_gateway({}, 'secret', opener=Failing())

    def test_key_file_permissions(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'key'
            p.write_text('secret\n')
            p.chmod(0o600)
            self.assertEqual(m.load_key(p), 'secret')
            p.chmod(0o644)
            with self.assertRaises(ValueError): m.load_key(p)
            link = Path(folder) / 'link'
            link.symlink_to(p)
            with self.assertRaises(ValueError): m.load_key(link)

    def test_redirect_refused(self):
        handler = m.RefuseRedirect()
        request = m.urllib.request.Request(m.ENDPOINT)
        with self.assertRaises(urllib.error.HTTPError):
            handler.redirect_request(request, None, 302, 'redirect', {}, 'https://other.example/')


if __name__ == '__main__':
    unittest.main()
