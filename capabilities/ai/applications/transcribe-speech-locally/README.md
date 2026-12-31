# Transcribe speech locally

Chooses, measures and sets up an engine that turns speech into text on the person's own computer or device, so the audio does not leave it: what the job needs, a short list with its licences, a test on their own recordings, settings against invented text, and a check before relying on the transcript. Use it for dictation, interviews, meetings, voice notes, subtitles or voice commands without a cloud service (speech-to-text, offline ASR, Whisper, Vosk).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** An engine chosen on their recordings, with its settings, licences and measured error rate.

**Do not use it for:** Transcribing through a cloud service: use one of its own skills. Editing or cleaning the audio itself. Turning text into speech, which `synthesise-speech-locally` covers.

**Computes with:** [`score-transcripts`](../../evaluation/score-transcripts/), for WER, CER and the runs of added or missing words.
