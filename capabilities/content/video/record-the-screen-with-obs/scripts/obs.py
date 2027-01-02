#!/usr/bin/env python3
"""Drive the recording of OBS Studio on this machine, through obs-websocket 5.

It starts, pauses, resumes, marks and stops a recording, saves an image of what OBS
is recording, and says where, how and with which sound it records. It only speaks to
a server on a loopback address and has no command that streams, so nothing it does
sends the picture or the sound off this machine. The password comes from a file or
from OBS_WEBSOCKET_PASSWORD, never from the command line.

  check            what OBS is, where and how it records, and what would stop it
  status           whether it records, for how long and how much
  start            start recording
  pause, resume    pause or resume the recording
  mark NAME        name this moment; the marks go next to the file when it stops
  stop             stop and print the file
  screenshot FILE  save what OBS records now as an image (.png or .jpg)

Exit status: 0 done, 1 not done (the reason is printed), 2 error.
"""
import argparse
import base64
import datetime
import hashlib
import ipaddress
import json
import os
import re
import socket
import struct
import sys
from pathlib import Path
from urllib.parse import urlsplit

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"  # RFC 6455, section 1.3
OUTPUTS = 1 << 6  # EventSubscription::Outputs: the events of the record output, and no others
LARGEST = 16 << 20
CHAPTERS = {"hybrid_mp4", "hybrid_mov"}  # OBS writes chapter markers only into these
LOST = {"mp4", "mov"}  # OBS's own warning: unrecoverable if the file cannot be finalised
CLOSED = {4009: "OBS refused the password", 4010: "OBS speaks another version of the protocol",
          4011: "OBS ended the session", 4012: "OBS does not support that on this machine"}
WHY = {207: "OBS is not ready yet", 500: "OBS is already recording", 501: "OBS is not recording",
       502: "the recording is paused", 503: "the recording is not paused", 504: "the record output is disabled in OBS",
       600: "OBS has nothing by that name"}


class Failure(Exception):
    code = 2


class NotDone(Failure):
    code = 1


class Refused(Exception):
    def __init__(self, request, code, comment):
        super().__init__(f"{request}: {WHY.get(code, comment or f'code {code}')}")
        self.request, self.status = request, code


class Closed(Exception):
    def __init__(self, code, reason=""):
        super().__init__(code)
        self.code, self.reason = code, reason


def b64sha256(text):
    return base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode()


def loopback(url):
    """Host, port and the addresses to try, refusing any that is not this machine."""
    u = urlsplit(url)
    try:
        port = u.port or 4455
    except ValueError:
        raise Failure(f"{url}: the port is not a number")
    if u.scheme != "ws" or not u.hostname:
        raise Failure(f"{url}: give a ws:// address, such as ws://127.0.0.1:4455")
    try:
        found = socket.getaddrinfo(u.hostname, port, type=socket.SOCK_STREAM)
    except socket.gaierror as e:
        raise Failure(f"{u.hostname}: {e.strerror}")
    addresses = []
    for family, _, _, _, where in found:
        ip = ipaddress.ip_address(where[0].split("%")[0])
        ip = getattr(ip, "ipv4_mapped", None) or ip
        if not ip.is_loopback:
            raise Failure(f"refused: {u.hostname} is {ip}, not this machine. This tool only speaks to OBS on a loopback "
                          "address, so that nothing it does leaves the machine")
        addresses.append((family, where))
    addresses.sort(key=lambda a: a[0] != socket.AF_INET)
    return u.hostname, port, addresses


class Wire:
    """A WebSocket client (RFC 6455) over one TCP connection, text frames only."""

    def __init__(self, url, timeout):
        host, port, addresses = loopback(url)
        self.where = f"{host}:{port}"
        self.sock, last = None, None
        for family, where in addresses:
            try:
                self.sock = socket.socket(family, socket.SOCK_STREAM)
                self.sock.settimeout(timeout)
                self.sock.connect(where)
                break
            except OSError as e:
                self.sock.close()
                self.sock, last = None, e
        if self.sock is None:
            raise Failure(f"nothing answers at {self.where} ({(last.strerror or last) if last else 'no address'}): is OBS open, with "
                          "Tools, WebSocket Server Settings, Enable WebSocket server?")
        self.buf = b""
        key = base64.b64encode(os.urandom(16)).decode()
        name = f"[{host}]" if ":" in host else host
        self.sock.sendall((f"GET / HTTP/1.1\r\nHost: {name}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                           f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n"
                           "Sec-WebSocket-Protocol: obswebsocket.json\r\n\r\n").encode())
        while b"\r\n\r\n" not in self.buf:
            if len(self.buf) > 16384:
                raise Failure(f"{self.where} does not answer as a WebSocket server")
            self.buf += self._recv()
        head, self.buf = self.buf.split(b"\r\n\r\n", 1)
        lines = head.decode("latin-1").split("\r\n")
        headers = {k.strip().lower(): v.strip() for k, _, v in (l.partition(":") for l in lines[1:])}
        accept = base64.b64encode(hashlib.sha1((key + GUID).encode()).digest()).decode()
        if lines[0].split()[1:2] != ["101"] or headers.get("sec-websocket-accept") != accept:
            raise Failure(f"{self.where} does not answer as a WebSocket server: {lines[0][:80]}")

    def _recv(self):
        try:
            chunk = self.sock.recv(65536)
        except socket.timeout:
            raise Failure(f"OBS did not answer in time at {self.where}")
        except OSError as e:
            raise Failure(f"the connection to {self.where} failed: {e.strerror}")
        if not chunk:
            raise Closed(1006, "the connection was cut")
        return chunk

    def _take(self, n):
        while len(self.buf) < n:
            self.buf += self._recv()
        data, self.buf = self.buf[:n], self.buf[n:]
        return data

    def _frame(self, opcode, payload):
        n, mask = len(payload), os.urandom(4)
        head = bytes([0x80 | opcode])
        head += bytes([0x80 | n]) if n < 126 else bytes([0xFE]) + struct.pack("!H", n) if n < 65536 else bytes([0xFF]) + struct.pack("!Q", n)
        self.sock.sendall(head + mask + xor(payload, mask))

    def send(self, message):
        self._frame(1, json.dumps(message, ensure_ascii=False).encode("utf-8"))

    def recv(self):
        parts = []
        while True:
            first, second = self._take(2)
            opcode, n = first & 0x0F, second & 0x7F
            n = struct.unpack("!H", self._take(2))[0] if n == 126 else struct.unpack("!Q", self._take(8))[0] if n == 127 else n
            if n > LARGEST:
                raise Failure("OBS sent a message larger than 16 MiB")
            mask = self._take(4) if second & 0x80 else None
            data = self._take(n)
            data = xor(data, mask) if mask else data
            if opcode == 8:
                raise Closed(struct.unpack("!H", data[:2])[0] if len(data) >= 2 else 1005, data[2:].decode("utf-8", "replace"))
            if opcode == 9:
                self._frame(10, data)
                continue
            if opcode == 10:
                continue
            parts.append(data)
            if first & 0x80:
                try:
                    return json.loads(b"".join(parts).decode("utf-8"))
                except ValueError:
                    raise Failure("OBS sent a message that is not JSON")

    def close(self):
        try:
            self._frame(8, struct.pack("!H", 1000))
        except OSError:
            pass
        self.sock.close()


def xor(data, mask):
    n = len(data)
    key = (mask * (n // 4 + 1))[:n]
    return (int.from_bytes(data, "big") ^ int.from_bytes(key, "big")).to_bytes(n, "big")


def covers(sent, wanted):
    if isinstance(wanted, dict):
        return isinstance(sent, dict) and all(k in sent and covers(sent[k], v) for k, v in wanted.items())
    return sent == wanted


class Replay:
    """A session written down, played instead of a connection: what OBS says, and what the tool must say."""

    def __init__(self, path):
        self.where, self.steps = f"{Path(path).name} (replayed)", []
        try:
            text = Path(path).read_text("utf-8")
        except OSError as e:
            raise Failure(f"{path}: {e.strerror}")
        for n, line in enumerate(text.splitlines(), 1):
            if line.strip() and not line.lstrip().startswith("#"):
                try:
                    step = json.loads(line)
                except ValueError:
                    raise Failure(f"{path}:{n}: not JSON")
                if not isinstance(step, dict) or len(step) != 1 or set(step) - {"obs", "tool"}:
                    raise Failure(f"{path}:{n}: each line is {{\"obs\": message}} or {{\"tool\": message}}")
                self.steps.append(step)

    def send(self, message):
        if not self.steps or "tool" not in self.steps[0]:
            raise Failure(f"replay: the session does not expect {json.dumps(message)[:160]}")
        wanted = self.steps.pop(0)["tool"]
        if not covers(message, wanted):
            raise Failure(f"replay: the session expects {json.dumps(wanted)[:160]} but the tool sent {json.dumps(message)[:160]}")

    def recv(self):
        if not self.steps or "obs" not in self.steps[0]:
            raise Failure("replay: the session has nothing more from OBS")
        return self.steps.pop(0)["obs"]

    def close(self):
        pass


class OBS:
    def __init__(self, wire, password):
        self.wire, self.n, self.events = wire, 0, []
        hello = self._expect(0)
        self.versions = hello.get("obsStudioVersion", "?"), hello.get("obsWebSocketVersion", "?")
        identify = {"rpcVersion": 1, "eventSubscriptions": OUTPUTS}
        self.password = "authentication" in hello
        if self.password:
            if password is None:
                raise NotDone("OBS asks for a password: put it in a file and give --password-file, or set "
                              "OBS_WEBSOCKET_PASSWORD. OBS shows it in Tools, WebSocket Server Settings, Show Connect Info")
            a = hello["authentication"]
            identify["authentication"] = b64sha256(b64sha256(password + a["salt"]) + a["challenge"])
        self.wire.send({"op": 1, "d": identify})
        self._expect(2)

    def _next(self):
        try:
            m = self.wire.recv()
        except Closed as e:
            raise Failure(CLOSED.get(e.code) or f"OBS closed the connection ({e.code}{': ' + e.reason if e.reason else ''})")
        if not isinstance(m, dict) or not isinstance(m.get("d", {}), dict):
            raise Failure("OBS sent something that is not a message of obs-websocket")
        return m

    def _expect(self, op):
        while True:
            m = self._next()
            if m.get("op") == op:
                return m.get("d") or {}
            if m.get("op") != 5:
                raise Failure(f"OBS sent message {m.get('op')} where {op} was due: is this obs-websocket 5?")
            self.events.append(m.get("d") or {})

    def call(self, request, **data):
        self.n += 1
        d = {"requestType": request, "requestId": str(self.n)}
        if data:
            d["requestData"] = data
        self.wire.send({"op": 6, "d": d})
        while True:
            m = self._next()
            answer = m.get("d") or {}
            if m.get("op") == 7 and answer.get("requestId") == d["requestId"]:
                status = answer.get("requestStatus") or {}
                if not status.get("result"):
                    raise Refused(request, status.get("code"), status.get("comment"))
                return answer.get("responseData") or {}
            if m.get("op") == 5:
                self.events.append(answer)

    def value(self, category, name):
        r = self.call("GetProfileParameter", parameterCategory=category, parameterName=name)
        v = r.get("parameterValue")
        return v if v not in (None, "") else r.get("defaultParameterValue")

    def output(self):
        """How the record output is set in the current profile (keys read from OBS's frontend/utility)."""
        advanced = (self.value("Output", "Mode") or "Simple").lower() == "advanced"
        if advanced and (self.value("AdvOut", "RecType") or "Standard").lower() == "ffmpeg":
            to_file = (self.value("AdvOut", "FFOutputToFile") or "true").lower() in ("true", "1")
            return {"mode": "Advanced, custom FFmpeg", "format": "custom", "tracks": [], "to_address": not to_file}
        section = "AdvOut" if advanced else "SimpleOutput"
        fmt = self.value(section, "RecFormat2") or "?"
        try:
            mask = int(self.value(section, "RecTracks") or 1)
        except ValueError:
            mask = 1
        return {"mode": "Advanced" if advanced else "Simple", "format": fmt,
                "tracks": [i + 1 for i in range(6) if mask & (1 << i)], "to_address": False}

    def close(self):
        self.wire.close()


def clock(ms):
    s = int(ms or 0) // 1000
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"


def size(n):
    n = float(n or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1000 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1000


def session_file(folder, where):
    return Path(folder) / ("session-" + re.sub(r"[^A-Za-z0-9.]+", "-", where).strip("-") + ".json")


def load(path):
    try:
        return json.loads(path.read_text("utf-8"))
    except FileNotFoundError:
        return None
    except ValueError:
        raise Failure(f"{path} is damaged: move it aside and try again")


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def program_scene(obs):
    r = obs.call("GetCurrentProgramScene")
    return r.get("sceneName") or r.get("currentProgramSceneName")


def streaming(obs):
    return bool(obs.call("GetStreamStatus").get("outputActive"))


def check(obs, args):
    v = obs.call("GetVersion")
    rec, folder = obs.call("GetRecordStatus"), obs.call("GetRecordDirectory").get("recordDirectory", "?")
    out, live = obs.output(), streaming(obs)
    scene = program_scene(obs)
    items = [i for i in obs.call("GetSceneItemList", sceneName=scene).get("sceneItems", []) if i.get("sceneItemEnabled", True)]
    special = obs.call("GetSpecialInputs")
    audio = {}
    for role, key in (("desktop", "desktop1"), ("desktop 2", "desktop2"), ("microphone", "mic1"), ("microphone 2", "mic2")):
        if special.get(key):
            audio[role] = {"name": special[key], "muted": bool(obs.call("GetInputMute", inputName=special[key]).get("inputMuted"))}
    free = obs.call("GetStats").get("availableDiskSpace")
    problems, warnings = [], []
    if out["to_address"]:
        problems.append("OBS is set to record to an address, not to a file: what it records would leave this machine "
                        "(Settings, Output, Recording, Type)")
    if live:
        warnings.append("OBS is also streaming: what it streams leaves this machine")
    if out["format"] in LOST:
        warnings.append(f"a {out['format']} file is lost if OBS or the machine stops before the recording ends; "
                        "OBS suggests MKV, and hybrid MP4 also survives")
    if not audio:
        warnings.append("OBS has no desktop audio and no microphone: the recording will have no sound")
    elif all(a["muted"] for a in audio.values()):
        warnings.append("every audio input is muted: the recording will be silent")
    else:
        warnings += [f"the {role} \"{a['name']}\" is muted: it will not be heard" for role, a in audio.items() if a["muted"]]
    if free is not None and float(free) < 2048:
        warnings.append(f"only {float(free) / 1000:.1f} GB free where OBS records")
    report = {"obs": v.get("obsVersion"), "obs_websocket": v.get("obsWebSocketVersion"), "platform": v.get("platformDescription"),
              "address": obs.wire.where, "password": obs.password, "recording": bool(rec.get("outputActive")),
              "paused": bool(rec.get("outputPaused")), "duration": clock(rec.get("outputDuration")), "directory": folder,
              **out, "free_mb": free, "streaming": live, "scene": scene,
              "sources": [{"name": i.get("sourceName"), "kind": i.get("inputKind") or "scene"} for i in items],
              "audio": audio, "chapters_in_file": out["format"] in CHAPTERS, "problems": problems, "warnings": warnings}
    lines = [f"OBS Studio {report['obs']}, obs-websocket {report['obs_websocket']}, {report['platform']}, at {report['address']}"
             f"{' with a password' if obs.password else ', without a password'}",
             (f"Recording for {report['duration']}{' (paused)' if report['paused'] else ''}. " if report["recording"] else "Not recording. ")
             + f"Files go to {folder} as {out['format']} ({out['mode']} output"
             + (f", audio tracks {', '.join(map(str, out['tracks']))})" if out["tracks"] else ")")
             + (f"; {float(free) / 1000:.1f} GB free" if free is not None else ""),
             f"Records scene \"{scene}\": " + (", ".join(f"{s['name']} ({s['kind']})" for s in report["sources"][:6]) or "nothing in it")
             + (f" and {len(report['sources']) - 6} more" if len(report["sources"]) > 6 else ""),
             "Sound: " + (", ".join(f"{role} \"{a['name']}\" {'muted' if a['muted'] else 'on'}" for role, a in audio.items()) or "none"),
             "Marks: kept in FILE.marks.json" + (", and written into the file as chapters" if report["chapters_in_file"] else "")]
    lines += [f"warning: {w}" for w in warnings] + [f"not ready: {p}" for p in problems]
    lines.append("Ready to record on this machine" if not problems else "Not ready")
    return report, lines, 1 if problems else 0


def status(obs, args):
    rec, live = obs.call("GetRecordStatus"), streaming(obs)
    state = load(session_file(args.state, obs.wire.where)) or {}
    report = {"recording": bool(rec.get("outputActive")), "paused": bool(rec.get("outputPaused")),
              "duration": clock(rec.get("outputDuration")), "bytes": rec.get("outputBytes"), "streaming": live,
              "marks": len(state.get("marks", [])), "directory": state.get("directory")}
    if report["recording"]:
        line = (f"Recording for {report['duration']}{' (paused)' if report['paused'] else ''}, {size(report['bytes'])}"
                + (f", into {report['directory']}" if report["directory"] else "") + f"; {report['marks']} marks")
    else:
        line = "Not recording"
    return report, [line] + (["warning: OBS is also streaming: what it streams leaves this machine"] if live else []), 0


def start(obs, args):
    rec = obs.call("GetRecordStatus")
    if rec.get("outputActive"):
        raise NotDone(f"OBS is already recording, for {clock(rec.get('outputDuration'))}")
    out = obs.output()
    if out["to_address"]:
        raise NotDone("OBS is set to record to an address, not to a file: what it records would leave this machine. "
                      "Set Settings, Output, Recording, Type to Standard, or to a file")
    folder = obs.call("GetRecordDirectory").get("recordDirectory")
    live = streaming(obs)
    obs.call("StartRecord")
    if not obs.call("GetRecordStatus").get("outputActive"):
        raise Failure("OBS accepted the start but is not recording: look at OBS for the reason")
    path = session_file(args.state, obs.wire.where)
    old = load(path)
    if old is not None:
        path.replace(path.with_name(path.stem + "-" + (old.get("started_at") or "unknown").replace(":", "") + ".json"))
    save(path, {"schema": 1, "started_at": now(), "directory": folder, "format": out["format"], "tracks": out["tracks"],
                "marks": [], "pauses": []})
    report = {"recording": True, "directory": folder, **out, "streaming": live}
    lines = [f"Recording into {folder} ({out['format']}" + (f", audio tracks {', '.join(map(str, out['tracks']))})" if out["tracks"] else ")")]
    if live:
        lines.append("warning: OBS is also streaming: what it streams leaves this machine")
    return report, lines, 0


def pause_or_resume(obs, args):
    pause = args.command == "pause"
    try:
        obs.call("PauseRecord" if pause else "ResumeRecord")
    except Refused as e:
        raise NotDone(str(e).split(": ", 1)[1])
    rec = obs.call("GetRecordStatus")
    path = session_file(args.state, obs.wire.where)
    state = load(path)
    if state is not None:
        state["pauses"].append({"what": args.command, "at_ms": rec.get("outputDuration"), "timecode": clock(rec.get("outputDuration"))})
        save(path, state)
    return ({"paused": pause, "at": clock(rec.get("outputDuration"))},
            [f"{'Paused' if pause else 'Resumed'} at {clock(rec.get('outputDuration'))}"], 0)


def mark(obs, args):
    name = " ".join(args.name).strip()
    if not name:
        raise Failure("give the mark a name, such as: mark \"Budget\"")
    rec = obs.call("GetRecordStatus")
    if not rec.get("outputActive"):
        raise NotDone("OBS is not recording")
    path = session_file(args.state, obs.wire.where)
    state = load(path) or {"schema": 1, "started_at": None, "directory": None, "format": None, "tracks": [], "marks": [], "pauses": []}
    fmt = state.get("format") or obs.output()["format"]
    in_file = False
    if fmt in CHAPTERS:
        try:
            obs.call("CreateRecordChapter", chapterName=name)
            in_file = True
        except Refused:
            pass
    at = rec.get("outputDuration")
    state["marks"].append({"name": name, "at_ms": at, "timecode": clock(at)})
    save(path, state)
    return {"name": name, "at": clock(at), "in_file": in_file}, [f"Mark \"{name}\" at {clock(at)}" + (", also in the file" if in_file else "")], 0


def stop(obs, args):
    try:
        done = obs.call("StopRecord")
    except Refused as e:
        raise NotDone(str(e).split(": ", 1)[1])
    recording = done.get("outputPath") or ""
    path = session_file(args.state, obs.wire.where)
    state = load(path)
    report, lines = {"file": recording, "marks_file": None}, [f"Stopped: {recording or 'OBS did not say where it saved the file'}"]
    if state is not None:
        target = Path(recording)
        if recording and target.is_absolute() and target.parent.is_dir():
            sidecar = target.with_name(target.name + ".marks.json")
            save(sidecar, {**state, "recording": target.name, "stopped_at": now()})
            report["marks_file"] = str(sidecar)
            lines.append(f"{len(state['marks'])} marks and {len(state['pauses'])} pauses in {sidecar.name}")
            path.unlink()
        else:
            lines.append(f"the marks stay in {path}: the recording is not in a folder of this machine")
    return report, lines, 0


def screenshot(obs, args):
    target = Path(args.file).expanduser()
    target = target if target.is_absolute() else Path.cwd() / target
    fmt = {".png": "png", ".jpg": "jpg", ".jpeg": "jpg"}.get(target.suffix.lower())
    if not fmt:
        raise Failure(f"{target.name}: name a .png or .jpg file")
    if not target.parent.is_dir():
        raise Failure(f"{target.parent} does not exist")
    source = args.source or program_scene(obs)
    obs.call("SaveSourceScreenshot", sourceName=source, imageFormat=fmt, imageFilePath=str(target))
    return {"file": str(target), "source": source}, [f"Saved what OBS records from \"{source}\" to {target}"], 0


COMMANDS = {"check": check, "status": status, "start": start, "pause": pause_or_resume, "resume": pause_or_resume,
            "mark": mark, "stop": stop, "screenshot": screenshot}


def state_folder():
    base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_STATE_HOME")
    base = Path(base) if base else Path.home() / ("AppData/Local" if os.name == "nt" else ".local/state")
    return base / "occ-obs"


def password(args):
    if args.password_file:
        try:
            text = Path(args.password_file).expanduser().read_text("utf-8")
        except OSError as e:
            raise Failure(f"{args.password_file}: {e.strerror}")
        return text[:-2] if text.endswith("\r\n") else text[:-1] if text.endswith("\n") else text
    return os.environ.get("OBS_WEBSOCKET_PASSWORD")


def main(argv=None):
    p = argparse.ArgumentParser(prog="obs.py", description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    p.add_argument("--url", default="ws://127.0.0.1:4455", help="obs-websocket on this machine (default ws://127.0.0.1:4455)")
    p.add_argument("--password-file", help="file with the password of obs-websocket; else OBS_WEBSOCKET_PASSWORD")
    p.add_argument("--state", default=None, help="folder for the marks of the recording in progress")
    p.add_argument("--timeout", type=float, default=10, help="seconds to wait for OBS (default 10)")
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    p.add_argument("--replay", help="play a session written down instead of connecting (for tests and examples)")
    sub = p.add_subparsers(dest="command", required=True, metavar="COMMAND")
    for name in ("check", "status", "start", "pause", "resume", "stop"):
        sub.add_parser(name)
    sub.add_parser("mark").add_argument("name", nargs="+")
    shot = sub.add_parser("screenshot")
    shot.add_argument("file")
    shot.add_argument("--source", help="scene or source to capture (default: the scene OBS records)")
    args = p.parse_args(argv)
    args.state = Path(args.state).expanduser() if args.state else state_folder()
    try:
        wire = Replay(args.replay) if args.replay else Wire(args.url, args.timeout)
        try:
            obs = OBS(wire, password(args))
        except Failure:
            wire.close()
            raise
        try:
            report, lines, code = COMMANDS[args.command](obs, args)
        except Refused as e:
            raise Failure(str(e))
        finally:
            obs.close()
    except Failure as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False) if args.json else f"{'not done' if e.code == 1 else 'error'}: {e}",
              file=sys.stdout if args.json else sys.stderr)
        return e.code
    print(json.dumps(report, ensure_ascii=False, indent=1) if args.json else "\n".join(lines))
    return code


if __name__ == "__main__":
    sys.exit(main())
