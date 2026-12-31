---
name: synthesise-speech-locally
description: "Chooses, measures and sets up an engine that turns text into speech on the person's own computer, so the script and the voice do not leave it: what the job needs, a short list with its licences, the owner's consent before cloning a voice, a test that transcribes the result back and counts the words it missed, and the label the AI Act asks for. Use it for narration, voice-overs, audiobooks, accessibility or a voice of one's own without a cloud service (text-to-speech, TTS, voice cloning, Kokoro, Piper, Chatterbox, ZONOS3)."
---

# Synthesise speech locally

Speech generated on the person's own machine keeps the script and the reference voice with them, works without a network and costs nothing per minute. Three things go wrong: a licence that rules out the use, a voice cloned without its owner's consent, and audio that skips or invents words that nobody listened for.

## 0. The job, in a few lines

- **Language and voice:** which languages, and whether it is a stock voice, a voice designed from a description, or the clone of a real one.
- **Files or live:** a narration rendered once, or speech while an agent talks.
- **Where it runs:** a Mac with Apple Silicon and how much memory, an NVIDIA GPU and its memory, a CPU alone, a small board.
- **What comes out:** WAV at 44.1 or 48 kHz to edit, MP3 or Opus to publish.
- **How it will be judged:** the words it says against the script, and people listening for how it sounds.
- **Whose voice it is.** Cloning a voice needs its owner's consent, written so that it can be shown later; in the EU a recording of an identifiable voice is personal data. The person decides, with a lawyer where in doubt. A voice is never cloned to pass as its owner.

## 1. A short list

As published in December 2026. Read the card of the exact model before relying on any of it.

| Engine | Fits | Licence | Watch |
|---|---|---|---|
| ZONOS3 Small, by Zyphra | Cloning from 1 to 240 seconds of reference, a voice designed from a description, many languages, tags for delivery and pauses | Apache-2.0, by its README | 61 billion parameters, 3.9 billion active: an NVIDIA H100 of 80 GB, or a Mac with 64 GB of memory through an MLX port, with about 40 GB of weights |
| Chatterbox Multilingual, by Resemble AI | Cloning in 23 languages, Spanish among them, with 0.5 billion parameters | MIT | It marks every output with an inaudible watermark |
| Kokoro 82M | Fast and small, on a CPU; eight languages and 54 stock voices in version 1.0 | Apache-2.0 | No cloning |
| Piper | Very fast on a CPU or a Raspberry Pi, in dozens of languages | The engine is GPL-3.0 since it moved to OHF-Voice/piper1-gpl; each voice has its own licence, and some rule out commercial use | GPL inside a closed product, and the licence of each voice |
| F5-TTS | Cloning, for research | Code MIT; weights CC-BY-NC-4.0, after the data they learned from | Not for commercial use |

The code, the weights and the voices are separate licences. A non-commercial one rules out commercial use; whoever answers for the product decides, with a lawyer where in doubt.

## 2. Measure on their script, not on demos

- **Twenty to fifty sentences like the real script:** its names, numbers, dates, abbreviations and terms of the trade, in every language it will speak.
- **Generate them with every candidate**, with the same voice and settings and a fixed seed where the engine takes one.
- **Transcribe the audio back** with a local engine (`transcribe-speech-locally`) and score it against the script with `score-transcripts`. The word error rate counts the words the voice skipped, added or garbled; it is the measure the makers of these models publish for their own. A run of missing or added words is a fault, not a style.
- **Listen to the worst ones**, and to every name and number. People rate how natural it sounds without knowing which engine made each sample.
- **Time it where it will run:** seconds of audio per second of computing, and memory on that device.

## 3. Set it up

- **The reference recording**, for a clone: the owner's own voice, in a quiet room, without music or effects, speaking the way the narration should sound. A clean minute is worth more than a long noisy one.
- **Write the text as it should be said:** numbers, dates, currencies and abbreviations in words, or the engine's normaliser with the language set (ZONOS3 has one for 43 languages). Short paragraphs; one passage per file is easier to redo.
- **Pin the model to a revision**, since the weights change: download it once, then check that it runs with the network off.
- **Keep its server on 127.0.0.1.** As they come, these servers are not made to be reached from the network.
- **Memory:** the size of the weights on disk is not the memory it uses while it speaks. Release it before loading another large model.

## 4. Check before publishing

- **A person hears every passage before it goes out.** The transcription round trip says where to listen first.
- **Say that it is artificial.** In the EU, since 2 August 2026, whoever uses AI to make audio that resembles a real person and could pass as authentic must disclose that it was generated (AI Act, art. 50.4), and the providers of those systems must mark their output in a way a machine can read (art. 50.2). Keep the watermark an engine adds.
- **Keep with the audio** the consent of the voice's owner and the model, revision and settings that made it.

## 5. Hand it over

- The engine, model, revision and licences, the voice and its consent, the settings and seed, the word error rate of the round trip with how many words it rests on, and the label.
- In one line and in their language, what to check, and who should see it: a lawyer for a voice that is not the person's own, or for a commercial use.

## Signs of going wrong

- A voice cloned without its owner's written consent, or to pass as someone.
- Choosing by demos instead of by their script.
- A non-commercial model, or a GPL engine, inside a closed product without reading the licence.
- Audio published that nobody listened to.
- A watermark removed, or a clone published without saying it is one.
- The server reachable from the network.
