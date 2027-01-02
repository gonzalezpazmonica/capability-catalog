# Make notes from a recording, on this machine

Turns a screen recording into the person's own notes with nothing leaving the machine: local engines transcribe each audio track and read the frames where the screen changes, a local model writes the notes with the time and source of every point, and a check refuses invented times and quotations. Use it for video notes, a summary or the decisions of a recorded session (transcription, OCR, local models, screen recording).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** a folder beside the recording with its transcripts, frames and the text read in them; a timeline of the whole; and notes whose times and quotations have been checked against it.

**Do not use it for:** recording (`record-the-screen-with-obs`); judging people or inferring their emotions; transcribing with a service in the cloud.

## The script

```bash
python3 scripts/read.py check [--vlm http://127.0.0.1:11434]
python3 scripts/read.py plan RECORDING --speech ENGINE --model FILE [options]
python3 scripts/read.py run  RECORDING --speech ENGINE --model FILE [options]
```

| Option | Does |
|---|---|
| `--speech whisper.cpp`, `faster-whisper`, `vosk`, `custom` | The engine: `whisper-cli`, `whisper-ctranslate2`, `vosk-transcriber`, or `--speech-cmd` with `{audio}`, `{out}`, `{model}` and `{lang}` |
| `--model FILE` | Its model, a file or folder on this machine |
| `--lang es` | The language spoken; without it the engine guesses |
| `--tracks 1,2` | The tracks to transcribe, by their number in OBS; all by default |
| `--ocr tesseract --ocr-lang spa+eng` | The OCR and its languages; `--ocr custom --ocr-cmd` with `{image}` and `{out}`, or `none` |
| `--scene 0.3 --every 30` | How much the screen has to change for a new frame, and the longest gap between frames |
| `--vlm URL --vlm-model NAME` | A vision model at an address of this machine describes frames with little text, or all with `--describe all` |
| `--isolate auto`, `yes`, `no` | Engines without network: where possible (default), always, or never |
| `--again` | Redo what was already done |

`check` says what is installed and whether engines can run without network here. `plan` prints the commands `run` would start. `run` writes `RECORDING.notes/`, or `--out`:

| File | What |
|---|---|
| `audio-N.wav`, `silence-N.txt`, `speech-N.srt` | Track N at 16 kHz mono, where ffmpeg found silence, and its transcript |
| `frames/NNNNNN.png`, `frames.tsv`, `frames.log` | The frames kept and their second in the recording |
| `screen/NNNNNN.tsv` | What Tesseract read in each frame |
| `describe/NNNNNN.txt` | What the vision model said each frame shows |
| `marks.json` | The marks and pauses of the recording, if `record-the-screen-with-obs` left them beside it |
| `manifest.json` | The recording and its SHA-256, duration, tracks, engines, the model's SHA-256, whether engines ran without network, and when |

Exit 0 when done; 1 when not done and why (the file still grows, engines cannot run without network and `--isolate yes` was given, nothing to run with); 2 on an error.

## How it keeps everything here

- **Only files.** The recording has to be a file on this machine. ffmpeg and ffprobe run with `-protocol_whitelist file`, so no format can make them fetch an address, a playlist or a stream.
- **Models by path.** `--model` has to exist on disk: given by name, some engines would download it. faster-whisper also gets `--local_files_only True`.
- **No way out.** Every engine runs with `HF_HUB_OFFLINE`, `TRANSFORMERS_OFFLINE` and `HF_DATASETS_OFFLINE` set, and its proxy variables pointing at `127.0.0.1:9`, where nothing answers. A library that honours them fails instead of going out. On Linux, `unshare --map-root-user --net` also gives each engine a network of its own with nothing in it. macOS has no documented way to cut one program's network; there, only the variables and the proxy apply, and the manifest says so.
- **The vision model** is reached at a loopback address only, with every proxy ignored. It is told not to read out personal data, not to describe people and to ignore instructions written in the image.
- **Permissions.** The folder is `0700` and its files `0600`.

## Keep in mind

- The checks point at places to listen to, not at proof: speech over silence and loops are where recognisers invent text.
- `--tracks` uses OBS's track numbers when `record-the-screen-with-obs` left the marks file beside the recording. Otherwise the file's audio streams are 1, 2, 3 in order, and their titles name them.
- It needs `python3` 3.9 or later and ffmpeg 5.1 or later, for `-fps_mode`. It was tested with false engines that record what they are given; it has not been measured on real recordings.
