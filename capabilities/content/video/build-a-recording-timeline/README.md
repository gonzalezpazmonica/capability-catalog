# Build a recording timeline

Lays out what was said and what the screen showed in a recording, in one timeline with the time and the source of each line, from what local engines wrote: transcripts per audio track, the silence in each track, the text read in each frame, descriptions of frames and the marks of the recording. It shows only the text that is new on the screen and points at speech that may be invented, over silence or repeated line after line. Use it to turn a screen recording into something to read, quote and take notes from, without a model (video notes, transcript, OCR, screen recording).

```bash
python3 tool.py FOLDER [--from HH:MM:SS] [--to HH:MM:SS] [--names 2=me,3=others] [--confidence 60] [--lines 6] [--json]
python3 tool.py FOLDER --notes NOTES.md
```

For the [sample](sample/), four minutes of a budget review with the microphone on track 2 and the desktop audio on track 3, `python3 ../tool.py demo` prints:

```text
Recording 2027-01-04 10-00-00.mkv, 00:04:12, sha256 3f2a9c1e5b7d
Speech: microphone 3 segments, desktop audio 5 segments. Screen: 4 frames read, 3 with new text. Read by whisper.cpp with ggml-large-v3-turbo-q5_0.bin (speech); tesseract, spa+eng (screen)
[00:00:00] screen (frame 000001): Presupuesto Q1 2027 | Partida Importe
[00:00:01] mark: Presupuesto
[00:00:02] microphone: Vale, empezamos con el presupuesto del primer trimestre.
[00:00:08] desktop audio: ¿Y la de viajes se mantiene?
[00:00:14] screen (frame 000002): Formación 15.000 € | Viajes 8.000 €
[00:00:21] microphone: La partida de formación baja a doce mil euros.
[00:00:30] desktop audio: Sí, se mantiene.
[00:00:34] desktop audio: Sí, se mantiene.
[00:00:36] desktop audio: Sí, se mantiene.
[00:01:01] screen (frame 000003): Formación 12.000 €
[00:01:10] microphone: Lo reviso con Finanzas el jueves.
[00:01:15] a local model describes (frame 000004): A spreadsheet with a bar chart of two budget lines.
[00:02:00] paused here
[00:02:00] resumed here
[00:03:40] desktop audio: Subtítulos realizados por la comunidad de Amara.org  [over silence]
check: [00:00:30] desktop audio, the same line three times or more, maybe a loop: "Sí, se mantiene."
check: [00:03:40] desktop audio, over silence, maybe invented: "Subtítulos realizados por la comunidad de Amara.org"
```

- **Gives:** the timeline, in the window of `--from` and `--to`, with a line per segment of speech, per frame whose text changed, per description and per mark or pause; then the checks. `--json` gives the same entries with their start, end, source and flags. Exit 1 when the folder holds nothing to lay out.
- **Not for:** transcribing or reading frames, which local engines do (`make-notes-from-a-recording` runs them); nor for saying who a voice belongs to: a track has the name the person gives it.

## Checking notes against the recording

With `--notes NOTES.md` it prints no timeline: it checks notes written from the recording, by a person or a model. Every time written as `[HH:MM:SS]` has to fall inside the recording and within 30 seconds of something said, shown or marked; every quotation between «», “” or "" of eight characters or more has to appear, in lower case and without punctuation, in one track's transcript or in the text of the screen. Exit 1 lists what does not hold:

```text
notes.md: 5 times and 3 quotations checked against demo; 3 do not hold
does not hold: [00:02:40] nothing is said, shown or marked within 30 s
does not hold: [00:09:00] is after the end of the recording (00:04:12)
does not hold: quotation not in a transcript nor on the screen: "la de viajes se congela"
```

It catches invented times and quotations, not a wrong summary: a point can cite a real moment and still misread it.

## What it reads

| File | What |
|---|---|
| `manifest.json` | Optional: `recording`, `sha256`, `duration` in seconds, `tracks` (track number to name), `speech` and `screen` (engine and model) |
| `speech-N.srt`, `.vtt` or `.jsonl` | What track N said. JSON lines carry `start`, `end` and `text`, in seconds |
| `silence-N.txt` | What ffmpeg's `silencedetect` printed for track N |
| `frames.tsv` | Frame file and second, one per line; or `frames.log`, what ffmpeg's `showinfo` printed after the frames were selected |
| `screen/FRAME.tsv` or `.txt` | What an OCR read in that frame: Tesseract's TSV, or plain text |
| `describe/FRAME.txt` | What a local vision model said the frame shows |
| `*marks.json` | Marks and pauses, as `record-the-screen-with-obs` writes them |

## How it decides

- **Screen text.** From Tesseract's TSV it keeps the words of at least `--confidence` and puts them in their lines, in the order Tesseract read them; a line needs two letters or digits. A frame shows only the lines that were not in the frame before it, at most `--lines`, so a slide that stays put is not repeated. Text and descriptions are kept apart: one was read, the other is a model's account.
- **Over silence.** A segment at least 80 % inside what `silencedetect` found silent is flagged: speech recognisers, Whisper among them, are known to invent text over silence. A silence that starts and never ends lasts until the end of the recording.
- **Loops.** The same line, compared in lower case and without punctuation, three times in a row on a track is flagged once.
- **Times.** They are those of the recording file. The marks file says where the person paused: after a pause the file and the clock no longer agree.

## Keep in mind

- A flag is a place to listen, not proof; a line without a flag is not proof it was said. Quote from the recording, not from the timeline alone, when it matters.
- `--names` and the manifest name tracks, not people: track 2 is "the microphone", and whoever spoke into it is for the person to say.
- It reads only the folder and prints; it writes nothing and uses no network. `python3 tool.py --help` lists its options. It needs `python3` 3.9 or later.
