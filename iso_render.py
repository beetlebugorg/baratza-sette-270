"""Line-art PNGs of the holder, the cup and the grinder, light and dark.

Run after holder.py:  .venv/bin/python iso_render.py [name ...]
  doc/iso/<name>-light.png, doc/iso/<name>-dark.png   transparent background
The page iso/render.html draws each figure with three.js (iso/node_modules, from iso/package.json: npm install)
and the look of web/lineart.js. Headless Chromium runs the page.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "doc", "iso")
THEMES = ("light", "dark")
M = "stl/models/"

# id: (file, finish, tag). Finishes: print (the part to print), buy (steel), dark, clear.
PARTS = {
    "holder": (M + "holder.stl", "print", "Holder"),
    "fit_test": (M + "fit_test.stl", "print", "Fit test"),
    "cup": (M + "cup.stl", "dark", "Dosing cup"),
    "rods": (M + "rods.stl", "buy", "Rods"),
    "base": (M + "grinder_base.stl", "dark", "Base"),
    "mat": (M + "grinder_mat.stl", "dark", "Mat"),
    "spine": (M + "grinder_spine.stl", "dark", "Spine"),
    "plate": (M + "grinder_plate.stl", "buy", "Front plate"),
    "arch": (M + "grinder_arch.stl", "dark", "Arch"),
    "panel": (M + "grinder_panel.stl", "buy", "Scale panel"),
    "head": (M + "grinder_head.stl", "dark", "Head"),
    "display": (M + "grinder_display.stl", "buy", "Display"),
    "collar": (M + "grinder_collar.stl", "buy", "Grind ring"),
    "burr_ring": (M + "grinder_burr_ring.stl", "buy", "Burr carrier"),
    "outlet": (M + "grinder_outlet.stl", "dark", "Outlet"),
    "hopper": (M + "grinder_hopper.stl", "clear", "Hopper"),
    "lid": (M + "grinder_lid.stl", "dark", "Lid"),
}
GRINDER = ["base", "mat", "spine", "plate", "arch", "panel", "head", "display", "collar", "burr_ring", "outlet", "hopper", "lid"]
LOWER = ["panel", "collar", "burr_ring", "outlet"]          # the grinder near the holder

# View directions in the render frame (Y up, -Z to the front of the grinder)
ISO = (1.3, 0.9, -1.5)
DIRS = dict(iso=ISO, high=(1.1, 1.6, -1.4), front=(0.25, 0.35, -1.0), side=(1.0, 0.12, -0.02),
            low=(1.2, -0.5, -1.4), under=(0.9, 1.9, -1.2))


def mv(x=0.0, y=0.0, z=0.0):
    """A move in the model frame (X right, Y front, Z up) to the render frame."""
    return [x, z, -y]


def jobs():
    return [
        dict(name="hero", show=GRINDER + ["rods", "holder", "cup"], focus=["holder"], dir=ISO, width=1500, height=2200,
             tags=False),
        dict(name="close", show=LOWER + ["rods", "holder", "cup"], focus=["holder"], dir=ISO, width=1800, height=1500,
             frame=["holder", "cup", "outlet", "burr_ring"], tags=False),
        dict(name="holder", show=["holder"], dir=DIRS["high"], width=1600, height=1100, tags=False),
        dict(name="holder_under", show=["holder"], dir=DIRS["low"], width=1600, height=1100, tags=False),
        dict(name="side", show=LOWER + ["rods", "holder", "cup"], dir=DIRS["side"], width=1500, height=1500,
             frame=["holder", "cup", "outlet", "burr_ring"], tags=False),
        dict(name="step1", show=LOWER + ["rods", "fit_test"], focus=["fit_test"], offset={"fit_test": mv(y=45)},
             dir=ISO, width=1800, height=1300, frame=["fit_test", "rods", "outlet"]),
        dict(name="step2", show=LOWER + ["rods", "holder"], focus=["holder"], offset={"holder": mv(y=50)},
             dir=ISO, width=1800, height=1300, frame=["holder", "rods", "outlet"]),
        dict(name="step3", show=LOWER + ["rods", "holder", "cup"], focus=["cup"], offset={"cup": mv(y=70, z=1.2)},
             dir=ISO, width=1800, height=1400, frame=["holder", "cup", "rods", "outlet"]),
        dict(name="step4", show=LOWER + ["rods", "holder", "cup"], focus=["cup"], dir=ISO, width=1800, height=1400,
             frame=["holder", "cup", "outlet", "burr_ring"]),
    ]


def run(job_list):
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(os.path.join(HERE, "iso", "node_modules", "three")):
        subprocess.run(["npm", "install", "--no-audit", "--no-fund"], cwd=os.path.join(HERE, "iso"), check=True)
    parts = {k: dict(file=f, finish=fin, tag=t, transform=None) for k, (f, fin, t) in PARTS.items()}
    full = [dict(j, name=f"{j['name']}-{t}", theme=t, tag_scale=3.0) for j in job_list for t in THEMES]
    cfg = json.dumps(dict(parts=parts, jobs=full)).encode()
    done = threading.Event()
    saved = []

    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=HERE, **k)

        def log_message(self, *a):
            pass

        def do_GET(self):
            if self.path == "/iso/jobs.json":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(cfg)))
                self.end_headers()
                self.wfile.write(cfg)
                return
            super().do_GET()

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(n)
            if self.path.startswith("/iso/save/"):
                path = os.path.join(OUT, os.path.basename(self.path))
                with open(path, "wb") as f:
                    f.write(body)
                saved.append(path)
            elif self.path == "/iso/done":
                done.set()
            self.send_response(204)
            self.end_headers()

        def guess_type(self, path):
            return "text/javascript" if path.endswith(".js") else super().guess_type(path)

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/iso/render.html"
    chrome = shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")
    prof = tempfile.mkdtemp(prefix="iso_chrome_")
    p = subprocess.Popen([chrome, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
                          "--no-first-run", "--no-default-browser-check", f"--user-data-dir={prof}", "--remote-debugging-port=0",
                          "--window-size=800,600", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ok = done.wait(timeout=60 + 20 * len(full))
    finally:
        p.terminate()
        p.wait(timeout=20)
        srv.shutdown()
        shutil.rmtree(prof, ignore_errors=True)
    if not ok:
        raise SystemExit(f"iso render timed out after {len(saved)} of {len(full)} images")
    crop(saved)
    return saved


def crop(paths, margin=24):
    """Cut each PNG to its drawn area plus a margin (the background is transparent)."""
    from PIL import Image
    for path in paths:
        im = Image.open(path)
        box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        if box:
            x0, y0, x1, y1 = box
            im.crop((max(x0 - margin, 0), max(y0 - margin, 0), min(x1 + margin, im.width), min(y1 + margin, im.height))).save(path, optimize=True)


def main(which=None):
    js = jobs()
    if which:
        js = [j for j in js if j["name"] in which]
    for p in run(js):
        print(os.path.relpath(p, HERE))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
