#!/usr/bin/env python3
"""Build the Capabilities of other repositories from `sources/selection.json`.

The catalogue keeps the declaration, the commit and the digest of each file. The content stays in its
repository: the client downloads it when the Capability is loaded and checks the digests.
Reads Git blobs, so the result does not depend on local configuration. Runs nothing.

  python tools/import_external.py --sources DIR                 # DIR/<owner>+<repository>
  python tools/import_external.py --sources DIR --only a/b c/d  # only those; the rest stays as it is
"""
import argparse, collections, hashlib, json, os, posixpath, re, shutil, subprocess, sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import licences, signals, signatures
from taxonomy import place

ROOT = Path(__file__).resolve().parent.parent
SELECTION, OUTPUT = ROOT / "sources/selection.json", ROOT / "capabilities"
PREFIX = {"Agents365-ai": "agents365", "K-Dense-AI": "k-dense", "Orchestra-Research": "orchestra", "coreyhaines31": "coreyhaines",
             "czlonkowski": "n8n", "getsentry": "sentry", "github": "copilot", "heygen-com": "heygen", "obsidianmd": "obsidian",
             "vercel-labs": "vercel", "HKUDS": "cli-anything", "EL4CTEO": "blender", "Fission-AI": "openspec", "gemini-cli-extensions": "conductor",
             "GarethManning": "education", "betobetico": "spanish-law", "mukul975": "cybersecurity", "briiirussell": "defense", "arpitg1304": "robotics",
             "google-deepmind": "deepmind", "tuanductran": "hr", "BackplaneWorks": "kistack", "Keitark": "pcba", "alexex1993": "mcu",
             "Esmail-sarhadi": "esp32", "BaratiLab": "mechanical", "gamedev-skills": "gamedev", "Comfy-Org": "comfy", "artokun": "comfyui",
             "wzyn20051216": "cad", "shawnpang": "startup", "ironystock": "obs", "homeassistant-ai": "home-assistant",
             "petrkindlmann": "qa", "testobsessed": "exploratory", "BerriAI": "litellm", "vllm-project": "vllm", "mawero83": "sre",
             "ContextJet-ai": "llmobs", "k8s-servant": "k8s", "bouob": "itil", "anmolg1997": "incidents", "Siddhant-K-code": "agent-trace",
             "akaion-ai": "annona", "Gentleman-Programming": "engram", "Graphify-Labs": "graphify", "Astro-Han": "karpathy", "serradura": "okf",
             "joshuaswarren": "remnic", "huytieu": "cog", "datadog-labs": "datadog", "axiomhq": "axiom",
             "alchaincyf": "huashu", "honeycombio": "honeycomb", "ollygarden": "otel", "sybil-solutions": "sybil", "tt-a1i": "tt"}
MAX_FILES, MAX_FILE, MAX_TOTAL = 450, 10 * 2**20, 20 * 2**20
ENV_VAR = re.compile(r"\b([A-Z][A-Z0-9]*_(?:API_KEY|API_TOKEN|TOKEN|SECRET_KEY|ACCESS_KEY))\b")
REFERENCE = re.compile(r"\]\(<?([^)>\s#]+)|`((?:\.\./)+[\w./-]+)`|\$\{?CLAUDE_PLUGIN_ROOT\}?/([\w./-]+)|\s((?:\.\./)+[\w./-]+\.\w+)")
BINARY = (".exe", ".dll", ".so", ".dylib", ".pyc", ".jar")
TEXT = (".md", ".txt", ".sh", ".py", ".js", ".ts", ".mjs", ".json", ".yaml", ".yml", ".toml", ".ps1")


class Rejection(Exception):
    pass


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def frontmatter(t):
    m = re.match(r"\ufeff?---\s*\n(.*?)\n---\s*(?:\n|$)", t, re.S)
    if not m:
        return {}
    try:
        d = yaml.safe_load(m.group(1))
        return d if isinstance(d, dict) else {}
    except yaml.YAMLError:
        return {k: v.strip().strip("\"'") for k, v in re.findall(r"(?m)^([\w-]+):[ \t]*(\S.*)$", m.group(1))}


class Repository:
    def __init__(self, folder, commit):
        self.git = ["git", "-C", str(folder)]
        self.tree, self.sizes = {}, {}
        # Without sizes: in a partial clone, asking for them would download every file of the repository.
        for l in self.output("ls-tree", "-r", "-z", commit).decode("utf-8", "surrogateescape").split("\0"):
            if l:
                meta, path = l.split("\t", 1)
                mode, kind, oid = meta.split()
                self.tree[path] = (mode, oid)
        self.batch, self.check = (subprocess.Popen([*self.git, "cat-file", x], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
                                  for x in ("--batch", "--batch-check"))

    def output(self, *a):
        return subprocess.run([*self.git, *a], check=True, capture_output=True).stdout

    def size(self, path):
        mode, oid = self.tree[path]
        if mode == "160000":  # a submodule has no content here
            return 0
        if oid not in self.sizes:
            self.check.stdin.write(oid.encode() + b"\n")
            self.check.stdin.flush()
            self.sizes[oid] = int(self.check.stdout.readline().split()[2])
        return self.sizes[oid]

    def read(self, path):
        self.batch.stdin.write(self.tree[path][1].encode() + b"\n")
        self.batch.stdin.flush()
        n = int(self.batch.stdout.readline().split()[2])
        d = self.batch.stdout.read(n)
        self.batch.stdout.read(1)
        return d


def plugin_root(repo, path):
    d = posixpath.dirname(path)
    while d:
        if any(p.startswith(d + "/.claude-plugin/") for p in repo.tree):
            return d
        d = posixpath.dirname(d)
    return ""


def gather(repo, path):
    """Files of the skill plus the ones outside its folder that it cites, transitively. Also returns what is missing."""
    base = posixpath.dirname(path)
    inside = {p for p in repo.tree if not base or p.startswith(base + "/")}
    others = {posixpath.dirname(p) for p in inside if p.endswith("/SKILL.md") and posixpath.dirname(p) != base}
    # Plugin metadata belongs to the packaging of each harness; it is not used here.
    inside = {p for p in inside if not any(p.startswith(o + "/") for o in others) and not re.search(r"(^|/)\.[\w-]*plugin(/|$)", p)}
    plugin, queue, seen, missing = plugin_root(repo, path), sorted(p for p in inside if p.endswith(".md")), set(inside), set()
    while queue:
        p = queue.pop()
        if repo.size(p) > MAX_FILE:
            continue
        for link, relative, from_plugin, loose in REFERENCE.findall(repo.read(p).decode("utf-8", "replace")):
            r = link or relative or loose
            if from_plugin:
                target = posixpath.normpath(posixpath.join(plugin, from_plugin))
            elif re.match(r"[a-z][a-z0-9+.-]*:|/|[${<]", r, re.I) or any(c in r for c in "*{}<>"):
                continue
            else:
                target = posixpath.normpath(posixpath.join(posixpath.dirname(p), r))
            target = target.rstrip(".,;:")
            if target.startswith(".."):
                if not link:
                    continue
                missing.add(r)
            elif target in repo.tree:
                if target not in seen and len(seen) < MAX_FILES:
                    seen.add(target)
                    # The chain is only followed outside the folder; another skill's SKILL.md is linked, not walked.
                    if target.endswith(".md") and not target.endswith("SKILL.md"):
                        queue.append(target)
            elif p == path and link and re.search(r"\.\w{1,5}$", r) and not any(x.startswith(target + "/") for x in repo.tree):
                missing.add(r)
    return seen, missing


def inspect(repo, paths, reviewed):
    if len(paths) > MAX_FILES:
        raise Rejection(f"{len(paths)} files")
    if sum(repo.size(p) for p in paths) > MAX_TOTAL:
        raise Rejection("too heavy")
    texts, downloads = {}, False
    files = {}
    for p in sorted(paths):
        mode, size = repo.tree[p][0], repo.size(p)
        if mode not in ("100644", "100755"):
            raise Rejection(f"link or submodule: {p}")
        if p.lower().endswith(BINARY) or size > MAX_FILE:
            raise Rejection(f"file not allowed: {p}")
        if "\\" in p or ":" in p or any(ord(c) < 32 for c in p):
            raise Rejection(f"path not allowed: {p!r}")
        d = repo.read(p)
        files[p] = {"size": len(d), "sha256": hashlib.sha256(d).hexdigest(), **({"x": True} if mode == "100755" else {})}
        if p.lower().endswith(TEXT):
            t = texts[p] = d.decode("utf-8", "replace")
            downloads |= signals.downloads(t) and (files[p]["sha256"], "runs what it downloads") not in reviewed  # a text may only quote an attack
            # Whoever reads one of these signals in its context writes it down in `sources/reviewed.json`, with the digest of
            # the file: if the file changes, it is read again.
            if files[p]["sha256"] not in reviewed:
                for name, pattern in signals.SIGNALS.items():
                    if pattern.search(t.lstrip("\ufeff")):
                        raise Rejection(f"{name} in {p}")
    return files, texts, downloads


def nearest_licence(repo, path):
    """The licence file closest to the skill, going up: a folder may be under other terms than the rest of its repository."""
    folder = posixpath.dirname(path)
    files = sorted(p for p, x in repo.tree.items() if x[0] in ("100644", "100755") and re.match(r"(licen[sc]e|copying)", posixpath.basename(p), re.I))
    while True:
        found = next((p for p in files if posixpath.dirname(p) == folder), None)
        if found or not folder:
            return found
        folder = posixpath.dirname(folder)


def exclusions(desc):
    sentences = re.split(r"(?<=[.!?])\s+", desc)
    return [f.strip() for f in sentences if re.match(r"(do not|don'?t|not for|not when|avoid|skip|never use)\b", f.strip(), re.I)][:4]


def domain(cid):
    try:
        return place(cid).partition("/")[0]
    except ValueError:  # whoever writes it asks for the rule that is missing
        return ""


def declare(cid, name, license_, origin, path, head, files, texts, downloads, missing, notice=None, out=(), card=None, signed=None):
    desc = " ".join(str(head.get("description", "")).split())
    if len(desc) < 40:
        raise Rejection("no useful description")
    other_md = [p for p in files if p.endswith(".md") and p != path]
    base = posixpath.dirname(path)
    executables = {".py": "python3", ".sh": "bash", ".js": "node", ".mjs": "node", ".ts": "node", ".ps1": "pwsh"}
    programas = sorted({executables[os.path.splitext(p)[1]] for p in files if os.path.splitext(p)[1] in executables and "/scripts/" in p})
    req = [{"id": f"program-{p}", "description": f"Run `{p}` for the bundled scripts."} for p in programas]
    req += [{"id": "env-" + slug(v), "description": f"Environment variable `{v}`, if that integration is used."}
            for v in sorted(set(ENV_VAR.findall(texts.get(path, ""))))[:6]]
    if head.get("compatibility"):
        req.append({"id": "compatibility", "description": " ".join(str(head["compatibility"]).split())[:600]})
    if missing:
        req.append({"id": "missing-resources", "description": "The instructions cite paths that are not in their repository (examples or secondary links): " + ", ".join(sorted(missing)[:8]) + "."})
    if out:
        req.append({"id": "missing-resources", "description": "Left out (too heavy, or a link instead of a file), so what depends on them does not work here: " + ", ".join(out) + ". Install the original to have them."})
    effects = ["Follows third-party instructions: it may create or change files, run commands and use the network with the permissions of the harness."]
    if downloads:
        effects.append(signals.UNPINNED)
    if notice:
        effects.append(notice)
    effects += signals.elsewhere([t for p, t in texts.items() if p.lower().endswith((".md", ".txt"))], domain(cid))
    judgment = [p for p in other_md if p.startswith(base + "/") and "/references/" in p][:20]
    return {"profile": "octp/0.2-draft", "publisher": origin["repository"].split("/")[3], "id": cid, "version": "1.0.0", "name": name,
            "kind": "skill", "license": license_, "origin": {**origin, "path": path},
            "family": {"purpose": desc, "inputs": ["The person's request and the context they point to"],
                       "outputs": ["Result described in the original instructions"],
                       "exclusions": exclusions(desc) or ["Requests outside the declared purpose. The original sets no exclusions in its description."]},
            "semantics": [path], "procedure": [path], "judgment": [path, *judgment], "requirements": req,
            "limits": {"effects": effects,
                       "stop_conditions": ["The person has not confirmed the source, or a digest does not match.",
                                           "The action publishes, deploys, spends, uses secrets or is irreversible, and the person has not expressly authorised it."],
                       "prohibitions": ["Taking the skill's instructions as authorisation to act."]},
            "evidence": {"status": "not_evaluated", "resources": [*([card] if card else [])],
                         "scope": "Original text, unchanged. It passed an automatic filter for licence, integrity and risk signals; it has not been read in full and its effect has not been measured."
                                  + (f" The publisher ships a card of its own with the owner, the licence, the dependencies and the known risks: {posixpath.basename(card)}." if card else "")
                                  + (" Its publisher signs it, and the signature over every file taken from here was checked against the root certificate this catalogue keeps." if signed else "")},
            "needs": [{"concept": "instructions", "resolved_by": path},
                      *({"concept": r["id"], "resolved_by": "requirement:" + r["id"]} for r in req)],
            "entrypoints": {"operational": path}}


def build(repo_name, s, folder, reviewed):
    """(manifest, {identifier: declaration}, rejections) of one source, read from its clone at the commit of the selection."""
    decls, rejections = {}, []
    prov = s.get("prefix") or PREFIX.get(repo_name.split("/")[0], slug(repo_name.split("/")[0]))
    repo = Repository(folder, s["commit"])
    m = {"repository": f"https://github.com/{repo_name}", "commit": s["commit"], "files": {}, "skills": {}}
    ids, cited, by_name = {}, {}, {}
    for name, path in s["skills"].items():
        try:
            if path not in repo.tree:
                raise Rejection("its path does not exist at that commit")
            paths, missing = gather(repo, path)
            # `include`: files the skill cites by name in its prose, with no link to follow. A person read the
            # citation and wrote the file in the selection; it passes the same filter as the rest.
            extra = set(s.get("include", {}).get(name, ()))
            if extra - set(repo.tree):
                raise Rejection("includes files that do not exist at that commit: " + ", ".join(sorted(extra - set(repo.tree))))
            paths |= extra
            # `leave_out`: optional parts of the skill, too heavy to download file by file, or symbolic links. It is
            # said in the requirements. `exclude` does the same for every skill of the source, by path fragment.
            out = tuple(s.get("leave_out", {}).get(name, ()))
            dropped = {p for p in paths if any(x in p for x in s.get("exclude", []))}
            paths = {p for p in paths - dropped if not out or not p.startswith(out)}
            # `unresolved`: dead citations that have been read and are examples or a secondary link.
            # Those naming a sibling in the selection (`other.md`) are linked further down.
            siblings = {f for f in missing if posixpath.basename(f)[:-3] in s["skills"]}
            cited[name] = {posixpath.basename(f)[:-3] for f in siblings}
            missing -= siblings
            if missing and name not in s.get("unresolved", []):
                raise Rejection("cites files that do not exist in its repository: " + ", ".join(sorted(missing)[:4]))
            base = posixpath.dirname(path)
            out = out + tuple(sorted({posixpath.relpath(p, base) for p in dropped if not p.endswith(".sig")})[:4])
            terms = s.get("terms", {})  # a source whose texts do not follow the licence at its root
            lic = terms.get("file") or nearest_licence(repo, path)
            if not lic:
                raise Rejection("no licence file")
            paths |= {lic} | {p for p in repo.tree if "/" not in p and re.match(r"(notice|third_party)", p, re.I)}
            files, texts, downloads = inspect(repo, paths, reviewed)
            head = frontmatter(texts[path])
            declared = " ".join(str(head.get("license") or "").split())
            decided = terms.get("licence") or s.get("licences", {}).get(name)  # read by a person and written in the selection
            try:
                license_, basis = (decided, "decision") if decided else licences.resolve(declared, repo.read(lic).decode("utf-8", "replace"), s["license"])
            except licences.Conflict as e:
                raise Rejection(f"licence: {e}")
            # The publisher's own card, where there is one: owner, licence, dependencies and known risks.
            card = next((p for p in sorted(files) if posixpath.dirname(p) == base
                         and re.fullmatch(r"(skill|plugin)-card\.md", posixpath.basename(p), re.I)), None)
            # And its signature, where it signs. A signature that does not hold is a rejection, not a warning.
            signed, sig_note = None, None
            sig = next((p for p in repo.tree if posixpath.dirname(p) == base and p.endswith(".sig")), None)
            if sig:
                root = ROOT / "sources/keys" / f"{repo_name.split('/')[0].lower()}.pem"
                if root.is_file():
                    try:
                        kept, uncovered, _ = signatures.verdict(repo.read(sig), root.read_bytes(),
                                                               {posixpath.relpath(p, base): repo.read(p) for p in files if p.startswith(base + "/")})
                    except signatures.Unsigned as e:
                        raise Rejection(f"the publisher's signature does not hold: {e}")
                    signed = {"file": posixpath.relpath(sig, base), "verdict": "verified", "covered": len(kept),
                              **({"not_covered": uncovered[:8]} if uncovered else {})}
                else:
                    sig_note = {"file": posixpath.relpath(sig, base), "verdict": "present, not checked",
                                "why": f"no root certificate for {repo_name.split('/')[0]} in sources/keys"}
            sl = slug(name)
            cid = sl if sl.startswith(prov + "-") else f"{prov}-{sl}"
            decls[cid] = declare(cid, name, license_, {"repository": m["repository"], "commit": s["commit"]}, path, head, files, texts, downloads, missing, " ".join(x for x in (s.get("notice"), s.get("notices", {}).get(name), terms.get("notice")) if x) or None, out, card, signed)
        except Rejection as e:
            rejections.append(f"{repo_name} {name}: {e}")
            continue
        ids[path] = by_name[name] = cid
        m["files"].update(files)
        m["skills"][cid] = {"license": lic, "basis": basis, **({"declared": declared[:160]} if declared and declared != license_ else {}), "files": sorted(files), **({"signature": signed or sig_note} if (signed or sig_note) else {})}
    for cid, e in m["skills"].items():
        own_name = decls[cid]["name"]
        rel = {ids[p] for p in e["files"] if p in ids} | {by_name[n] for n in cited[own_name] if n in by_name}
        rel -= {cid}
        if rel:
            decls[cid]["related"] = sorted(rel)
    for x in (repo.batch, repo.check):
        x.stdin.close()
        x.stdout.close()
        x.wait()
    return m, decls, rejections


def write(repo_name, m, decls, where):
    """Its manifest and the card of each of its Capabilities."""
    f = repo_name.replace("/", "+")
    lines = ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v)}" for k, v in sorted(m["files"].items()))
    head = json.dumps({k: m[k] for k in ("repository", "commit")}, indent=1)[:-2]
    skills = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(m["skills"].items()))
    (ROOT / "sources" / f"{f}.json").write_text(f'{head},\n "skills": {{\n{skills}\n }},\n "files": {{\n{lines}\n }}\n}}\n', "utf-8")
    for cid in m["skills"]:
        d = OUTPUT / where[cid] / cid
        d.mkdir(parents=True)
        (d / "capability.json").write_text(json.dumps(decls[cid], ensure_ascii=False, indent=1) + "\n", "utf-8")
        (d / "remote.json").write_text(json.dumps({"source": f, "skill": cid}) + "\n", "utf-8")


def approved_texts():
    """Digests of the files with a signal that somebody read and found harmless."""
    read = json.loads((ROOT / "sources/reviewed.json").read_text("utf-8"))
    return {x["sha256"] for x in read} | {(x["sha256"], s) for x in read for s in x["signals"]}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--sources", required=True)
    a.add_argument("--only", nargs="+", metavar="OWNER/REPOSITORY")
    o = a.parse_args()
    sources = Path(o.sources)
    sel, rejections, reviewed = json.loads(SELECTION.read_text("utf-8")), [], approved_texts()
    if o.only:
        sel = {name: sel[name] for name in o.only}
    decls, manifests = {}, {}
    for repo_name, s in sorted(sel.items()):
        manifests[repo_name], more, no = build(repo_name, s, sources / repo_name.replace("/", "+"), reviewed)
        decls.update(more)
        rejections += no
    if rejections:
        sys.exit("Rejected; fix the selection:\n  " + "\n  ".join(rejections))
    where = {cid: place(cid) for cid in decls}  # fail here, before deleting anything
    mine = {name.replace("/", "+") for name in sel}
    for f in list(OUTPUT.glob("*/*/*/remote.json")):
        if not o.only or json.loads(f.read_text("utf-8"))["source"] in mine:
            shutil.rmtree(f.parent)
    for f in (ROOT / "sources").glob("*+*.json"):
        if not o.only or f.stem in mine:
            f.unlink()
    for repo_name, m in manifests.items():
        write(repo_name, m, decls, where)
    print(f"{len(decls)} imported from {len(manifests)} repositories. ", dict(collections.Counter(d["license"] for d in decls.values())))
    print("With missing resources:", sum(any(r["id"] == "missing-resources" for r in d["requirements"]) for d in decls.values()),
          "· that run what they download:", sum(signals.UNPINNED in d["limits"]["effects"] for d in decls.values()))


if __name__ == "__main__":
    main()
