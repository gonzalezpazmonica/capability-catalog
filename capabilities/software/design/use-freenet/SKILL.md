---
name: use-freenet
description: "Decides whether Freenet, the peer-to-peer network where sites and apps live without servers, fits what the person wants to keep online, and then runs it: a node of their own with its limits, a website published with its key kept safe, or an app of contracts, delegates and a web interface designed so that its state merges and survives the next build. It says plainly what it does not give: anonymity, the removal of what was published, a phone app. Use it for content or communities that should outlast a provider or a takedown, or to build an app nobody can switch off (Freenet, fdev, River, decentralised web, censorship resistance, peer to peer)."
---

# Use Freenet, the network without servers

Freenet turns its users' computers into one shared platform: a site or an app lives in the network, not on a server someone pays for and someone else can switch off. That makes it resilient and sovereign, and it changes three things people take for granted: whoever opens it needs a node, what is published cannot be taken back with certainty, and nothing in it hides who you are.

## 0. Is it the right place?

**It fits:**

- Content that should outlast a provider, a takedown or a blocked domain: the documentation of a project, the archive of a community, a personal blog.
- A group that wants to talk with no company in the middle. River, its group chat, runs as a contract in the network.
- An app whose shared state can be merged from anywhere and in any order: a forum, a wiki, a list of signed posts, a shared register.
- People willing to run a node on a desktop computer, or an organisation that runs one for its site on a server, a NAS or a Raspberry Pi.

**It does not fit:**

- **Anonymity.** Its FAQ says it is not an anonymity system and should not be relied on as one. For that, a network made for it: Tor's onion services, or Hyphanet, the Java network that carried the Freenet name until March 2023 and keeps its focus on anonymity.
- **Other people's personal data, health, money or anything regulated.** A contract's state is public and copied to peers the publisher does not know, and nothing in the documentation erases it everywhere, so the right to erasure of the GDPR (art. 17) cannot be honoured. Encrypt it before it leaves, or keep it out.
- **The only channel of a service that matters.** The network is young and changes: the node updates itself, older versions stop working, and its own FAQ says it has bugs. Beside a conventional channel, not instead of one.
- **Phones**, since there is no mobile app yet, and **strict corporate firewalls**, which may block the UDP it uses.
- **An archive that keeps itself.** A peer holds the contracts it hosts in a cache of limited size that drops the least used; what nobody reads or follows may fade. Keep the original, and a node that hosts it.

## 1. Run a node

- **Install it from its makers.** Windows: the installer in the GitHub releases. macOS: `Freenet.dmg`. Linux: the script at `https://freenet.org/install.sh`, which puts `freenet` and `fdev` in `~/.local/bin` and starts a systemd service; `FREENET_NO_SERVICE=1` skips the service. There is an official Docker image for servers, NAS and Raspberry Pi. Read the script before piping it to `sh`, or take a release or the image.
- **The keys are the person's only with a node of their own.** The browser version at freenet.org/try runs on a peer of the project, which keeps their keys until they install.
- **Telemetry is off by default.** Turned on, it sends the node's public address and port, its public key, its connections, the contract keys it handles, its system and its timings to a public dashboard, never the content of contracts. Even off, the node fetches a list of gateways when it starts and asks GitHub for updates.
- **Limits:** disk, memory and connections in `config.toml`, and upload speed in the peer's dashboard. An unlimited node on a metered connection costs money.
- **Updates:** the peer updates itself and older versions stop working; after `freenet update`, restart it with `freenet service restart`. To remove it, freenet.org/uninstall.
- **From another machine**, reach the node through an SSH tunnel or Tailscale. Never open its port, 7509, to the internet.

## 2. Publish a website

- `fdev website init NAME` creates an Ed25519 key and prints the site's contract key and address. The contract key is its permanent address; updates do not change it.
- `fdev website publish ./site/ --key NAME` signs the folder, which needs an `index.html` at its root, and publishes it through the local node. `fdev website update ./site/ --key NAME` publishes a new version, and the contract refuses one whose version is not higher. `fdev website list` shows the sites and their keys.
- With a static site generator, set the base URL to `/v1/contract/web/CONTRACT_KEY/` so that links and assets resolve.
- **The key is the site.** It lives in `~/.config/freenet/website-keys/NAME.toml` and is the only thing that can change it. Keep a copy in a password manager or an encrypted drive, never in a public repository. Lost, the site stays as it is for good: there is no recovery.
- **Visitors need a node**; with it the site opens at `http://127.0.0.1:7509/v1/contract/web/CONTRACT_KEY/`. Share links (freenet.org/open) and a domain of one's own make that easier.
- An update replaces the current version. Nothing documented promises that older copies vanish from the peers that held them: publish as if every version were kept.

## 3. Build an app

An app has three parts. A **contract**, WebAssembly that holds the shared state in the network and decides which updates are valid. A **delegate**, WebAssembly that runs in the person's own node, keeps their secrets and uses them for the app without handing them over. A **web interface**, which talks to the node through a WebSocket.

- **Design the state so that it merges.** Updates come from many peers, in any order and more than once, and the result has to be the same whatever the order and however many times each arrives: the network's model is idempotent commutative monoids. A set of signed posts merges; a counter that adds one for every update it receives does not.
- **The contract checks every update** and refuses what breaks its rules: posts only when signed by the owner's key, given to the contract as a parameter, for instance.
- **Secrets go in the delegate, never in the contract**, whose state is public and replicated. A delegate's state is encrypted on the device, there is no sync between devices yet, and a consent prompt left unanswered counts as a no.
- **The key changes with the code.** A contract's key is a hash of its compiled WebAssembly and its parameters, so any change in the binary moves it, even a dependency, a newer compiler or another `wasm-opt`; the state under the old key stays where nobody looks. From the first version:
  - anchor the users' identity on an owner key, never on the contract key;
  - build reproducibly: commit `Cargo.lock`, pin the toolchain and `wasm-opt`, build with `--locked`;
  - keep a register of past code hashes, so that a new client finds the old state, checks it against the new contract and carries it over;
  - give the delegate a way to export its secrets under an authorisation signed by the author; without it, a new delegate cannot reach the old ones. The `freenet-migrate` crate packages these mechanisms, with its delegate transport still a stub.
- **Test away from the live network.** The installed service uses port 7509, which is the live network. A development node goes on another port with its own folders, `freenet local --ws-api-port 7510 --config-dir … --data-dir … --log-dir …`, and `fdev -p 7510 publish …` publishes to it; `-p 7509` publishes for real.
- **Tools:** Rust with the `wasm32-unknown-unknown` target and `cargo-make`; the TypeScript SDK (`@freenetorg/freenet-stdlib`) or Dioxus for the interface. River is the reference app to read.
- **Licence.** The node, freenet-core, is AGPL-3.0. An app built on `freenet-stdlib`, which is LGPL, or one that only talks to a node over HTTP or WebSocket, can carry any licence; a modified node put into production has to publish its changes.

## 4. Hand it over

- Whether it fits and why, what it does not give (anonymity, erasure, a phone app), the node and its limits, where each key is and its copy, and what was published with its contract key.
- In one line and in their language, what to check: that the key of the site has a copy off the machine, and that nothing personal of anyone else went into a contract. Whoever publishes answers for what is published.

## Signs of going wrong

- Promising anonymity, or the removal of something once published.
- Personal or regulated data in a contract's state, in clear.
- A website key with no copy, or in a public repository.
- The node's port open to the internet, or telemetry on without knowing what it sends.
- An installer piped to a shell without reading it.
- A development machine publishing to the live network by mistake.
- An app whose identity rests on the contract key, so that the next build loses its users.
