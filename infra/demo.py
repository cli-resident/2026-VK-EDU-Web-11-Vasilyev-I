from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import parse_qs
from datetime import datetime, timezone

SIZE = 8192
STATIC_FILE = Path(__file__).with_name('sample.html')


def application(environ, start_response):
    if environ.get('PATH_INFO') == '/sample.html':
        body = STATIC_FILE.read_bytes()
    else:
        query = parse_qs(environ.get('QUERY_STRING', ''), keep_blank_values=True)
        length = min(int(environ.get('CONTENT_LENGTH') or 0), 65536)
        posted = environ['wsgi.input'].read(length).decode('utf-8', errors='replace')
        parameters = [('GET', query), ('POST', parse_qs(posted, keep_blank_values=True))]
        rows = []
        for method, values in parameters:
            for name, entries in values.items():
                for value in entries:
                    rows.append(f'<li>{method}: {escape(name)} = {escape(value)}</li>')
        digest = b'askru'
        for number in range(3000):
            digest = sha256(digest).digest()
        text = '<!doctype html><meta charset="utf-8"><h1>WSGI</h1><ul>' + ''.join(rows) + '</ul>'
        text += '<p>' + datetime.now(timezone.utc).isoformat() + '</p><p>' + digest.hex() + '</p>'
        body = text.encode('utf-8')[:SIZE].ljust(SIZE, b' ')
    start_response('200 OK', [('Content-Type', 'text/html; charset=utf-8'), ('Content-Length', str(len(body)))])
    return [body]
