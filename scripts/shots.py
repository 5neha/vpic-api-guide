import argparse
import functools
import hashlib
import http.server
import io
import json
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://vpic.nhtsa.dot.gov/api/vehicles"
VIN = "1HGCM82633A004352"

SHOTS = [
    {"name": "01-hub", "url": "/", "wait": {"sel": ".cards a", "min": 16}, "full": True},
    {"name": "02-first-decode", "url": API + "/DecodeVinValues/" + VIN + "?format=json", "json": True, "wait": {"sel": "pre", "min": 1}},
    {"name": "03-explorer", "url": "/sections/endpoint-explorer.html", "motion": True,
     "steps": [{"do": "text", "value": "Decode VIN (flat)"}, {"do": "click", "sel": ".ep-panel .controls button", "nth": 0}],
     "wait": {"sel": "#explorer-list .out table tbody tr", "min": 60}, "clip": "#explorer-list"},
    {"name": "04-check-digit", "url": "/sections/vin-check-digit.html", "motion": True,
     "steps": [{"do": "fill", "sel": "#cd-vin", "value": VIN}, {"do": "click", "sel": "#cd-run"}],
     "wait": {"sel": "#cd-output .pill", "min": 1, "text": "VALID"}, "scroll": "#cd-run"},
    {"name": "05-partial-vin", "url": API + "/DecodeVinValues/5UXWX7C5*BA?format=json&modelyear=2011", "json": True, "wait": {"sel": "pre", "min": 1}},
    {"name": "06-batch", "url": "/sections/batch-decode.html", "motion": True,
     "steps": [{"do": "fill", "sel": "#batch-input", "value": "5UXWX7C5*BA,2011\n" + VIN + "\nJN1TBNT30Z0000001"},
               {"do": "select", "sel": "#batch-format", "value": "json"}, {"do": "click", "sel": "#batch-run"}],
     "wait": {"sel": "#batch-output table tbody tr", "min": 3}, "scroll": "#batch-run"},
    {"name": "07-error-codes", "url": "/sections/error-codes.html", "motion": True,
     "steps": [{"do": "click", "sel": "#codes-load"}],
     "wait": {"sel": "#codes-output table tbody tr", "min": 15}, "clip": "#codes-output"},
    {"name": "08-dictionary", "url": "/sections/data-dictionary.html", "motion": True,
     "steps": [{"do": "click", "sel": "#dict-load"},
               {"do": "wait", "sel": "#dict-output table tbody tr", "min": 140},
               {"do": "fill", "sel": "#dict-filter", "value": "battery"}],
     "wait": {"sel": "#dict-output table tbody tr", "min": 1, "max": 20}, "scroll": "#dict-load"},
    {"name": "09-rate-limits", "url": "/sections/rate-limits.html",
     "wait": {"sel": "#probe-output table tbody tr", "min": 1}, "scroll": "#probe-output", "needs": "rate-limit-probe.json"},
    {"name": "10-smoke", "url": "/sections/smoke-tests.html", "motion": True,
     "steps": [{"do": "click", "sel": "#smoke-run"}],
     "wait": {"sel": "#smoke-output table tbody tr", "min": 12, "timeout": 150000}, "scroll": "#smoke-run"},
    {"name": "11-swagger", "url": "/sections/swagger-ui.html", "motion": True, "theme": "dark",
     "wait": {"sel": ".swagger-ui section.models .model-container", "min": 1, "timeout": 60000},
     "scroll": ".swagger-ui section.models"},
    {"name": "12-faq", "url": "/sections/faq.html", "motion": True,
     "steps": [{"do": "click", "sel": "#faq-expand"}],
     "wait": {"sel": "#faq-accordion details[open]", "min": 10}, "scroll": "#faq-accordion"},
    {"name": "13-glossary", "url": "/sections/glossary.html", "wait": {"sel": ".prose table tbody tr", "min": 10}, "scroll": ".prose table"},
    {"name": "14-quick-reference", "url": "/docs/reference.html", "motion": True,
     "steps": [{"do": "wait", "sel": ".prose table tbody tr", "min": 20}, {"do": "fill", "sel": "#table-filter", "value": "batch"}],
     "wait": {"sel": ".prose table tbody tr", "min": 1, "max": 8, "visible": True}, "scroll": "#table-filter"},
    {"name": "15-verification", "url": "/sections/verification-status.html",
     "wait": {"sel": "#verify-output table tbody tr", "min": 30, "timeout": 60000}, "scroll": "#verify-output",
     "needs": "endpoint-verification.json"},
]

WAIT_JS = """(spec) => {
  let nodes = Array.from(document.querySelectorAll(spec.sel));
  if (spec.visible) nodes = nodes.filter(n => n.offsetParent !== null);
  if (nodes.length < (spec.min || 1)) return false;
  if (spec.max !== undefined && nodes.length > spec.max) return false;
  if (spec.text) {
    const hay = nodes.map(n => n.textContent || '').join(' ');
    if (!new RegExp(spec.text).test(hay)) return false;
  }
  return true;
}"""

JSON_JS = """(info) => {
  const raw = document.body.innerText || '';
  let pretty = raw;
  try { pretty = JSON.stringify(JSON.parse(raw), null, 2); } catch (e) {}
  const lines = pretty.split('\\n');
  const shown = lines.slice(0, 46).join('\\n');
  const note = lines.length > 46 ? '\\n\\n... ' + (lines.length - 46) + ' more lines' : '';
  document.documentElement.style.background = '#0f1b24';
  document.body.style.cssText = 'margin:0;background:#0f1b24;';
  document.body.innerHTML = '';
  const bar = document.createElement('div');
  bar.textContent = 'GET ' + info.url + '   HTTP ' + info.status;
  bar.style.cssText = 'padding:14px 22px;font:600 13px/1.4 Consolas,monospace;color:#ffc44d;background:#0a1420;border-bottom:1px solid #22303d;word-break:break-all;';
  const pre = document.createElement('pre');
  pre.textContent = shown + note;
  pre.style.cssText = 'margin:0;padding:20px 22px;font:14px/1.65 Consolas,monospace;color:#dce8f2;background:#0f1b24;white-space:pre;';
  document.body.append(bar, pre);
}"""

FREEZE_CSS = "*,*::before,*::after{animation:none!important;transition:none!important}::-webkit-scrollbar{width:0!important;height:0!important}html{scroll-behavior:auto!important}"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Frames:
    def __init__(self, limit):
        self.limit = limit
        self.raw = []
        self.seen = set()

    def grab(self, page):
        try:
            data = page.screenshot()
        except Exception:
            return
        key = hashlib.md5(data).hexdigest()
        if key in self.seen:
            return
        self.seen.add(key)
        self.raw.append(data)

    def sample(self):
        if len(self.raw) <= self.limit:
            return self.raw
        first, last = self.raw[0], self.raw[-1]
        middle = self.raw[1:-1]
        step = len(middle) / max(1, self.limit - 2)
        picked = [middle[int(i * step)] for i in range(self.limit - 2)]
        return [first] + picked + [last]


def ensure_deps(skip, want_gif):
    if skip:
        return
    print("installing python packages...")
    packages = ["playwright"] + (["pillow"] if want_gif else [])
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet"] + packages, check=True)
    print("installing chromium...")
    subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)


def build_docs(docs_root):
    script = docs_root / "scripts" / "build_site.py"
    if script.exists():
        print("building reference site...")
        subprocess.run([sys.executable, str(script)], cwd=str(docs_root), check=True)
    site = docs_root / "_site"
    if not (site / "index.html").exists():
        raise SystemExit("No built site at " + str(site) + ". Add scripts/build_site.py to the docs repo, or pass --site.")
    return site


def serve(site_dir):
    handler = functools.partial(Quiet, directory=str(site_dir))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, "http://127.0.0.1:" + str(port)


def wait_state(page, spec, timeout, frames):
    if frames is None:
        page.wait_for_function(WAIT_JS, arg=spec, timeout=spec.get("timeout", timeout), polling=250)
        return
    deadline = time.time() + spec.get("timeout", timeout) / 1000
    while True:
        ok = page.evaluate(WAIT_JS, spec)
        frames.grab(page)
        if ok:
            return
        if time.time() > deadline:
            raise TimeoutError("condition not met: " + spec["sel"])
        page.wait_for_timeout(200)


def run_step(page, step, timeout, frames, pace):
    kind = step["do"]
    if frames:
        frames.grab(page)
    if kind == "click":
        loc = page.locator(step["sel"]).nth(step.get("nth", 0))
        loc.scroll_into_view_if_needed(timeout=timeout)
        loc.click(timeout=timeout)
    elif kind == "text":
        loc = page.get_by_text(step["value"], exact=False).first
        loc.scroll_into_view_if_needed(timeout=timeout)
        loc.click(timeout=timeout)
    elif kind == "fill":
        page.locator(step["sel"]).fill(step["value"], timeout=timeout)
    elif kind == "select":
        page.locator(step["sel"]).select_option(step["value"], timeout=timeout)
    elif kind == "wait":
        wait_state(page, step, timeout, frames)
    if pace:
        page.wait_for_timeout(pace)
    if frames:
        frames.grab(page)


def make_gif(frames, target, width, fps, colors):
    from PIL import Image
    picked = frames.sample()
    if len(picked) < 2:
        return False
    images = []
    for data in picked:
        img = Image.open(io.BytesIO(data)).convert("RGB")
        if img.width > width:
            height = int(img.height * width / img.width)
            img = img.resize((width, height), Image.LANCZOS)
        images.append(img.convert("P", palette=Image.ADAPTIVE, colors=colors))
    images[0].save(
        str(target),
        save_all=True,
        append_images=images[1:],
        duration=int(1000 / fps),
        loop=0,
        optimize=True,
        disposal=2,
    )
    return True


def to_mp4(webm, target):
    if not shutil.which("ffmpeg"):
        return False
    result = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(webm),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(target)],
        capture_output=True,
    )
    return result.returncode == 0 and target.exists()


def capture(browser, shot, base, args, tmp_root):
    motion = args.format in ("gif", "video", "all")
    want_gif = args.format in ("gif", "all")
    want_video = args.format in ("video", "all")
    want_png = args.format in ("png", "all")
    theme = shot.get("theme", args.theme)
    frames = Frames(args.max_frames) if want_gif else None
    pace = args.pace if motion else 0

    ctx_args = {
        "viewport": {"width": 1360, "height": 900},
        "device_scale_factor": 1 if motion else args.scale,
        "color_scheme": theme,
        "reduced_motion": "reduce",
    }
    video_dir = tmp_root / shot["name"]
    if want_video:
        ctx_args["record_video_dir"] = str(video_dir)
        ctx_args["record_video_size"] = {"width": 1360, "height": 900}

    context = browser.new_context(**ctx_args)
    context.add_init_script("try{localStorage.setItem('vpic-theme','" + theme + "')}catch(e){}")
    context.set_default_timeout(args.timeout)
    page = context.new_page()
    artifacts = []
    png_mode = ""
    try:
        url = shot["url"] if shot["url"].startswith("http") else base.rstrip("/") + shot["url"]
        response = page.goto(url, wait_until="domcontentloaded", timeout=args.timeout)
        page.add_style_tag(content=FREEZE_CSS)
        if shot.get("json"):
            page.evaluate(JSON_JS, {"url": url, "status": response.status if response else 0})
        if frames:
            frames.grab(page)
        for step in shot.get("steps", []):
            run_step(page, step, args.timeout, frames, pace)
        if shot.get("wait"):
            wait_state(page, shot["wait"], args.timeout, frames)
        if shot.get("scroll"):
            page.locator(shot["scroll"]).first.scroll_into_view_if_needed(timeout=args.timeout)
        page.wait_for_timeout(args.settle)
        if frames:
            frames.grab(page)
        if want_video:
            page.wait_for_timeout(args.hold)

        if want_png:
            target = args.png_dir / (shot["name"] + ".png")
            if shot.get("full"):
                page.screenshot(path=str(target), full_page=True)
                png_mode = "full page"
            elif shot.get("clip"):
                loc = page.locator(shot["clip"]).first
                box = loc.bounding_box()
                if box and box["height"] <= 2400:
                    loc.screenshot(path=str(target))
                    png_mode = "element"
                else:
                    loc.scroll_into_view_if_needed(timeout=args.timeout)
                    page.screenshot(path=str(target))
                    png_mode = "viewport"
            else:
                page.screenshot(path=str(target))
                png_mode = "viewport"
            artifacts.append(target.name)

        if want_gif and frames:
            target = args.media_dir / (shot["name"] + ".gif")
            if make_gif(frames, target, args.gif_width, args.fps, args.colors):
                artifacts.append(target.name)
    finally:
        page.close()
        context.close()

    if want_video:
        source = None
        for candidate in video_dir.glob("*.webm"):
            source = candidate
        if source:
            target = args.media_dir / (shot["name"] + ".webm")
            shutil.move(str(source), str(target))
            artifacts.append(target.name)
            if args.mp4:
                mp4_target = args.media_dir / (shot["name"] + ".mp4")
                if to_mp4(target, mp4_target):
                    artifacts.append(mp4_target.name)
        shutil.rmtree(video_dir, ignore_errors=True)

    return artifacts, png_mode, len(frames.raw) if frames else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", default="")
    ap.add_argument("--site", default="")
    ap.add_argument("--format", default="png", choices=["png", "gif", "video", "all"])
    ap.add_argument("--png-out", default=str(ROOT / "docs" / "img"))
    ap.add_argument("--media-out", default=str(ROOT / "static" / "media"))
    ap.add_argument("--only", default="")
    ap.add_argument("--theme", default="light")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=45000)
    ap.add_argument("--settle", type=int, default=700)
    ap.add_argument("--pace", type=int, default=650)
    ap.add_argument("--hold", type=int, default=1600)
    ap.add_argument("--fps", type=int, default=4)
    ap.add_argument("--max-frames", type=int, default=28)
    ap.add_argument("--gif-width", type=int, default=900)
    ap.add_argument("--colors", type=int, default=128)
    ap.add_argument("--mp4", action="store_true")
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--skip-install", action="store_true")
    args = ap.parse_args()

    if not args.docs and not args.site:
        raise SystemExit("Pass --docs <path to vpic-api-docs> or --site <live URL>.")

    args.png_dir = Path(args.png_out).expanduser().resolve()
    args.media_dir = Path(args.media_out).expanduser().resolve()
    args.png_dir.mkdir(parents=True, exist_ok=True)
    args.media_dir.mkdir(parents=True, exist_ok=True)
    tmp_root = ROOT / ".media-tmp"
    tmp_root.mkdir(parents=True, exist_ok=True)

    want_gif = args.format in ("gif", "all")
    ensure_deps(args.skip_install, want_gif)
    from playwright.sync_api import sync_playwright

    httpd = None
    site_dir = None
    if args.docs:
        docs_root = Path(args.docs).expanduser().resolve()
        site_dir = build_docs(docs_root)
        httpd, base = serve(site_dir)
    else:
        base = args.site

    keys = [k.strip().lower() for k in args.only.split(",") if k.strip()]
    motion_only = args.format in ("gif", "video")
    selected = []
    for shot in SHOTS:
        if keys and not (shot["name"].lower() in keys or shot["name"][:2] in keys):
            continue
        if motion_only and not shot.get("motion"):
            continue
        selected.append(shot)

    print("format ", args.format)
    print("site   ", base)
    print("png    ", args.png_dir)
    print("media  ", args.media_dir)
    print("shots  ", len(selected))

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "site": base, "format": args.format, "shots": [],
    }
    failures = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.headed)
        for shot in selected:
            needed = shot.get("needs")
            if needed and site_dir and not (site_dir / "reports" / needed).exists():
                print("skipped ", shot["name"], "missing reports/" + needed)
                manifest["shots"].append({"name": shot["name"], "status": "skipped", "detail": "missing reports/" + needed})
                continue
            started = time.time()
            status, detail, artifacts, mode, frame_count = "captured", "", [], "", 0
            for attempt in range(args.retries + 1):
                try:
                    artifacts, mode, frame_count = capture(browser, shot, base, args, tmp_root)
                    status, detail = "captured", ""
                    break
                except Exception as error:
                    status = "failed"
                    detail = str(error).split("\n")[0][:200]
                    if attempt < args.retries:
                        time.sleep(2 * (attempt + 1))
            if status == "failed":
                failures += 1
            manifest["shots"].append({
                "name": shot["name"], "status": status, "png_mode": mode,
                "frames": frame_count, "artifacts": artifacts,
                "ms": int((time.time() - started) * 1000), "detail": detail,
            })
            print(status.ljust(8), shot["name"], ",".join(artifacts), detail)
        browser.close()

    if httpd:
        httpd.shutdown()
        httpd.server_close()
    shutil.rmtree(tmp_root, ignore_errors=True)

    (args.png_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("done:", len(selected) - failures, "of", len(selected))
    if failures:
        print("Read docs/img/manifest.json, then re-run with --only.")


if __name__ == "__main__":
    main()