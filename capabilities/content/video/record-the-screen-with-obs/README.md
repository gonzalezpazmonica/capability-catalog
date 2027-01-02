# Record the screen and the sound with OBS Studio

Records the screen and the sound of this computer with OBS Studio when the person says so: sets OBS up once, checks it, starts, marks, pauses and stops through its local WebSocket, and leaves the file and its marks ready for notes. Nothing it does leaves the machine. Use it when an agent has to record a screen session for the person (screen recording, OBS Studio, obs-websocket, video notes).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** a recording that the person started and stopped, with its marks beside it, and a check of where, how and with which sound OBS records.

**Do not use it for:** streaming; changing scenes or settings of OBS (`obs-streaming-assistant`, `drive-desktop-programs`); reading what was recorded (`make-notes-from-a-recording`).

## The script

```bash
python3 scripts/obs.py [--url ws://127.0.0.1:4455] [--password-file FILE] [--state DIR] [--json] COMMAND
```

| Command | Does |
|---|---|
| `check` | Versions, where files go, their format, the audio tracks, what the scene records, the sound inputs and whether they are muted, free space, and what would stop a recording |
| `status` | Whether it records, for how long, how many bytes and marks |
| `start` | Starts recording, unless OBS already records or would send the recording to an address |
| `pause`, `resume` | Pauses or resumes, and notes when |
| `mark NAME` | Names this moment of the recording |
| `stop` | Stops and prints the file; the marks and pauses go to `FILE.marks.json` beside it |
| `screenshot FILE` | OBS saves what it records now, as `.png` or `.jpg` |

Exit 0 when done; 1 when not done, with the reason (already recording, not recording, OBS set to record to an address, no password given); 2 on an error (nothing answers, a wrong password, an address that is not this machine). `--json` prints the report as JSON. `examples/session.jsonl` is a session written by hand from the protocol: `python3 scripts/obs.py --replay examples/session.jsonl --password-file examples/obs-password.txt check` shows the report without OBS.

## How it works

- **Only this machine.** The address is resolved before connecting, and every address it resolves to has to be a loopback one (127.0.0.0/8, `::1`); it connects to one of the addresses it checked, not to the name again. It has no command that streams. OBS set to record to an address (Advanced output, custom FFmpeg output to a URL) is refused by `start`. If OBS is also streaming, `check`, `status` and `start` say so.
- **The protocol.** WebSocket (RFC 6455) with Python's standard library: the handshake and its accept key, masked frames, pings answered, messages up to 16 MiB. It subscribes only to the events of outputs. The password never travels: it sends the SHA-256 answer to the server's challenge, computed as the server's `src/utils/Crypto.cpp` checks it. The example authentication string in the protocol's documentation does not come from its example challenge; the example session uses the one the server computes.
- **Settings it reads.** The output mode, the format (`RecFormat2`), the tracks (`RecTracks`, a mask of tracks 1 to 6) and the recording type, with the profile keys OBS uses in `frontend/utility/SimpleOutput.cpp`, `AdvancedOutput.cpp` and `OBSBasic_OutputHandler.cpp`.
- **Marks.** Each keeps its name and its time inside the recording, from OBS's own count (`outputDuration`). They wait in the state folder (`~/.local/state/occ-obs`, `%LOCALAPPDATA%\occ-obs` on Windows, or `--state`) and go beside the recording when it stops. OBS also writes them into the file as chapters when it is hybrid MP4 or MOV, the only formats where it can. A session left open by a crash is kept aside, with its start in its name, when the next one starts.
- **Screenshots.** OBS writes the image itself, of the scene it records unless `--source` names another. The image never passes through the script or the agent; `GetSourceScreenshot`, which returns it, is not used.
- **OBS's own server** listens on every network interface (`_server.listen(port)` in obs-websocket's `WebSocketServer.cpp`), so other machines can reach it if the firewall lets them. The script cannot see that through the protocol: the setup in the method closes port 4455 to them.

## Keep in mind

- OBS shows that it records, in its window and its tray icon; the script does not hide it.
- The times of the marks are those of the file: after a pause, file and clock no longer agree. The marks file keeps the pauses and the start.
- It needs `python3` 3.9 or later and OBS Studio 28 or later, which carries obs-websocket; chapters need 30.2 or later. It was checked against the protocol and a test server on a loopback port, not against every version of OBS.
