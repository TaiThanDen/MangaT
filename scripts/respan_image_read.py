#!/usr/bin/env python3
"""Request one image transcription through Respan; output is unapproved evidence.

Set RESPAN_API_KEY in the process environment. This command never reads Codex
or Boxes credentials, writes image bytes into output, or logs request headers.
"""
import argparse
import base64
import hashlib
import json
import os
import stat
from pathlib import Path
import sys
import urllib.error
import urllib.request

ENDPOINT = 'https://gateway.respan.ai/v1/chat/completions'
DEFAULT_MODEL = 'deepseek/deepseek-v4.1-flash-1017'
DEFAULT_PROMPT = ('Transcribe only the text visible in this image exactly. '
                  'Preserve spelling, punctuation and line breaks. '
                  'Do not infer missing or obscured words; use [unclear] when necessary.')
MAX_IMAGE_BYTES = 8 * 1024 * 1024


class RefuseRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, 'redirect refused', headers, fp)


def detect_mime(data):
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'image/png'
    if data.startswith(b'\xff\xd8\xff'):
        return 'image/jpeg'
    if data[:6] in (b'GIF87a', b'GIF89a'):
        return 'image/gif'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return 'image/webp'
    raise ValueError('unsupported image format')


def read_image(path):
    with path.open('rb') as f:
        data = f.read(MAX_IMAGE_BYTES + 1)
    if not data or len(data) > MAX_IMAGE_BYTES:
        raise ValueError('image is empty or exceeds the 8 MiB limit')
    return data, detect_mime(data)


def load_key(path=None):
    if path is None:
        return os.environ.get('RESPAN_API_KEY', '')
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_CLOEXEC', 0)
    try:
        fd = os.open(path, flags)
        with os.fdopen(fd, 'rb') as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077:
                raise ValueError('key file must be a private regular file (mode 600)')
            value = f.read(4097)
        if len(value) > 4096:
            raise ValueError('key file is too large')
        return value.decode('utf-8').strip()
    except (OSError, UnicodeError):
        raise ValueError('cannot read key file') from None


def build_body(data, mime, model, prompt, max_tokens, reasoning_effort=None):
    if not model.strip() or not prompt.strip() or not 1 <= max_tokens <= 2048:
        raise ValueError('invalid model, prompt or token limit')
    url = 'data:' + mime + ';base64,' + base64.b64encode(data).decode('ascii')
    body = {'model': model, 'messages': [{'role': 'user', 'content': [
        {'type': 'text', 'text': prompt},
        {'type': 'image_url', 'image_url': {'url': url}},
    ]}], 'max_tokens': max_tokens}
    if reasoning_effort is not None:
        if reasoning_effort != 'none':
            raise ValueError('unsupported reasoning effort')
        body['reasoning_effort'] = reasoning_effort
    return body


def call_gateway(body, key, timeout=90, opener=None):
    if not key or '\n' in key or '\r' in key:
        raise ValueError('RESPAN_API_KEY is not set or is invalid')
    payload = json.dumps(body, ensure_ascii=False).encode('utf-8')
    req = urllib.request.Request(ENDPOINT, data=payload, method='POST', headers={
        'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    opener = opener or urllib.request.build_opener(RefuseRedirect())
    try:
        with opener.open(req, timeout=timeout) as response:
            raw = response.read(4 * 1024 * 1024 + 1)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f'Respan returned HTTP {exc.code}; response body omitted') from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise RuntimeError('Respan request failed; check network and credentials') from None
    if len(raw) > 4 * 1024 * 1024:
        raise RuntimeError('Respan response exceeded the size limit')
    try:
        result = json.loads(raw)
        choice = result['choices'][0]
        text = choice['message']['content']
    except (ValueError, KeyError, IndexError, TypeError):
        raise RuntimeError('Respan returned an invalid response') from None
    if not isinstance(text, str) or not text.strip():
        reason = choice.get('finish_reason')
        if reason not in ('stop', 'length', 'content_filter', 'tool_calls'):
            reason = 'unknown'
        raise RuntimeError(f'Respan returned empty text (finish_reason={reason})')
    return result, text


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--model', default=DEFAULT_MODEL)
    p.add_argument('--prompt', default=DEFAULT_PROMPT)
    p.add_argument('--max-tokens', type=int, default=512)
    p.add_argument('--reasoning-effort', choices=['none'],
                   help='Request no reasoning tokens when supported by the route')
    p.add_argument('--key-file', type=Path, help='Optional private mode-600 API key file')
    p.add_argument('--output', type=Path, required=True,
                   help='New JSON evidence file; never overwrites an existing file')
    args = p.parse_args()
    try:
        if args.output.exists() or args.output.resolve() == args.image.resolve():
            raise ValueError('output exists or is the input image')
        key = load_key(args.key_file)
        if not key:
            raise ValueError('RESPAN_API_KEY is not set')
        data, mime = read_image(args.image)
        body = build_body(data, mime, args.model, args.prompt, args.max_tokens,
                          args.reasoning_effort)
        result, text = call_gateway(body, key)
        evidence = {'schema': 'respan-image-reading-1',
                    'image_sha256': hashlib.sha256(data).hexdigest(),
                    'image_mime': mime, 'requested_model': args.model,
                    'returned_model': result.get('model'), 'response_id': result.get('id'),
                    'prompt_sha256': hashlib.sha256(args.prompt.encode('utf-8')).hexdigest(),
                    'image_text': text, 'usage': result.get('usage'),
                    'reasoning_effort': args.reasoning_effort,
                    'human_approved': False, 'ai_approved': False}
        with args.output.open('x', encoding='utf-8') as f:
            json.dump(evidence, f, ensure_ascii=False)
            f.write('\n')
        print(json.dumps({'output': str(args.output), 'image_sha256': evidence['image_sha256'],
                          'human_approved': False}, ensure_ascii=False))
    except (ValueError, RuntimeError, OSError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
