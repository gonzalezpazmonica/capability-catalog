# Provenance: Transcribe speech locally

The text is new. The sources contribute facts and criterion; their wording has not been copied. Figures and licences were read on 30 December 2026.

| Source | What it contributes | Licence |
|---|---|---|
| [openai/whisper](https://github.com/openai/whisper/tree/86098128c0b4f24f0e2aa2994de830614b474227) | Licence of code and weights; audio at 16 kHz; language guessed from the first 30 seconds; what the previous text and the initial prompt do | MIT |
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper/tree/619594221564e7928c830db85773aa407a047dcc) | Silence removed with Silero VAD before transcribing | MIT |
| [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp/tree/c331e9ca30b539cb5104150cabd654b6d6cd011c) | Whisper on phones, in the browser and on a Raspberry Pi | MIT |
| [snakers4/silero-vad](https://github.com/snakers4/silero-vad/tree/446da2ad95fc90d67a3b12e12ea3f5410b9b3ec4) | A voice activity detector | MIT |
| [nvidia/parakeet-tdt-0.6b-v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) | 25 European languages with punctuation and timings | CC-BY-4.0 |
| [moonshine-ai/moonshine](https://github.com/moonshine-ai/moonshine/tree/d8d8fa29d05ca67441a7719e70099f9f48917a93) | Licence of its models, by kind and language; key terms on streaming models; live text that is revised until the line ends | MIT |
| [alphacep/vosk-api](https://github.com/alphacep/vosk-api/tree/62eff59f481bed86f32c16f0b5748902fee6a8f6) and [its models](https://alphacephei.com/vosk/models) | Small offline models, one licence each; the error rates of its Spanish models | Apache-2.0 |
| [TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR) | Language packs of 30 to 38 MiB, live, with punctuation and timings | Apache-2.0 |
| [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr/tree/1aeee83863b9fd795a8b994965d379735dfdab67), read on 2 January 2027 | 75 languages in 39 packs, about 120 MiB of memory, a library with a C API, models under Apache-2.0 trained mostly on YODAS v3 (CC BY 3.0), and its own error rates | Apache-2.0 |
| [Koenecke et al. 2024, Careless Whisper: Speech-to-Text Hallucination Harms](https://arxiv.org/abs/2402.08021) | How often Whisper invented phrases in 2023, where, and how many of them were harmful | Paper, cited |
