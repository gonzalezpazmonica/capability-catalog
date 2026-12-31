# Synthesise speech locally

Chooses, measures and sets up an engine that turns text into speech on the person's own computer, so the script and the voice do not leave it: what the job needs, a short list with its licences, the owner's consent before cloning a voice, a test that transcribes the result back and counts the words it missed, and the label the AI Act asks for. Use it for narration, voice-overs, audiobooks, accessibility or a voice of one's own without a cloud service (text-to-speech, TTS, voice cloning, Kokoro, Piper, Chatterbox, ZONOS3).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** The engine that fits the job and its licences, the word error rate of its speech on their script, the settings to repeat it, and what must go with the audio: the consent of the voice's owner and the label.

**Do not use it for:** a cloud voice service, which `meng-elevenlabs-tts` and `comfy-clone-voice` cover, or turning speech into text, which `transcribe-speech-locally` covers.

Its round trip is scored by `score-transcripts`.
