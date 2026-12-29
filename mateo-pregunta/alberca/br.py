import http.server,threading,functools,socketserver,base64,time
from playwright.sync_api import sync_playwright
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
class Srv(socketserver.ThreadingMixIn,http.server.HTTPServer):daemon_threads=True
def start(m,port=0):
    s=Srv(('127.0.0.1',port),functools.partial(Hd,directory=__import__('os').path.dirname(__import__('os').path.abspath(__file__))));threading.Thread(target=s.serve_forever,daemon=True).start()
    p=sync_playwright().start();b=p.chromium.launch(args=['--ignore-gpu-blocklist','--enable-unsafe-swiftshader'],env={**__import__('os').environ,'CHROMIUM_WEBGL_RENDERER':'lavapipe'});g=b.new_page()
    g.on('console',lambda c:print('JS:',c.text[:600]) if c.type in('error','log') else None)
    g.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html?m={m}');g.wait_for_function('window.ready||window.err',timeout=240000);return b,g
def save(g,f,expr):
    d=g.evaluate(expr);open(f,'wb').write(base64.b64decode(d.split(',')[1]))
