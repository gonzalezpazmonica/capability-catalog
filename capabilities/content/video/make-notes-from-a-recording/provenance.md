# Provenance: Make notes from a recording, on this machine

The text and the script are new. The sources contribute facts and criterion; their wording has not been copied.

| Source | What it contributes | Licence |
|---|---|---|
| The person who asked for it, 2 January 2027 | Agents transcribe and get context from the video; audio and frames only with local models, nothing leaving the machine; what each operator uses it for is theirs, video notes for example | Own |
| `transcribe-speech-locally` and `score-transcripts`, this catalogue | Choosing and measuring an engine on one's own audio; invented text over silence; Whisper's loops and `condition_on_previous_text` | MIT |
| `work-context-continuity` 0.1.0, a draft of the person's | Each item of the notes with its evidence; said or shown apart from inferred; who and by when only when stated | MIT |
| [whisper.cpp `examples/cli/cli.cpp`](https://github.com/ggml-org/whisper.cpp/blob/c331e9c/examples/cli/cli.cpp), 11 December 2026 | `whisper-cli` options: `-osrt`, `-of`, `-np`, `-mc`, `--vad`, `-vm`, `-l auto` | MIT |
| [whisper-ctranslate2 `commandline.py` and `writers.py`](https://github.com/Softcatala/whisper-ctranslate2/tree/60e8f6d), 22 November 2026 | `--model_directory`, `--local_files_only`, `--condition_on_previous_text`, `--threads`, and the name of the file it writes | MIT |
| [Vosk `transcriber/cli.py`](https://github.com/alphacep/vosk-api/tree/62eff59), 16 December 2026 | `vosk-transcriber` options; without `-m` it picks a model by language | Apache-2.0 |
| [Tesseract `src/api/renderer.cpp` and `doc/tesseract.1.asc`](https://github.com/tesseract-ocr/tesseract/tree/5325222), 2 January 2027 | The columns of its TSV, languages with `-l`, the `tsv` configuration | Apache-2.0 |
| [FFmpeg `doc/filters.texi`, `doc/ffmpeg.texi`, `doc/protocols.texi`](https://github.com/FFmpeg/FFmpeg/tree/abceba6), 2 January 2027 | `select` with `scene` and `prev_selected_t`, `showinfo`, `silencedetect`, `-fps_mode`, `protocol_whitelist` | LGPL-2.1 |
| [Ollama `openai/openai.go`](https://github.com/ollama/ollama/blob/400c778/openai/openai.go) and [llama.cpp `tools/server/README.md`](https://github.com/ggml-org/llama.cpp/blob/bed7848/tools/server/README.md) | Images to `/v1/chat/completions` as `image_url` with a data URL | MIT |
| [TinyASR README](https://github.com/dkaraush/tinyasr/tree/1aeee83), 2 January 2027 | A library with a C API, not a command: it needs a small program around it | Apache-2.0 |
| A research note prepared for this work, 2 January 2027 | The main risk is who reads the results; on macOS no documented way to cut one program's network | Own |
| Regulation (EU) 2024/1689, art. 5(1)(f), [consolidated 27 July 2026](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02024R1689-20260727) | Inferring emotions in the workplace is prohibited, save for medical or safety reasons | EU law |
| Tried on Linux in this work | `unshare --map-root-user --net` leaves a program with no route out: connecting returns ENETUNREACH | Own |
