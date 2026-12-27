#!/usr/bin/env python3
"""HA WLED Emulator: pretends to be WLED controllers and passes the colour on to
Home Assistant lights, each lamp on its own IP address."""
import asyncio
import colorsys
import hashlib
import html
import json
import logging
import os
import signal
import socket
import subprocess
import time

from aiohttp import ClientSession, ClientTimeout, WSMsgType, web
from zeroconf import ServiceInfo
from zeroconf.asyncio import AsyncZeroconf

OPTIONS_PATH = "/data/options.json"
HA_API = "http://supervisor/core/api"
TOKEN = os.environ.get("SUPERVISOR_TOKEN", "")

IP_STATE_PATH = "/data/added_ips.json"
RAW_PORT = 19446  # fixed port used by the Jellyfin Ambilight plugin

DEFAULTS = {
    "lamps": [],
    "max_fps": 4,
    "max_total_fps": 6,
    "led_count": 30,
    "brightness_from_color": True,
    "turn_off_on_black": False,
    "off_threshold": 10,
    "min_change": 6,
    "min_brightness": 0,
    "max_brightness": 100,
    "color_mode": "average",
    "udp_port": 21324,
    "ddp_port": 4048,
    "mdns": True,
    "host_ip": "",
    "log_level": "info",
}

LIVE_TIMEOUT = 3.0  # seconds without packets -> "live": false

log = logging.getLogger("wled_emulator")

TRACE = 5  # even more detail than debug
logging.addLevelName(TRACE, "TRACE")
LOG_LEVELS = {"error": logging.ERROR, "warning": logging.WARNING,
              "info": logging.INFO, "debug": logging.DEBUG, "trace": TRACE}


def setup_logging(name):
    level = LOG_LEVELS.get(str(name).lower(), logging.INFO)
    logging.basicConfig(level=level,
                        format="%(asctime)s %(levelname)s %(message)s")
    # HTTP requests (the web page polls every 3 s) only show at trace
    logging.getLogger("aiohttp.access").setLevel(
        logging.INFO if level <= TRACE else logging.WARNING)
    # keep the libraries quiet at debug and trace
    for lib in ("zeroconf", "asyncio"):
        logging.getLogger(lib).setLevel(max(level, logging.WARNING))


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__NAME__</title>
<style>
body{margin:0;background:#111;color:#eee;font:16px system-ui,sans-serif}
main{max-width:420px;margin:auto;padding:20px}
h1{font-size:20px;text-align:center}
button,input{width:100%;box-sizing:border-box}
button{border:0;border-radius:10px;padding:14px;font:inherit;background:#333;color:#eee;cursor:pointer}
#power.on{background:#e8a317;color:#111}
label{display:block;margin:22px 0 8px}
input[type=color]{height:90px;border:0;background:none;padding:0;cursor:pointer}
#presets{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:12px}
#presets button{height:52px}
#status{margin-top:18px;text-align:center;color:#999;font-size:13px}
</style></head><body><main>
<h1>__NAME__</h1>
<button id="power" title="Turn the lamp on or off">Power</button>
<label for="bri">Brightness</label>
<input id="bri" type="range" min="1" max="255" title="Set the brightness">
<label for="color">Colour</label>
<input id="color" type="color" title="Pick a colour">
<div id="presets"></div>
<div id="status"></div>
</main><script>
const $ = id => document.getElementById(id);
const presets = {"Warm white":"#ffa757","White":"#ffffff","Red":"#ff0000","Orange":"#ff6a00",
  "Green":"#00ff00","Cyan":"#00ffff","Blue":"#0000ff","Purple":"#a000ff"};
let on = true, busy = false, queued = null;
const hex = c => "#" + c.map(v => v.toString(16).padStart(2,"0")).join("");
const rgb = h => [1,3,5].map(i => parseInt(h.substr(i,2),16));
function show(s){
  on = s.on;
  $("power").className = on ? "on" : "";
  $("power").textContent = on ? "On" : "Off";
  if (document.activeElement !== $("bri")) $("bri").value = s.bri;
  if (document.activeElement !== $("color")) $("color").value = hex(s.seg[0].col[0]);
}
async function send(body){
  queued = Object.assign(queued || {}, body);
  if (busy) return;
  busy = true;
  while (queued){
    const b = queued; queued = null;
    try {
      const r = await fetch("json/state", {method:"POST", body:JSON.stringify({...b, v:true})});
      show(await r.json()); $("status").textContent = "";
    } catch(e) { $("status").textContent = "No connection"; }
  }
  busy = false;
}
async function refresh(){
  if (busy) return;
  try {
    const s = await (await fetch("json/state")).json();
    const i = await (await fetch("json/info")).json();
    show(s);
    $("status").textContent = i.live ? "Ambilight is streaming and overrides manual colours" : "";
  } catch(e) { $("status").textContent = "No connection"; }
}
const setColor = h => { $("color").value = h; send({on:true, seg:[{col:[rgb(h)]}]}); };
$("power").onclick = () => send({on: !on});
$("bri").oninput = e => send({on:true, bri:+e.target.value});
$("color").oninput = e => setColor(e.target.value);
for (const [name, value] of Object.entries(presets)){
  const b = document.createElement("button");
  b.style.background = value; b.title = name; b.setAttribute("aria-label", name);
  b.onclick = () => setColor(value);
  $("presets").appendChild(b);
}
refresh(); setInterval(refresh, 3000);
</script></body></html>
"""


def load_options():
    opts = dict(DEFAULTS)
    try:
        with open(OPTIONS_PATH) as f:
            opts.update(json.load(f))
    except Exception as err:  # noqa: BLE001
        print(f"Could not load the options, using the defaults: {err}")
    return opts


def lamp_options(opts, lamp):
    """General options, overridden by what is filled in for the lamp itself."""
    o = {k: v for k, v in opts.items() if k != "lamps"}
    o.update({k: v for k, v in lamp.items() if v not in (None, "")})
    o["max_fps"] = max(1, min(4, int(o["max_fps"])))
    o["max_brightness"] = max(1, min(100, int(o["max_brightness"])))
    o["min_brightness"] = max(0, min(o["max_brightness"], int(o["min_brightness"])))
    return o


def detect_ip(override=""):
    if override:
        return override
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # UDP connect: sends nothing
        return s.getsockname()[0]
    except Exception:  # noqa: BLE001
        return "127.0.0.1"
    finally:
        s.close()


class UdpProtocol(asyncio.DatagramProtocol):
    def __init__(self, handler):
        self.handler = handler

    def datagram_received(self, data, addr):
        try:
            self.handler(data)
        except Exception:  # noqa: BLE001
            log.exception("Error while handling a UDP packet")


class IpManager:
    """Adds extra IP addresses to the network interface and removes them again."""

    def __init__(self, host_ip):
        self.host_ip = host_ip
        self.iface, self.prefix = self._find_iface(host_ip)
        self.wanted = []

    @staticmethod
    def _run(*cmd):
        return subprocess.run(cmd, capture_output=True, text=True, check=False)

    def _addresses(self):
        """All IPv4 addresses as (interface, ip, prefix)."""
        out = self._run("ip", "-o", "-4", "addr", "show").stdout
        result = []
        for line in out.splitlines():
            parts = line.split()
            if len(parts) > 3 and parts[2] == "inet":
                ip, _, prefix = parts[3].partition("/")
                result.append((parts[1], ip, int(prefix or 32)))
        return result

    def _find_iface(self, ip):
        for iface, addr, prefix in self._addresses():
            if addr == ip:
                return iface, prefix
        raise RuntimeError(f"No network interface found with IP {ip}; set host_ip")

    def _save(self, ips):
        with open(IP_STATE_PATH, "w") as f:
            json.dump(ips, f)

    def cleanup(self):
        """Remove only the addresses this app added itself."""
        try:
            with open(IP_STATE_PATH) as f:
                old = json.load(f)
        except (OSError, ValueError):
            return
        for iface, ip, prefix in self._addresses():
            if ip in old and ip != self.host_ip:
                self._run("ip", "addr", "del", f"{ip}/{prefix}", "dev", iface)
                log.info("Extra IP %s removed", ip)
        self._save([])

    def _in_use(self, ip):
        res = self._run("arping", "-D", "-q", "-c", "2", "-w", "3",
                        "-I", self.iface, ip)
        if res.returncode not in (0, 1):
            log.warning("Could not check whether %s is free: %s",
                        ip, res.stderr.strip())
        return res.returncode == 1

    def add(self, ip):
        if ip == self.host_ip:
            return True
        if any(addr == ip for _, addr, _ in self._addresses()):
            log.info("IP %s is already on this machine", ip)
            return True
        if self._in_use(ip):
            log.error("IP %s is already in use on your network, lamp skipped", ip)
            return False
        res = self._run("ip", "addr", "add", f"{ip}/{self.prefix}", "dev", self.iface)
        if res.returncode != 0:
            log.error("Adding IP %s failed: %s", ip, res.stderr.strip())
            return False
        self.wanted.append(ip)
        self._save(self.wanted)
        log.info("Extra IP %s/%s added on %s", ip, self.prefix, self.iface)
        return True

    async def watch(self):
        """Put addresses back when the system has removed them."""
        while True:
            await asyncio.sleep(30)
            present = {addr for _, addr, _ in self._addresses()}
            for ip in self.wanted:
                if ip not in present:
                    log.warning("IP %s disappeared, adding it again", ip)
                    self._run("ip", "addr", "add", f"{ip}/{self.prefix}",
                              "dev", self.iface)


class Lamp:
    def __init__(self, opts, ip, session):
        self.o = opts
        self.ip = ip
        self.name = opts["name"]
        digest = hashlib.sha1(f"{ip}-{self.name}".encode()).hexdigest()
        self.mac = "02" + digest[:10]  # unique, locally administered MAC
        self.start = time.monotonic()
        self.last_packet = 0.0
        self._last_rgb = None

        # WLED state
        self.on = True
        self.bri = 255
        self.bri_set = False
        self.color = (255, 255, 255)

        # Realtime frame (index -> rgb)
        self.frame = {}

        # Rate limiter: only the newest value counts
        self.pending = None  # (color, on)
        self.last_sent = None  # ("on", data) or ("off",)
        self.last_call = 0.0
        self.busy = False

        self.session = session
        self.runner = None
        self.transports = []
        self.clients = set()  # open WebSocket connections

        # What the WLED UDP port is receiving: raw RGB or a WLED format
        self.udp_raw = False
        self.udp_last = 0.0

    # ---------- Realtime protocols ----------
    def _set_px(self, idx, r, g, b):
        if 0 <= idx < self.o["led_count"]:
            self.frame[idx] = (r, g, b)

    def _dominant(self, px):
        """Dominant colour: hue buckets, weighted towards bright, saturated pixels."""
        buckets = [[0.0, 0.0, 0.0, 0.0] for _ in range(12)]
        for r, g, b in px:
            h, sat, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            w = sat * val + 0.001
            bk = buckets[int(h * 12) % 12]
            bk[0] += w
            bk[1] += w * r
            bk[2] += w * g
            bk[3] += w * b
        best = max(buckets, key=lambda x: x[0])
        return (round(best[1] / best[0]), round(best[2] / best[0]),
                round(best[3] / best[0]))

    def _frame_done(self):
        if not self.frame:
            return
        px = list(self.frame.values())
        if self.o["color_mode"] == "dominant":
            r, g, b = self._dominant(px)
        else:
            n = len(px)
            r = sum(c[0] for c in px) // n
            g = sum(c[1] for c in px) // n
            b = sum(c[2] for c in px) // n
        self.last_packet = time.monotonic()
        self.color = (r, g, b)
        self.pending = ((r, g, b), True)  # replaces the previous one, no queue

    @staticmethod
    def _wled_fits(data):
        """True when the length matches the WLED realtime format in byte 0."""
        proto, n = data[0], len(data)
        if proto in (1, 3):  # WARLS, DRGBW: 2-byte header, 4 bytes per LED
            return n > 2 and (n - 2) % 4 == 0
        if proto == 2:  # DRGB: 2-byte header, 3 bytes per LED
            return n > 2 and (n - 2) % 3 == 0
        if proto == 4:  # DNRGB: 4-byte header, 3 bytes per LED
            return n > 4 and (n - 4) % 3 == 0
        if proto == 5:  # DNRGBW: 4-byte header, 4 bytes per LED
            return n > 4 and (n - 4) % 4 == 0
        return False

    def _udp_is_raw(self, data):
        """Raw RGB or a WLED format? None when it is neither.

        A packet that fits only one of them is read that way. A packet that
        fits both (raw RGB whose first red value is 1 or 3, for example) is read
        like the packets before it while the stream lasts, and as WLED when it
        starts a stream.
        """
        wled = self._wled_fits(data)
        raw = len(data) % 3 == 0
        now = time.monotonic()
        if wled and raw:
            is_raw = self.udp_raw and now - self.udp_last < LIVE_TIMEOUT
        elif wled or raw:
            is_raw = raw
        else:
            return None
        self.udp_raw, self.udp_last = is_raw, now
        return is_raw

    def handle_wled_udp(self, data):
        """WLED UDP realtime: 1 WARLS, 2 DRGB, 3 DRGBW, 4 DNRGB, 5 DNRGBW."""
        log.log(TRACE, "%s: UDP packet, %d bytes, start: %s",
                self.name, len(data), data[:8].hex())
        if len(data) < 2:
            return
        is_raw = self._udp_is_raw(data)
        if is_raw is None:
            log.log(TRACE, "%s: UDP packet in no known format, ignored", self.name)
            return
        if not self.live:
            log.info("%s: UDP stream started (%s): %d bytes, start: %s",
                     self.name, "raw RGB" if is_raw else "WLED", len(data),
                     data[:8].hex())
        if is_raw:  # raw RGB stream without a header
            for i in range(0, len(data), 3):
                self._set_px(i // 3, data[i], data[i + 1], data[i + 2])
            self._frame_done()
            return
        proto, p = data[0], data[2:]
        if proto == 1:  # WARLS: [idx, r, g, b]
            for i in range(0, len(p) - 3, 4):
                self._set_px(p[i], p[i + 1], p[i + 2], p[i + 3])
        elif proto == 2:  # DRGB
            for i in range(0, len(p) - 2, 3):
                self._set_px(i // 3, p[i], p[i + 1], p[i + 2])
        elif proto == 3:  # DRGBW
            for i in range(0, len(p) - 3, 4):
                self._set_px(i // 4, p[i], p[i + 1], p[i + 2])
        elif proto in (4, 5):  # DNRGB / DNRGBW
            if len(p) < 2:
                return
            start = (p[0] << 8) | p[1]
            stride = 3 if proto == 4 else 4
            q = p[2:]
            for i in range(0, len(q) - (stride - 1), stride):
                self._set_px(start + i // stride, q[i], q[i + 1], q[i + 2])
        else:
            return
        self._frame_done()

    def handle_raw(self, data):
        """Raw RGB without a header (port 19446)."""
        log.log(TRACE, "%s: raw packet, %d bytes, start: %s",
                self.name, len(data), data[:8].hex())
        if not self.live:
            log.info("%s: stream started on port %s: %d bytes",
                     self.name, RAW_PORT, len(data))
        for i in range(0, len(data) - 2, 3):
            self._set_px(i // 3, data[i], data[i + 1], data[i + 2])
        self._frame_done()

    def handle_ddp(self, data):
        log.log(TRACE, "%s: DDP packet, %d bytes, start: %s",
                self.name, len(data), data[:8].hex())
        if len(data) < 10:
            return
        flags, dtype = data[0], data[2]
        offset = int.from_bytes(data[4:8], "big")
        hdr = 14 if flags & 0x10 else 10
        stride = 4 if ((dtype >> 3) & 7) == 3 else 3
        p = data[hdr:]
        base = offset // stride
        for i in range(0, len(p) - (stride - 1), stride):
            self._set_px(base + i // stride, p[i], p[i + 1], p[i + 2])
        self._frame_done()

    # ---------- Rate limiter + HA ----------
    def _scale(self, x):
        """Scale 0-255 to the min..max brightness range."""
        lo = self.o["min_brightness"] * 255 / 100
        hi = self.o["max_brightness"] * 255 / 100
        return max(1, min(255, round(lo + (hi - lo) * x / 255)))

    def _build(self, color, on):
        if not on:
            return ("off",)
        r, g, b = color
        mx = max(r, g, b)
        data = {"entity_id": self.o["entity"], "transition": 0}
        limit = self.o["off_threshold"]
        if self.last_sent and self.last_sent[0] == "off":
            limit += 8  # hysteresis: stops on/off flicker around the threshold
        if self.o["turn_off_on_black"] and mx <= limit:
            return ("off",)
        if mx == 0:
            data["brightness"] = self._scale(0)
            return ("on", data)
        if self.o["brightness_from_color"]:
            if mx >= 20 or self._last_rgb is None:
                rgb = [round(c * 255 / mx) for c in color]
                if mx >= 20:
                    self._last_rgb = rgb
            else:  # too dark: keep the hue, only lower the brightness
                rgb = self._last_rgb
            data["rgb_color"] = rgb
            data["brightness"] = self._scale(mx * self.bri / 255)
        else:
            data["rgb_color"] = [r, g, b]
            if (self.bri_set or self.bri < 255 or self.o["max_brightness"] < 100
                    or self.o["min_brightness"] > 0):
                data["brightness"] = self._scale(self.bri)
        return ("on", data)

    def _changed(self, new):
        old = self.last_sent
        if old is None or old[0] != new[0]:
            return True
        if new[0] == "off":
            return False
        a, b = old[1], new[1]
        diff = abs(a.get("brightness", 0) - b.get("brightness", 0))
        ra, rb = a.get("rgb_color"), b.get("rgb_color")
        if (ra is None) != (rb is None):
            return True
        if ra:
            diff = max(diff, *(abs(x - y) for x, y in zip(ra, rb)))
        return diff >= max(1, self.o["min_change"])

    async def _call(self, service, data):
        try:
            async with self.session.post(
                f"{HA_API}/services/light/{service}", json=data
            ) as resp:
                if resp.status >= 300:
                    log.warning("HA %s -> HTTP %s", service, resp.status)
        except Exception as err:  # noqa: BLE001
            log.warning("HA call failed: %s", err)

    async def send(self, payload):
        try:
            if payload[0] == "off":
                await self._call(
                    "turn_off", {"entity_id": self.o["entity"], "transition": 0})
            else:
                await self._call("turn_on", payload[1])
        finally:
            self.busy = False

    # ---------- WLED JSON API ----------
    @property
    def live(self):
        return (time.monotonic() - self.last_packet) < LIVE_TIMEOUT

    def state_json(self):
        n = self.o["led_count"]
        return {
            "on": self.on,
            "bri": self.bri,
            "transition": 0,
            "ps": -1,
            "pl": -1,
            "nl": {"on": False, "dur": 60, "mode": 1, "tbri": 0, "rem": -1},
            "udpn": {"send": False, "recv": True, "sgrp": 1, "rgrp": 1},
            "lor": 0,
            "mainseg": 0,
            "seg": [
                {
                    "id": 0, "start": 0, "stop": n, "len": n, "grp": 1,
                    "spc": 0, "of": 0, "on": True, "frz": False, "bri": 255,
                    "cct": 127,
                    "col": [list(self.color), [0, 0, 0], [0, 0, 0]],
                    "fx": 0, "sx": 128, "ix": 128, "pal": 0,
                    "sel": True, "rev": False, "mi": False,
                }
            ],
        }

    def info_json(self):
        return {
            "ver": "0.14.4",
            "vid": 2312220,
            "leds": {
                "count": self.o["led_count"], "pwr": 0, "fps": self.o["max_fps"],
                "maxpwr": 0, "maxseg": 1, "seglc": [1], "lc": 1, "rgbw": False,
                "wv": 0, "cct": 0,
            },
            "str": False,
            "name": self.name,
            "udpport": self.o["udp_port"],
            "live": self.live,
            "liveseg": -1,
            "lm": "UDP" if self.live else "",
            "lip": "",
            "ws": len(self.clients),
            "fxcount": 1,
            "palcount": 1,
            "cpalcount": 0,
            "wifi": {"bssid": "00:00:00:00:00:00", "rssi": -50, "signal": 100,
                     "channel": 1},
            "fs": {"u": 1, "t": 983, "pmt": 0},
            "ndc": 0,
            "arch": "esp32",
            "core": "v3.3.6",
            "lwip": 0,
            "freeheap": 150000,
            "uptime": int(time.monotonic() - self.start),
            "time": "",
            "opt": 0,
            "brand": "WLED",
            "product": "FOSS",
            "mac": self.mac,
            "ip": self.ip,
        }

    def apply_state(self, body):
        if not isinstance(body, dict):
            return
        log.debug("%s: command received: %s", self.name, body)
        changed = False
        if body.get("on") is not None:
            v = body["on"]
            self.on = (not self.on) if v == "t" else bool(v)
            changed = True
        if "bri" in body:
            try:
                self.bri = max(1, min(255, int(body["bri"])))
                self.bri_set = True
                changed = True
            except (TypeError, ValueError):
                pass
        seg = body.get("seg")
        if isinstance(seg, dict):
            seg = [seg]
        if isinstance(seg, list) and seg and isinstance(seg[0], dict):
            col = seg[0].get("col")
            if isinstance(col, list) and col and isinstance(col[0], list) \
                    and len(col[0]) >= 3:
                self.color = tuple(max(0, min(255, int(c))) for c in col[0][:3])
                changed = True
        if changed:
            self.pending = (self.color, self.on)

    async def h_state(self, request):
        if request.method == "POST":
            try:
                body = await request.json()
            except Exception:  # noqa: BLE001
                return web.json_response({"error": "bad json"}, status=400)
            self.apply_state(body)
            if isinstance(body, dict) and body.get("v"):
                return web.json_response(self.state_json())
            return web.json_response({"success": True})
        return web.json_response(self.state_json())

    async def h_info(self, request):
        return web.json_response(self.info_json())

    async def h_root(self, request):
        if request.method == "POST":
            try:
                self.apply_state((await request.json()).get("state", {}))
            except Exception:  # noqa: BLE001
                pass
        return web.json_response({
            "state": self.state_json(),
            "info": self.info_json(),
            "effects": ["Solid"],
            "palettes": ["Default"],
        })

    # ---------- WebSocket (the WLED app uses it to show online/offline) ----------
    def state_info(self):
        return {"state": self.state_json(), "info": self.info_json()}

    async def _push(self, ws):
        """Send the state whenever it changes."""
        last = None
        while not ws.closed:
            current = (self.state_json(), self.live)
            if current != last:
                last = current
                try:
                    await ws.send_json(self.state_info())
                except (ConnectionError, RuntimeError):
                    return
            await asyncio.sleep(1)

    async def h_ws(self, request):
        ws = web.WebSocketResponse(heartbeat=30)
        await ws.prepare(request)
        self.clients.add(ws)
        log.debug("%s: WebSocket connected from %s", self.name, request.remote)
        push = asyncio.create_task(self._push(ws))
        try:
            async for msg in ws:
                if msg.type != WSMsgType.TEXT:
                    continue
                if msg.data == "p":
                    await ws.send_str("pong")
                    continue
                try:
                    body = json.loads(msg.data)
                except ValueError:
                    continue
                self.apply_state(body)
                await ws.send_json(self.state_info())
        finally:
            push.cancel()
            self.clients.discard(ws)
            log.debug("%s: WebSocket from %s closed", self.name, request.remote)
        return ws

    async def h_page(self, request):
        return web.Response(text=PAGE.replace("__NAME__", html.escape(self.name)),
                            content_type="text/html")

    def make_app(self):
        app = web.Application()
        app.router.add_route("*", "/json", self.h_root)
        app.router.add_route("*", "/json/state", self.h_state)
        app.router.add_get("/json/info", self.h_info)
        app.router.add_get("/json/eff", lambda r: web.json_response(["Solid"]))
        app.router.add_get("/json/pal", lambda r: web.json_response(["Default"]))
        app.router.add_get("/json/nodes", lambda r: web.json_response({"nodes": []}))
        app.router.add_get("/presets.json", lambda r: web.json_response({}))
        app.router.add_get("/", self.h_page)
        app.router.add_get("/ws", self.h_ws)
        return app

    # ---------- Listening on the lamp's own IP ----------
    async def listen(self):
        loop = asyncio.get_running_loop()
        ports = {RAW_PORT: self.handle_raw, self.o["ddp_port"]: self.handle_ddp}
        ports[self.o["udp_port"]] = self.handle_wled_udp
        for port, handler in ports.items():
            try:
                transport, _ = await loop.create_datagram_endpoint(
                    lambda h=handler: UdpProtocol(h), local_addr=(self.ip, port))
                self.transports.append(transport)
            except OSError as err:
                log.error("%s: UDP %s:%s not available (%s)",
                          self.name, self.ip, port, err)
        self.runner = web.AppRunner(self.make_app())
        await self.runner.setup()
        try:
            await web.TCPSite(self.runner, self.ip, self.o["http_port"]).start()
        except OSError as err:
            log.error("%s: HTTP %s:%s not available (%s); UDP keeps working",
                      self.name, self.ip, self.o["http_port"], err)
        log.info("%s ready: %s (HTTP %s) -> %s",
                 self.name, self.ip, self.o["http_port"], self.o["entity"])

    async def close(self):
        for transport in self.transports:
            transport.close()
        for ws in list(self.clients):
            await ws.close()
        if self.runner:
            await self.runner.cleanup()


async def register_mdns(azc, lamp):
    host = f"wled-{lamp.mac[-6:]}"
    for stype in ("_wled._tcp.local.", "_http._tcp.local."):
        info = ServiceInfo(
            stype,
            f"{lamp.name}.{stype}",
            addresses=[socket.inet_aton(lamp.ip)],
            port=lamp.o["http_port"],
            properties={"mac": lamp.mac},
            server=f"{host}.local.",
        )
        await azc.async_register_service(info, allow_name_change=True)


async def scheduler(lamps, total_fps):
    """Shares the updates fairly between the lamps, with one limit for all of them."""
    loop = asyncio.get_running_loop()
    interval = 1.0 / total_fps
    queue = list(lamps)
    tasks = set()
    streaming = set()
    while True:
        t0 = loop.time()
        for lamp in lamps:
            if lamp.live:
                streaming.add(lamp)
            elif lamp in streaming:
                streaming.discard(lamp)
                log.info("%s: stream stopped", lamp.name)
        for lamp in list(queue):
            if (lamp.pending is None or lamp.busy
                    or t0 - lamp.last_call < 1.0 / lamp.o["max_fps"] - 0.01):
                continue
            item, lamp.pending = lamp.pending, None
            payload = lamp._build(*item)
            if not lamp._changed(payload):
                continue
            lamp.last_sent, lamp.last_call, lamp.busy = payload, t0, True
            log.debug("%s -> %s", lamp.name, payload)
            task = asyncio.create_task(lamp.send(payload))
            tasks.add(task)
            task.add_done_callback(tasks.discard)
            queue.remove(lamp)
            queue.append(lamp)  # to the back of the queue
            break
        await asyncio.sleep(max(0.0, interval - (loop.time() - t0)))


async def run(opts):
    if not TOKEN:
        log.error("SUPERVISOR_TOKEN is missing")
    if not opts["lamps"]:
        log.error("No lamps set up; add them under 'lamps' in the configuration")

    loop = asyncio.get_running_loop()
    stop = asyncio.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stop.set)

    ips = IpManager(opts["host_ip"] or detect_ip())
    ips.cleanup()
    session = ClientSession(
        headers={"Authorization": f"Bearer {TOKEN}"},
        timeout=ClientTimeout(total=5),
    )
    azc = AsyncZeroconf() if opts["mdns"] else None
    lamps, used = [], set()
    try:
        for entry in opts["lamps"]:
            o = lamp_options(opts, entry)
            ip = o.get("ip") or ips.host_ip
            try:
                socket.inet_aton(ip)
            except OSError:
                log.error("%s: invalid IP %s", o["name"], ip)
                continue
            if ip in used:
                log.error("%s: IP %s is used twice, skipped", o["name"], ip)
                continue
            if not ips.add(ip):
                continue
            used.add(ip)
            lamp = Lamp(o, ip, session)
            await lamp.listen()
            lamps.append(lamp)
            if azc:
                await register_mdns(azc, lamp)

        total = max(1, min(20, int(opts["max_total_fps"])))
        tasks = [asyncio.create_task(scheduler(lamps, total)),
                 asyncio.create_task(ips.watch())]
        log.info("%d lamp(s) active, at most %d updates/s together", len(lamps), total)
        await stop.wait()
        for task in tasks:
            task.cancel()
    finally:
        if azc:
            await azc.async_unregister_all_services()
            await azc.async_close()
        for lamp in lamps:
            await lamp.close()
        await session.close()
        ips.cleanup()


def main():
    opts = load_options()
    setup_logging(opts["log_level"])
    asyncio.run(run(opts))


if __name__ == "__main__":
    main()
