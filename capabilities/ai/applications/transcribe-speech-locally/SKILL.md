---
name: transcribe-speech-locally
description: "Chooses, measures and sets up an engine that turns speech into text on the person's own computer or device, so the audio does not leave it: what the job needs, a short list with its licences, a test on their own recordings, settings against invented text, and a check before relying on the transcript. Use it for dictation, interviews, meetings, voice notes, subtitles or voice commands without a cloud service (speech-to-text, offline ASR, Whisper, Vosk)."
---

# Transcribe speech locally

Speech recognised on the person's own machine keeps the recording with them, works without a network and costs nothing per minute. The cost is in choosing: engines differ by language, device and licence, and their published figures come from audio that is not theirs.

## 0. The job, in a few lines

- **Language and voices:** which languages and accents, how many speakers, whether they switch language mid-sentence.
- **When:** files after the fact, or live while someone speaks.
- **Where it runs:** a computer with an NVIDIA GPU, a CPU alone, a phone, a browser, a small board.
- **What the text needs:** punctuation, word timings, who spoke when, subtitles, translation.
- **How it will be judged:** word error rate on recordings like the real ones, and time and memory on the device where it will run.
- **Whose voice it is.** Recording or transcribing other people needs their knowledge and a lawful basis; in the EU a recording of an identifiable voice is usually personal data. The person decides, and a lawyer or the data protection officer should see it where in doubt. Cloning a voice needs the consent of its owner.

## 1. A short list

As published in December 2026. Read the card of the exact model before relying on any of it.

| Engine | Fits | Licence | Watch |
|---|---|---|---|
| Whisper, through whisper.cpp or faster-whisper | Many languages, files, CPU or GPU; whisper.cpp also on phones, in the browser and on a Raspberry Pi | MIT, code and weights | Invents text over silence; tell it the language |
| Parakeet TDT 0.6B v3 | 25 European languages, punctuation and timings, NVIDIA GPU | CC-BY-4.0: credit it | Europe only |
| Moonshine | Live and on small devices, with libraries for Python, JavaScript, Swift, Android and C++ | MIT; some older non-English models are non-commercial | The licence of the exact model |
| Vosk | Small offline models for some twenty languages, on a Raspberry Pi or Android | Apache-2.0; each model has its own, some non-commercial | Small models err more: 16 % against 7.5 % for Spanish on Common Voice, by its own page |
| TinyASR | 75 languages in 39 packs of 30 to 38 MiB, about 120 MiB of memory, live or over a finished file, with punctuation, word timings and its own voice detection | Apache-2.0, models included | New, and a library with a C API, not a command; its own table gives 5.7 % WER for Spanish on FLEURS |

To build Moonshine into a program, `moonshine-voice` is its authors' own guide.

The code, the weights and the data they learned from are three licences. A non-commercial one rules out commercial use; whoever answers for the product decides, with a lawyer where in doubt.

## 2. Measure on their audio, not on a table

- **Twenty to fifty recordings like the real ones:** the same microphone, room, accents, topics and length. The usual benchmarks, FLEURS, Common Voice and Multilingual LibriSpeech, are read speech; conversation, noise and voices over each other come out worse.
- **A person writes the reference by listening,** and decides first how it writes numbers, names and fillers.
- **Run every candidate with the same settings** and score them with `score-transcripts`, with the same options for all: WER and CER, the errors that repeat (names, terms of the trade) and the runs of added or missing words.
- **Read the counts, not only the rates.** On 2,000 words one point is 20 words. Listen to the worst recordings.
- **Time it where it will run:** seconds per minute of audio and memory on that device, not on a better one.

## 3. Set it up

- **Audio:** most of these models take 16 kHz mono; Whisper converts to it by itself. Convert once with `ffmpeg -i in.m4a -ac 1 -ar 16000 out.wav`.
- **Tell it the language** when it is known. Whisper otherwise guesses from the first 30 seconds.
- **Cut the silence first** with a voice activity detector such as Silero VAD; faster-whisper has it built in (`vad_filter=True`). Silence and music are where invented text appears.
- **Long recordings with Whisper:** feeding it the text already written keeps it consistent, but can trap it in a loop that repeats a phrase. Its own documentation says that turning that off (`condition_on_previous_text=False`) makes those loops less likely.
- **Names and terms of the trade:** Whisper takes a short prompt with them (`initial_prompt`), and Moonshine's streaming models a list of key terms. A short list; a long one hurts.
- **Who spoke when** is another model, with its own licence; some need an account to download.
- **Offline for real:** some libraries download the model on first use. Download it once, then check that it runs with the network off.

## 4. Check before relying on it

- **Invented text is real:** on Whisper's service of 2023, about 1 % of transcriptions held phrases nobody said, mostly over silence, and 38 % of those were harmful: violence, false associations, false authority. They were more frequent for speakers with aphasia, whose speech has longer pauses.
- **Listen first where `score-transcripts` finds added runs.** Without a reference, listen where the text goes on past the speech, repeats itself or changes subject.
- **Live text is provisional:** streaming engines revise the words of a line until it ends.
- **A quotation, a clinical note, a legal record or evidence is a draft** until a person has checked it against the audio.

## 5. Hand it over

- The engine, model and version, its licences, the settings and the WER on their recordings with how many words it rests on.
- In one line and in their language, what to check, and who should see it: the clinician for a clinical note, a lawyer for a legal record.

## Signs of going wrong

- Choosing by a leaderboard instead of by their audio.
- Comparing rates computed with different options, or a mean of rates against a total.
- Audio sent to a cloud service when the job said local.
- A non-commercial model inside a product.
- A transcript used as a quotation without anyone listening to the audio.
