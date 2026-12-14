#!/usr/bin/env python3
"""Deterministic frame-stepped renderer for Motion Graph Code-to-Video samples.

Usage:
  python3 render.py preview <scene.html> <t1,t2,...> <outdir>
  python3 render.py video   <scene.html> <duration_s> <fps> <out.mp4> <workdir>

Contract expected from the scene HTML:
  window.renderFrame(tSeconds)  -> draws the frame deterministically (no timers)
  window.__ready === true       -> set after fonts/layout are loaded
"""
import os, sys, subprocess, shutil
from playwright.sync_api import sync_playwright

# Optional: set CHROME=/path/to/chrome to pin a specific Chromium build.
# Default: use the Chromium installed by `playwright install chromium`.
CHROME = os.environ.get("CHROME") or None
ARGS = ["--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-color-profile=srgb",
        "--disable-dev-shm-usage", "--font-render-hinting=none"]


def _open(pw, html):
    kw = {"args": ARGS}
    if CHROME:
        kw["executable_path"] = CHROME
    b = pw.chromium.launch(**kw)
    pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    pg.goto("file://" + os.path.abspath(html))
    pg.wait_for_function("window.__ready === true", timeout=60000)
    return b, pg


def preview(html, times, outdir):
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as pw:
        b, pg = _open(pw, html)
        for t in times:
            pg.evaluate("t => window.renderFrame(t)", float(t))
            out = os.path.join(outdir, "t%07.2f.png" % float(t))
            pg.screenshot(path=out)
            print(out)
        b.close()


def video(html, duration, fps, out_mp4, workdir):
    frames = os.path.join(workdir, "frames")
    if os.path.isdir(frames):
        shutil.rmtree(frames)
    os.makedirs(frames)
    n = int(round(float(duration) * int(fps)))
    with sync_playwright() as pw:
        b, pg = _open(pw, html)
        for i in range(n):
            pg.evaluate("t => window.renderFrame(t)", i / float(fps))
            pg.screenshot(path=os.path.join(frames, "%05d.jpg" % i), type="jpeg", quality=96)
        b.close()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
           "-i", os.path.join(frames, "%05d.jpg"),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "15", "-preset", "medium",
           "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)
    print("WROTE", out_mp4, os.path.getsize(out_mp4), "bytes,", n, "frames")
    return out_mp4


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(sys.argv[2], sys.argv[3].split(","), sys.argv[4])
    elif sys.argv[1] == "video":
        video(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
    else:
        print(__doc__); sys.exit(2)
