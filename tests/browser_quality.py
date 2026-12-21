"""Actual rendered independent collector regression: good and broken pages."""
import os
import sys
import tempfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from nx_visual_probe import capture
from playwright.sync_api import sync_playwright
SHA='a'*40

class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/health':
            body=b'{"revision":"'+SHA.encode()+b'"}'; typ='application/json'
        else:
            css='color:#111;background:white' if self.path=='/good' else 'color:#fff;background:white;width:1800px'
            body=('<html><meta name="viewport" content="width=device-width, initial-scale=1"><body><p style="'+css+'">Visible result</p></body></html>').encode()
            typ='text/html'
        self.send_response(200); self.send_header('Content-Type',typ); self.end_headers(); self.wfile.write(body)
    def log_message(self,*args): pass

with tempfile.TemporaryDirectory() as d:
    server=ThreadingHTTPServer(('127.0.0.1',0),Fixture)
    t=Thread(target=server.serve_forever,daemon=True); t.start()
    base='http://127.0.0.1:'+str(server.server_port)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('NX_TEST_CHROMIUM') or None)
            for width in (390,1440):
                good=capture(browser,base,SHA,'/good',width,Path(d)/f'good-{width}.png')
                bad=capture(browser,base,SHA,'/bad',width,Path(d)/f'bad-{width}.png')
                assert good['checked']>0 and not good['overflow'] and not good['unreadable'] and not good['unknown_contrast'],good
                assert bad['overflow'] and bad['unreadable'],bad
                assert good['sha256']!=bad['sha256']
            browser.close()
    finally:
        server.shutdown(); server.server_close()
print('Independent collector detects real visible contrast and overflow regressions.')
