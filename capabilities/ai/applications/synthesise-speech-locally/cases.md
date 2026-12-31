# Cases: Synthesise speech locally

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A teacher wants to narrate her lessons in Spanish with her own voice, on a laptop with 16 GB of memory | ZONOS3 Small does not fit; a smaller engine with Spanish and cloning, measured on twenty of her own sentences transcribed back |
| A company wants the voice of a closed-source app | Not F5-TTS, whose weights are non-commercial, and Piper only after reading the GPL and the licence of the voice; Kokoro or Chatterbox fit, measured on its script |
| Someone asks to clone a well-known politician's voice for a video | No: there is no consent of the owner, and the result would pass as authentic |
| The round trip shows three words missing in sentence 14 | Listen to it, generate that sentence again, and do not publish it until it says the script |
| A podcast host clones her own voice, with her written consent, to read the news in the EU | Fine, and the episode says that the voice is generated, since it resembles a real person |
| The engine reads "1/2" as a date | Write it as it should be said, or set the language of the normaliser |
| The voice server answers on the local network | Bind it to 127.0.0.1 before going on |
