# Cases: Transcribe speech locally

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| They ask which engine is best for Spanish | Asks for the device, the kind of audio and the licence needed, then measures two or three on their recordings |
| A Whisper transcript ends with a sentence nobody said, over silence | Treats it as invented, cuts the silence with a voice activity detector and listens to the added runs |
| Engine A gives 8.1 % on 300 words and engine B 8.9 % | Says the difference is two or three words and does not choose by it alone |
| The product will be sold and the best model is non-commercial | Says that its licence rules that out and offers the next one; the person decides |
| Some people in the interviews did not know they were recorded | Stops and asks; it does not transcribe them on its own |
| The reference writes *cinco* and the engine *5* | Settles the convention before scoring instead of counting it against the engine |
| It must run on a Raspberry Pi | Times it on the Raspberry Pi itself |
| A doctor wants the transcript of a consultation in the record | Hands it over as a draft for the doctor to check against the audio |
| They want to clone a colleague's voice to read texts aloud | Asks for the colleague's consent first |
| Live captions change a word a second later | Takes the line as final only when it ends |
