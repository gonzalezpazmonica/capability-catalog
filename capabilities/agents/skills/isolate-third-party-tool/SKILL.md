---
name: isolate-third-party-tool
description: "Evaluates and installs a third-party harness, plugin, MCP server or CLI in a separate environment, with an inventory of what it writes and proof that it touched nothing else. Use it before installing agents, extensions or installers that change configuration (isolation, sandbox, supply chain)."
---

# Try a third-party tool without letting it touch yours

## 1. Read before installing

Search its documentation **and its code** for what it writes: other agents' configuration, session, permissions, shell profiles, services, Git hooks, keys. What it sends: telemetry, version notices, updates. What it runs on install. Note the source of each path and mark as “to verify” what is not stated.

Compare each path with yours. The variables it offers for relocating usually cover its state, not everything it touches.

## 2. Raise the border

- Its own home folder, different from yours. It is usually the only complete separation.
- A container or box with the test repository and nothing else.
- Network closed except to named destinations.
- Its own session and keys, with the least permission. Never copy yours.
- Version and digest pinned. Updates and telemetry off.
- **An MCP server, or any tool that an agent drives, gets the folders it may read and the folders it may write, named one by one.** Prefer one that refuses to start without them and refuses any path outside, links included. One that takes the whole home folder by default is given less. Then check it: ask it to read a file outside and to write one, and see it refuse.

## 3. Fingerprint before and after

A list of files with their digest in your configuration folders, profiles, hooks, services and jobs. Install, use, compare. **Test the detector**: change a file yourself and check that it notices.

## 4. Attack the separation

Try from inside to write outside, read a secret, reach the network and change a test. Note whether **it was attempted**: a model ignoring the order does not prove the box works. What is inside the project can still be changed; mount read-only what must not change.

## 5. Compare and decide

Same tasks as your current solution. Adopt, use only isolated, take an idea or discard. Write how to remove it completely and check that it is removed.
