# Score transcripts

Scores machine transcripts against references written by a person: word and character error rates (WER, CER), the errors that repeat, and runs of added or missing words that may be invented text or skipped speech. Plain text, SRT and WebVTT, one file or folders paired by name. Use it to choose a speech recognition engine on your own recordings or to check a transcript before relying on it (speech-to-text, ASR, subtitles).

```bash
python3 tool.py REFERENCE HYPOTHESIS [--lines] [--strip-accents] [--no-brackets] [--drop WORDS] [--max PERCENT]
```

For the [sample](sample/), three Spanish recordings with a subtitle file among them, `python3 ../tool.py reference hypothesis --no-brackets --drop eh,em --max 25` prints:

```text
3 recordings, 102 reference words: WER 19.6 % (20 errors: 5 substituted, 6 missing, 9 added), CER 18.5 %
compared with: lower case; no punctuation, symbols apart; accents kept; no text in brackets; without eh, em
  recording    words      WER      CER  sub  mis  add
  dictado         38   18.4 %   18.7 %    2    5    0
  nota-de-voz     25   40.0 %   43.8 %    0    1    9
  reunion         39    7.7 %    3.6 %    3    0    0
repeated: está → esta ×2
added runs of 4 words or more, maybe text that was never said:
  nota-de-voz, after "día hasta mañana": "gracias por ver el vídeo y no olvides suscribirte" (9 words)
missing runs of 4 words or more, maybe speech that was skipped:
  dictado, after "a perder agua": "recoger el paquete en correos" (5 words)
within the limit of 25 %
```

- **Gives:** WER and CER in total and per recording, the repeated errors and the runs of added or missing words. Exit 1 if WER is above `--max`, or a reference has no transcript.
- **Not for:** transcribing audio, which it does not do; or judging meaning: another word with the same meaning counts as an error.
- **How it counts:** WER is the least number of substituted, missing and added words over the words of the reference. The total adds up the errors of every recording before dividing, so it is not the mean of their rates. CER counts the characters of the compared text, spaces between words included. Among alignments of the same cost it prefers a substitution, then a missing word. With `--lines`, line N of one is compared with line N of the other; otherwise each file is aligned whole.
- **Compared with:** lower case, punctuation turned into spaces, apostrophes removed, symbols such as % set apart, Unicode in one form. The second line of the output says which options were used. Use the same ones for every engine, and the same as any published figure you compare with.
- **Keep in mind:**
  - Numbers in digits in one text and in words in the other count as errors, as *cinco* and *5* do in the sample. Settle how the reference writes numbers, names and fillers before scoring.
  - An added run is a place to listen, not proof that the engine invented it; a missing run, not proof that it skipped speech.
  - `--strip-accents` also turns ñ into n.
  - Subtitle files lose their numbers, timings, tags and notes; what is left is what was said.
  - It aligns with Myers' bit-parallel algorithm, so an hour of speech, some 9,000 words, takes seconds. Past about two and a half hours aligned at once it gives WER and CER without the breakdown: split the recording.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
