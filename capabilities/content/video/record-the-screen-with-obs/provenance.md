# Provenance: Record the screen and the sound with OBS Studio

The text and the script are new. The sources contribute facts and criterion; their wording has not been copied.

| Source | What it contributes | Licence |
|---|---|---|
| The person who asked for it, 2 January 2027 | The assistant records screen and sound with OBS Studio; the decision to record is the operator's, and so is what the recording is used for; transcription of audio and frames with local models, nothing leaving the machine | Own |
| [obs-websocket 5 protocol](https://github.com/obsproject/obs-websocket/blob/920bef75e5f280ab8072e1b410ab75e7f4fd743d/docs/generated/protocol.md), read on 2 January 2027 | Connection steps, authentication, opcodes, close and status codes, the requests and events of the record output, chapters only in hybrid MP4 | GPL-2.0 |
| [obs-websocket `src/utils/Crypto.cpp`](https://github.com/obsproject/obs-websocket/blob/920bef75e5f280ab8072e1b410ab75e7f4fd743d/src/utils/Crypto.cpp) and its README | How the server checks the authentication string; built into OBS since 28.0.0 | GPL-2.0 |
| [OBS Studio `frontend/`](https://github.com/obsproject/obs-studio/tree/22f30b5728735abe5180073301ebf932d4cd0e46/frontend), commit of 31 December 2026 | Profile keys of the record output, the list of formats, the warning that MP4 and MOV cannot be recovered if not finalised, chapter markers in hybrid MP4 and MOV, recording to a URL | GPL-2.0 |
| [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455) | WebSocket handshake, framing and masking | IETF Trust |
| [obs-websocket `src/websocketserver/WebSocketServer.cpp`](https://github.com/obsproject/obs-websocket/blob/920bef75e5f280ab8072e1b410ab75e7f4fd743d/src/websocketserver/WebSocketServer.cpp) | The server listens on every interface, IPv4 or both families | GPL-2.0 |
| A research note prepared for this work, 2 January 2027 | A track for each voice; the password kept in OBS's settings in plain text; the screenshot request that returns the image | Own |
| `drive-desktop-programs`, this catalogue | Recording screen and microphone needs express permission at that moment; OBS through its WebSocket before the screen | MIT |
| A legal note prepared for this work from the GDPR and the Spanish LOPDGDD, 2 January 2027 | A recording of other people's voices or images is their personal data; basis, notice and retention depend on where and why | Own |
