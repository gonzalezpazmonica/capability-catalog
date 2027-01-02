# Cases: Use Freenet

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A neighbourhood association wants its statutes and minutes to stay online if its hosting closes | A Freenet site beside its usual website, published from a node of its own on a small computer, with the key copied to an encrypted drive |
| A journalist wants to publish without anyone knowing it was her | Not Freenet, which does not hide who publishes: a network made for anonymity, and someone who knows source protection |
| A clinic wants to share patient records between its branches over Freenet | No: health data in a public, replicated state that cannot be erased |
| The key of a site lived only on a laptop that was stolen | The site stays as it is; a new site with a new key, its address given through the old channels, and a copy of the new key off the machine |
| After rebuilding the contract with a newer compiler, the users of an app see their data gone | The key moved with the binary: carry the old state over from the register of past hashes, and build reproducibly from then on |
| A company wants its only customer portal on Freenet | Beside a conventional channel, not instead of it: the network is young and old versions stop working |
| Someone pipes the installer to a shell on a server | Read the script first, or use the release or the Docker image |
| An app counts likes by adding one for each update it receives | Not idempotent: keep the set of signed likes and count it |
| A node appears with its contract keys on a public dashboard | Telemetry was turned on: turn it off in `config.toml` or the dashboard, unless the person chose it |
| A developer tries a new contract on a laptop that also runs the installed service | A development node on port 7510 with its own folders, and `fdev -p 7510`; nothing published on 7509 until it works |
