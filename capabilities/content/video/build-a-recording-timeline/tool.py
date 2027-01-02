#!/usr/bin/env python3
"""Lay out what was said and what the screen showed in a recording, minute by minute, from what local engines wrote.

It reads a folder: transcripts per audio track (SRT, WebVTT or JSON lines), the silence ffmpeg found in each track,
the frames taken and the text an OCR read in each, descriptions a local vision model gave, and the marks of the
recording. It prints one timeline with the time of each line and where it came from, shows only the text that is new
on the screen, and points at the speech that may be invented: over silence, or repeated line after line.

  FOLDER/manifest.json          optional: recording, sha256, duration, names of the tracks, engines
  FOLDER/speech-N.srt|vtt|jsonl what track N said; JSON lines carry start, end and text in seconds
  FOLDER/silence-N.txt          ffmpeg's silencedetect output for track N
  FOLDER/frames.tsv             frame file, seconds; or frames.log, ffmpeg's showinfo output
  FOLDER/screen/FRAME.tsv|txt   what an OCR read in a frame: Tesseract TSV, or plain text
  FOLDER/describe/FRAME.txt     what a local vision model said a frame shows
  FOLDER/*marks.json            marks and pauses of the recording

With --notes FILE it checks notes written from the recording instead: every [HH:MM:SS] has to fall inside it,
near something said, shown or marked, and every quotation has to be in a transcript or on the screen.

Exit status: 0 with a timeline or notes that hold, 1 when the folder holds nothing or a note does not hold, 2 on an error.
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

TIME = r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})"
CUE = re.compile(TIME + r"\s*-->\s*" + TIME)
TAG = re.compile(r"<[^>]*>|\{\\[^}]*\}")
OVER = 0.8  # share of a segment inside silence from which it is pointed at


def seconds(h, m, s, ms):
    return int(h or 0) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def clock(t):
    t = int(t + 1e-6)
    return f"{t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}"


def moment(text):
    parts = text.split(":")
    if not 1 <= len(parts) <= 3 or not all(p.replace(".", "", 1).isdigit() for p in parts):
        raise argparse.ArgumentTypeError(f"{text}: give a time as HH:MM:SS, MM:SS or seconds")
    t = 0.0
    for p in parts:
        t = t * 60 + float(p)
    return t


def plain(text):
    text = unicodedata.normalize("NFC", text).casefold()
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def read(path):
    try:
        return path.read_text("utf-8-sig")
    except UnicodeDecodeError:
        return path.read_text("latin-1")


def cues(path):
    """Segments (start, end, text) of an SRT, WebVTT or JSON lines file."""
    if path.suffix == ".jsonl":
        out = []
        for n, line in enumerate(read(path).splitlines(), 1):
            if line.strip():
                try:
                    c = json.loads(line)
                    out.append((float(c["start"]), float(c["end"]), " ".join(str(c["text"]).split())))
                except (ValueError, KeyError, TypeError):
                    raise ValueError(f"{path.name}:{n}: a line needs start, end and text")
        return out
    out = []
    for block in re.split(r"\n\s*\n", read(path).replace("\r\n", "\n")):
        lines = block.strip().split("\n")
        for i, line in enumerate(lines):
            m = CUE.search(line)
            if m:
                text = " ".join(TAG.sub("", l).strip() for l in lines[i + 1:])
                if text.strip():
                    out.append((seconds(*m.groups()[:4]), seconds(*m.groups()[4:]), " ".join(text.split())))
                break
    return out


def silences(path, end):
    starts, spans = [], []
    for line in read(path).splitlines():
        m = re.search(r"silence_start:\s*(-?[\d.]+)", line)
        if m:
            starts.append(max(0.0, float(m.group(1))))
        m = re.search(r"silence_end:\s*([\d.]+)", line)
        if m and starts:
            spans.append((starts.pop(), float(m.group(1))))
    return spans + [(s, end) for s in starts]


def inside(a, b, spans):
    return sum(max(0.0, min(b, e) - max(a, s)) for s, e in spans)


def frames(folder):
    """(seconds, stem) of each frame, from frames.tsv or from ffmpeg's showinfo log."""
    tsv, log = folder / "frames.tsv", folder / "frames.log"
    if tsv.is_file():
        out = []
        for line in read(tsv).splitlines():
            cells = line.split("\t")
            if len(cells) >= 2 and re.fullmatch(r"[\d.]+", cells[1].strip()):
                out.append((float(cells[1]), Path(cells[0].strip()).stem))
        return out
    if log.is_file():
        found = re.findall(r"\bn:\s*(\d+)\s+pts:\s*\S+\s+pts_time:\s*([\d.]+)", read(log))
        return [(float(t), f"{int(n) + 1:06d}") for n, t in found]
    return []


def screen_text(folder, stem, confidence):
    tsv, txt = folder / "screen" / f"{stem}.tsv", folder / "screen" / f"{stem}.txt"
    if tsv.is_file():
        lines, order = {}, []
        for row in read(tsv).splitlines()[1:]:
            c = row.split("\t")
            if len(c) < 12 or c[0] != "5":
                continue
            try:
                conf = float(c[10])
            except ValueError:
                continue
            if conf >= confidence and c[11].strip():
                key = (c[1], c[2], c[3], c[4])
                if key not in lines:
                    lines[key] = []
                    order.append(key)
                lines[key].append(c[11].strip())
        text = [" ".join(lines[k]) for k in order]
    elif txt.is_file():
        text = [" ".join(l.split()) for l in read(txt).splitlines()]
    else:
        return None
    return [l for l in text if sum(ch.isalnum() for ch in l) >= 2]


def timeline(folder, names, confidence, most):
    manifest = json.loads(read(folder / "manifest.json")) if (folder / "manifest.json").is_file() else {}
    tracks = {str(k): v for k, v in (manifest.get("tracks") or {}).items()}
    tracks.update(names)
    entries, checks, counts = [], [], {}
    said = sorted(folder.glob("speech-*.*"), key=lambda p: p.name)
    end = float(manifest.get("duration") or 0)
    parsed = {}
    for path in said:
        m = re.fullmatch(r"speech-(\w+)\.(srt|vtt|jsonl)", path.name)
        if m:
            parsed[m.group(1)] = cues(path)
            end = max([end] + [b for _, b, _ in parsed[m.group(1)]])
    for track, segments in parsed.items():
        who = tracks.get(track, f"track {track}")
        quiet = silences(folder / f"silence-{track}.txt", end) if (folder / f"silence-{track}.txt").is_file() else []
        counts[who] = len(segments)
        run = []
        for i, (a, b, text) in enumerate(segments):
            flags = []
            if b > a and inside(a, b, quiet) >= OVER * (b - a):
                flags.append("over silence")
                checks.append((a, f"[{clock(a)}] {who}, over silence, maybe invented: \"{text[:80]}\""))
            entries.append({"t": a, "end": b, "kind": "speech", "source": who, "text": text, "flags": flags})
            run = run + [i] if run and plain(segments[run[-1]][2]) == plain(text) else [i]
            if len(run) == 3:
                checks.append((segments[run[0]][0], f"[{clock(segments[run[0]][0])}] {who}, the same line three times or more, maybe a loop: \"{text[:60]}\""))
    seen, shown, read_frames = set(), 0, 0
    for t, stem in frames(folder):
        lines = screen_text(folder, stem, confidence)
        described = folder / "describe" / f"{stem}.txt"
        if lines is not None:
            read_frames += 1
            new = [l for l in lines if plain(l) not in seen]
            seen = {plain(l) for l in lines}
            if new:
                shown += 1
                more = f" (+{len(new) - most} lines)" if len(new) > most else ""
                entries.append({"t": t, "kind": "screen", "source": f"frame {stem}", "text": " | ".join(new[:most]) + more, "flags": []})
        if described.is_file():
            entries.append({"t": t, "kind": "described", "source": f"frame {stem}", "text": " ".join(read(described).split()), "flags": []})
    end = max([end] + [t for t, _ in frames(folder)])
    marks = sorted(folder.glob("*marks.json"))
    if marks:
        m = json.loads(read(marks[0]))
        for k in m.get("marks", []):
            entries.append({"t": (k.get("at_ms") or 0) / 1000, "kind": "mark", "source": "mark", "text": k.get("name", ""), "flags": []})
        for k in m.get("pauses", []):
            entries.append({"t": (k.get("at_ms") or 0) / 1000, "kind": "mark", "source": k.get("what", "pause"), "text": "", "flags": []})
    end = max([end] + [e["t"] for e in entries])
    rank = {"mark": 0, "speech": 1, "screen": 2, "described": 3}
    entries.sort(key=lambda e: (e["t"], rank[e["kind"]]))
    return manifest, end, entries, checks, counts, (read_frames, shown)


NEAR = 30  # seconds around a time in the notes where something has to happen
STAMP = re.compile(r"\[(\d{1,2}(?::\d{2}){1,2})\]")
QUOTE = re.compile(r"[«“\"]([^«»“”\"\n]{8,400})[»”\"]")


def check_notes(path, entries, end):
    text = read(path)
    times = [moment(m) for m in STAMP.findall(text)]
    quotes = QUOTE.findall(text)
    spoken = {}
    for e in entries:
        if e["kind"] == "speech":
            spoken[e["source"]] = spoken.get(e["source"], "") + " " + plain(e["text"])
    shown = [plain(e["text"]) for e in entries if e["kind"] in ("screen", "described")]
    problems = []
    for t in times:
        if t > end + 5:
            problems.append(f"[{clock(t)}] is after the end of the recording ({clock(end)})")
        elif not any(abs(e["t"] - t) <= NEAR or e["t"] <= t <= e.get("end", e["t"]) for e in entries):
            problems.append(f"[{clock(t)}] nothing is said, shown or marked within {NEAR} s")
    for q in quotes:
        words = plain(q)
        if words and not any(words in said for said in spoken.values()) and not any(words in s for s in shown):
            problems.append(f"quotation not in a transcript nor on the screen: \"{q[:80]}\"")
    return len(times), len(quotes), problems


def line(e):
    if e["kind"] == "mark":
        return f"[{clock(e['t'])}] {'mark: ' + e['text'] if e['source'] == 'mark' else e['source'] + 'd here'}"
    if e["kind"] == "speech":
        return f"[{clock(e['t'])}] {e['source']}: {e['text']}" + ("  [over silence]" if e["flags"] else "")
    label = "screen" if e["kind"] == "screen" else "a local model describes"
    return f"[{clock(e['t'])}] {label} ({e['source']}): {e['text']}"


def main(argv=None):
    p = argparse.ArgumentParser(prog="build-a-recording-timeline", description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    p.add_argument("folder", help="folder with what the engines wrote")
    p.add_argument("--from", dest="start", type=moment, default=0.0, help="start at this time (HH:MM:SS)")
    p.add_argument("--to", dest="stop", type=moment, default=None, help="end at this time (HH:MM:SS)")
    p.add_argument("--names", default="", help="names for the tracks, as 2=me,3=others")
    p.add_argument("--confidence", type=float, default=60, help="least OCR confidence of a word, 0 to 100 (default 60)")
    p.add_argument("--lines", type=int, default=6, help="most new lines of screen text per frame (default 6)")
    p.add_argument("--notes", help="check these notes against the recording instead of printing the timeline")
    p.add_argument("--json", action="store_true", help="print the timeline as JSON")
    a = p.parse_args(argv)
    folder = Path(a.folder)
    if not folder.is_dir():
        print(f"error: {folder} is not a folder", file=sys.stderr)
        return 2
    try:
        names = dict(pair.split("=", 1) for pair in a.names.split(",") if pair.strip())
    except ValueError:
        print("error: --names takes pairs as 2=me,3=others", file=sys.stderr)
        return 2
    try:
        manifest, end, entries, checks, counts, (read_frames, shown) = timeline(folder, names, a.confidence, max(1, a.lines))
    except (ValueError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    within = lambda t: t >= a.start and (a.stop is None or t <= a.stop)
    window = [e for e in entries if within(e["t"])]
    checks = [c for at, c in sorted(checks) if within(at)]
    if not entries:
        print(f"{folder}: no transcripts, frames or marks to lay out", file=sys.stderr)
        return 1
    if a.notes:
        try:
            times, quotes, problems = check_notes(Path(a.notes), entries, end)
        except (OSError, argparse.ArgumentTypeError) as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        if a.json:
            print(json.dumps({"notes": a.notes, "times": times, "quotations": quotes, "problems": problems}, ensure_ascii=False, indent=1))
        else:
            print(f"{Path(a.notes).name}: {times} times and {quotes} quotations checked against {folder.name}; "
                  + (f"{len(problems)} do not hold" if problems else "they hold"))
            for x in problems:
                print(f"does not hold: {x}")
        return 1 if problems else 0
    if a.json:
        print(json.dumps({"recording": manifest.get("recording"), "sha256": manifest.get("sha256"), "duration": end,
                          "entries": window, "checks": checks}, ensure_ascii=False, indent=1))
        return 0
    head = f"Recording {manifest.get('recording') or folder.name}, {clock(end)}" + (f", sha256 {manifest['sha256'][:12]}" if manifest.get("sha256") else "")
    speech = ", ".join(f"{who} {n} segments" for who, n in counts.items()) or "no speech"
    engines = "; ".join(f"{manifest[k]} ({k})" for k in ("speech", "screen") if manifest.get(k))
    print(head)
    print(f"Speech: {speech}. Screen: {read_frames} frames read, {shown} with new text" + (f". Read by {engines}" if engines else ""))
    for e in window:
        print(line(e))
    for c in checks:
        print(f"check: {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
