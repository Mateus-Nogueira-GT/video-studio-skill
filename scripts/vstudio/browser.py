"""Render HTML/CSS motion graphics to video using any installed Chromium browser.

No npm, no Playwright: we drive Chrome / Edge / Chromium / Brave through the
Chrome DevTools Protocol with a tiny standard-library WebSocket client.
Each frame is produced deterministically: the page's animations are paused and
seeked to t = frame / fps before a screenshot is taken.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from . import ffmpeg as ff
from .util import CACHE, LIBRARY, VSError, step, workdir

# --------------------------------------------------------------------------- browser discovery

def _candidates() -> list[str]:
    env = os.environ.get("VSTUDIO_BROWSER")
    out = [env] if env else []
    if sys.platform == "darwin":
        apps = ["Google Chrome", "Chromium", "Microsoft Edge", "Brave Browser", "Google Chrome Canary"]
        for a in apps:
            for base in ("/Applications", str(Path.home() / "Applications")):
                out.append(f"{base}/{a}.app/Contents/MacOS/{a}")
    elif sys.platform.startswith("win"):
        pf = [os.environ.get("PROGRAMFILES", r"C:\Program Files"), os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
              os.environ.get("LOCALAPPDATA", "")]
        for base in pf:
            if not base:
                continue
            out += [rf"{base}\Google\Chrome\Application\chrome.exe", rf"{base}\Microsoft\Edge\Application\msedge.exe",
                    rf"{base}\Chromium\Application\chrome.exe", rf"{base}\BraveSoftware\Brave-Browser\Application\brave.exe"]
    else:
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge",
                     "microsoft-edge-stable", "brave-browser", "chrome"):
            p = shutil.which(name)
            if p:
                out.append(p)
        out += ["/snap/bin/chromium"]
    # Playwright / puppeteer caches (headless shells work too)
    for cache in (Path.home() / ".cache" / "ms-playwright", Path.home() / "Library" / "Caches" / "ms-playwright",
                  Path(os.environ.get("LOCALAPPDATA", "/nonexistent")) / "ms-playwright", CACHE / "browser"):
        if cache.exists():
            for pat in ("**/chrome-headless-shell", "**/chrome-headless-shell.exe", "**/Chromium.app/Contents/MacOS/Chromium",
                        "**/chrome.exe", "**/chrome-linux*/chrome"):
                out += [str(p) for p in cache.glob(pat)]
    return out


def find_browser() -> str | None:
    for c in _candidates():
        if c and Path(c).exists() and os.access(c, os.X_OK):
            return c
    return None


# --------------------------------------------------------------------------- minimal websocket

class _WebSocket:
    def __init__(self, url: str, timeout: float = 60):
        assert url.startswith("ws://")
        rest = url[5:]
        hostport, _, path = rest.partition("/")
        host, _, port = hostport.partition(":")
        self.sock = socket.create_connection((host, int(port or 80)), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(req.encode())
        resp = b""
        while b"\r\n\r\n" not in resp:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise VSError("Browser closed the DevTools connection.")
            resp += chunk
        head, _, self._buf = resp.partition(b"\r\n\r\n")
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise VSError("Browser refused the DevTools connection.", hint=head.decode(errors="replace")[:200])

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(max(65536, n - len(self._buf)))
            if not chunk:
                raise VSError("Browser connection lost while rendering.")
            self._buf += chunk
        data, self._buf = self._buf[:n], self._buf[n:]
        return data

    def send(self, text: str) -> None:
        payload = text.encode("utf-8")
        header = bytearray([0x81])
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header += struct.pack(">H", n)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", n)
        mask = os.urandom(4)
        header += mask
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload)) if n < 4096 else _xor_mask(payload, mask)
        self.sock.sendall(bytes(header) + masked)

    def recv(self) -> str:
        message = b""
        while True:
            b1, b2 = self._recv_exact(2)
            fin, opcode = b1 & 0x80, b1 & 0x0F
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._recv_exact(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._recv_exact(8))[0]
            if b2 & 0x80:
                mask = self._recv_exact(4)
                data = _xor_mask(self._recv_exact(n), mask)
            else:
                data = self._recv_exact(n)
            if opcode == 0x8:
                raise VSError("Browser closed the connection.")
            if opcode == 0x9:  # ping
                continue
            message += data
            if fin:
                return message.decode("utf-8", "replace")

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def _xor_mask(data: bytes, mask: bytes) -> bytes:
    n = len(data)
    reps = (mask * (n // 4 + 1))[:n]
    return (int.from_bytes(data, "big") ^ int.from_bytes(reps, "big")).to_bytes(n, "big") if n else b""


# --------------------------------------------------------------------------- CDP session

class Browser:
    def __init__(self, width: int, height: int):
        exe = find_browser()
        if not exe:
            raise VSError("No Chromium-based browser found (Chrome, Edge, Chromium or Brave).",
                          hint="Install Google Chrome or Microsoft Edge, or set VSTUDIO_BROWSER to its path. "
                               "Run `vstudio doctor` for details.")
        self.profile = workdir("chrome-profile-")
        args = [exe, "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={self.profile}",
                "--no-first-run", "--no-default-browser-check", "--hide-scrollbars", "--mute-audio",
                "--allow-file-access-from-files", "--disable-background-timer-throttling",
                "--disable-renderer-backgrounding", "--disable-extensions", "--force-color-profile=srgb",
                "--font-render-hinting=none", f"--window-size={width},{height}",
                # software WebGL when there is no GPU (CI, servers); we only ever load local pages
                "--enable-unsafe-swiftshader", "about:blank"]
        if "headless-shell" in exe:
            args.remove("--headless=new")
        if os.environ.get("VSTUDIO_NO_SANDBOX") or (hasattr(os, "geteuid") and os.geteuid() == 0):
            args.insert(1, "--no-sandbox")
        self.proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            port = self._wait_port()
        except VSError:
            if "--no-sandbox" in args or not sys.platform.startswith("linux"):
                raise
            # Ubuntu 23.10+ AppArmor / containers often block Chrome's sandbox: retry without it.
            shutil.rmtree(self.profile, ignore_errors=True)
            self.profile = workdir("chrome-profile-")
            args = [a if not a.startswith("--user-data-dir=") else f"--user-data-dir={self.profile}" for a in args]
            args.insert(1, "--no-sandbox")
            self.proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            port = self._wait_port()
        self.ws = _WebSocket(self._page_ws(port))
        self._id = 0
        self.errors: list[str] = []
        self.call("Page.enable")
        self.call("Runtime.enable")

    def _wait_port(self) -> int:
        f = Path(self.profile) / "DevToolsActivePort"
        deadline = time.time() + 30
        while time.time() < deadline:
            if f.exists():
                try:   # on Windows the file is briefly locked while Chrome writes it
                    lines = f.read_text().splitlines()
                except OSError:
                    lines = []
                if len(lines) >= 2 and lines[0].strip().isdigit():
                    return int(lines[0])
            if self.proc.poll() is not None:
                raise VSError("The browser exited right after starting.",
                              hint="Close other headless browser sessions or set VSTUDIO_BROWSER to another browser.")
            time.sleep(0.05)
        raise VSError("Timed out waiting for the browser to start.")

    def _page_ws(self, port: int) -> str:
        deadline = time.time() + 15
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as r:
                    targets = json.loads(r.read())
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        return t["webSocketDebuggerUrl"]
            except OSError:
                pass
            time.sleep(0.1)
        raise VSError("Could not find the browser page to render into.")

    def call(self, method: str, **params):
        self._id += 1
        my_id = self._id
        self.ws.send(json.dumps({"id": my_id, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == my_id:
                if "error" in msg:
                    raise VSError(f"Browser error in {method}: {msg['error'].get('message')}")
                return msg.get("result", {})
            if msg.get("method") == "Runtime.exceptionThrown":
                d = msg["params"]["exceptionDetails"]
                self.errors.append((d.get("exception") or {}).get("description") or d.get("text", "JS error"))

    def evaluate(self, expression: str, await_promise: bool = False):
        r = self.call("Runtime.evaluate", expression=expression, returnByValue=True, awaitPromise=await_promise)
        if "exceptionDetails" in r:
            d = r["exceptionDetails"]
            raise VSError("Template script error: " + ((d.get("exception") or {}).get("description") or d.get("text", "")))
        return (r.get("result") or {}).get("value")

    def close(self):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
            shutil.rmtree(self.profile, ignore_errors=True)


# --------------------------------------------------------------------------- rendering

_WEBGL_PROBE = ("(() => { const c = document.createElement('canvas');"
                " const g = c.getContext('webgl'); if (!g) return null;"
                " const d = g.getExtension('WEBGL_debug_renderer_info');"
                " return String(d ? g.getParameter(d.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER)); })()")


def webgl_available(refresh: bool = False) -> bool:
    """True when the headless browser can draw WebGL (3D templates, shader transitions). Cached per browser."""
    if os.environ.get("VSTUDIO_NO_WEBGL"):
        return False
    exe = find_browser()
    if not exe:
        return False
    cache = CACHE / "webgl.json"
    try:
        data = json.loads(cache.read_text()) if cache.exists() else {}
    except (OSError, ValueError):
        data = {}
    if not refresh and exe in data:
        return bool(data[exe])
    renderer = None
    try:
        b = Browser(64, 64)
        try:
            renderer = b.evaluate(_WEBGL_PROBE)
        finally:
            b.close()
    except VSError:
        renderer = None
    data[exe] = renderer
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(data, indent=1))
    except OSError:
        pass
    return bool(renderer)


def webgl_renderer() -> str | None:
    if not webgl_available():
        return None
    try:
        return json.loads((CACHE / "webgl.json").read_text()).get(find_browser())
    except (OSError, ValueError):
        return None


def font_faces() -> list[dict]:
    from .fonts import faces
    return faces()


def style_meta(style: dict | None) -> dict | None:
    """The part of a style the page needs: font stacks and design tokens (become CSS variables)."""
    if not style:
        return None
    f = style.get("fonts", {})

    def stack(name, fallback):
        return f'"{name}", {fallback}' if name else fallback
    return {
        "id": style.get("id"),
        "fonts": {
            "display": stack(f.get("display"), '"Helvetica Neue", "Segoe UI", Arial, sans-serif'),
            "body": stack(f.get("body"), '"Helvetica Neue", "Segoe UI", Arial, sans-serif'),
            "serif": stack(f.get("serif"), 'Georgia, "Times New Roman", serif'),
            "impact": stack(f.get("impact") or f.get("display"), 'Impact, "Arial Black", sans-serif'),
            "mono": stack(f.get("mono"), 'ui-monospace, Consolas, monospace'),
        },
        "tokens": style.get("tokens", {}),
    }


def render_html(html_path: str | Path, out_path: str | Path, *, width: int, height: int, fps: float,
                duration: float, params: dict | None = None, alpha: bool = True, style: dict | None = None) -> Path:
    """Render a seekable HTML page to a video file.

    alpha=True  -> .mov with transparency (ProRes 4444 or PNG), to be composited over footage.
    alpha=False -> .mp4 (H.264), for full-screen motion graphics.
    """
    html_path = Path(html_path).resolve()
    out_path = Path(out_path)
    frames = max(1, round(duration * fps))
    meta = {"width": width, "height": height, "fps": fps, "duration": duration,
            "fonts": font_faces() + list((style or {}).get("_faces", [])),
            "library": LIBRARY.resolve().as_uri(), "style": style_meta(style)}
    step(f"rendering motion graphic {html_path.parent.name} ({frames} frames at {width}x{height})")
    b = Browser(width, height)
    enc = None
    try:
        b.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)
        if alpha:
            b.call("Emulation.setDefaultBackgroundColorOverride", color={"r": 0, "g": 0, "b": 0, "a": 0})
        boot = f"window.VS_PARAMS = {json.dumps(params or {})}; window.VS_META = {json.dumps(meta)};"
        b.call("Page.addScriptToEvaluateOnNewDocument", source=boot)
        b.call("Page.navigate", url=html_path.as_uri())
        deadline = time.time() + 30
        while time.time() < deadline:
            if b.evaluate("document.readyState") == "complete":
                break
            time.sleep(0.05)
        b.evaluate("(window.__vsReadyPromise || Promise.resolve(true))", await_promise=True)
        if b.errors:
            raise VSError("The motion template has a script error: " + b.errors[0])

        if alpha:
            if ff.has_encoder("prores_ks"):
                vargs = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0"]
            else:
                vargs = ["-c:v", "png", "-pix_fmt", "rgba"]
            out_path = out_path.with_suffix(".mov")
        else:
            vargs = ff.h264_args(crf=16, preset="medium")
            out_path = out_path.with_suffix(".mp4")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        # Opaque scenes are captured as high-quality JPEG (about 2x faster than PNG); overlays need PNG alpha.
        shot_fmt = "png" if alpha else "jpeg"
        cmd = [ff.ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(fps),
               "-c:v", "png" if alpha else "mjpeg", "-i", "-", *vargs, "-r", str(fps), str(out_path)]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        prev_key, prev_png, captured = None, None, 0
        for i in range(frames):
            t = i / fps
            key = b.evaluate(f"window.__vsSeek ? window.__vsSeek({t}) : null", await_promise=True)
            if key is not None and key == prev_key and prev_png is not None:
                png = prev_png
            else:
                shot = b.call("Page.captureScreenshot", format=shot_fmt, fromSurface=True, captureBeyondViewport=False,
                              optimizeForSpeed=True, **({} if alpha else {"quality": 94}))
                png = base64.b64decode(shot["data"])
                captured += 1
            prev_key, prev_png = key, png
            enc.stdin.write(png)
            if b.errors:
                raise VSError("The motion template has a script error: " + b.errors[0])
        enc.stdin.close()
        err = enc.stderr.read().decode("utf-8", "replace")
        if enc.wait() != 0:
            raise VSError("ffmpeg could not encode the rendered frames:\n" + err[-800:])
        step(f"  done: {out_path.name} ({captured} unique frames captured)")
        return out_path
    finally:
        if enc and enc.poll() is None:
            enc.kill()
        b.close()


def screenshot_html(html_path: str | Path, png_out: str | Path, *, width: int, height: int, t: float = 0.0,
                    params: dict | None = None, duration: float = 5.0, alpha: bool = False,
                    style: dict | None = None, background: dict | None = None) -> Path:
    """Single still of a template at time t (used for previews and docs)."""
    b = Browser(width, height)
    try:
        meta = {"width": width, "height": height, "fps": 30, "duration": duration,
                "fonts": font_faces() + list((style or {}).get("_faces", [])),
                "library": LIBRARY.resolve().as_uri(), "style": style_meta(style)}
        b.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)
        if alpha or background:
            b.call("Emulation.setDefaultBackgroundColorOverride", color=background or {"r": 0, "g": 0, "b": 0, "a": 0})
        b.call("Page.addScriptToEvaluateOnNewDocument",
               source=f"window.VS_PARAMS = {json.dumps(params or {})}; window.VS_META = {json.dumps(meta)};")
        b.call("Page.navigate", url=Path(html_path).resolve().as_uri())
        while b.evaluate("document.readyState") != "complete":
            time.sleep(0.05)
        b.evaluate("(window.__vsReadyPromise || Promise.resolve(true))", await_promise=True)
        b.evaluate(f"window.__vsSeek && window.__vsSeek({t})", await_promise=True)
        shot = b.call("Page.captureScreenshot", format="png")
        Path(png_out).write_bytes(base64.b64decode(shot["data"]))
        return Path(png_out)
    finally:
        b.close()
