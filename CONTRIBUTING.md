# Proposing a Capability

**Your agent found a gap or a mistake?** It can draft the proposal and give you the link to send it: [how it works](docs/contribute.md). Nothing leaves without your yes.

**You found something wrong in the text of another author?** If you know the right figure and where it is official, [write an amendment](docs/amendments.md#write-one): it corrects that place here and leaves their repository alone. A list with the line, the mistake and the source also serves.

**You found a mistake, and nothing else?** [Say so in an issue](https://github.com/gonzalezpazmonica/open-capability-catalog/issues/new/choose), in English or Spanish: what it says, what is wrong and whether it could harm someone. It is a public page, so no personal data or secrets.

## Before adding one

Search first: `python tools/capabilities.py search "what it does"`. If one already serves that purpose, improve it with your judgement and add the source to `sources` and `provenance.md`. A new Capability covers a gap. If the text is someone else's, follow [this process](docs/selection.md#add-a-source).

## Steps

1. Copy `capabilities/knowledge/research/source-independence` to `capabilities/<domain>/<subdomain>/<id>` and adapt `capability.json`. Domains and subdomains are in [`map/taxonomy.json`](map/taxonomy.json).
2. Write it in English. For search in other languages, add its name and purpose under `locales`.
3. Remove personal data, secrets and material you have no right to distribute.
4. Declare in `needs` every concept or resource a decision depends on, and where it is resolved.
5. Use `not_evaluated` until there are results. With `partial` or `evaluated`, attach the evidence and state its scope.
6. If it is an entry point, add a line to [`map/routes.scm`](map/routes.scm) with the words people use to ask for it. Use words that are its own, such as names and terms of the trade: a route of common words takes the first places of searches that have nothing to do with it.
7. Nothing else is needed for search to find it. `python tools/build_vectors.py --model FOLDER` makes it more precise and keeps it fast: each text without a vector adds about 0.15 s to every search. The maintainer can run it later, but the tests stop at 20 pending texts.
8. Run `python tools/catalog.py index` and `python tests/run.py`.
9. Open a pull request.

Review checks whether someone outside the practice can apply it, or at least say precisely what is missing.

## Proposing a tool

If the answer can be computed, propose a [tool](docs/format.md#tools-) instead of a method. Copy `capabilities/delivery/planning/count-working-days`, keep it to one file that only reads, and prefer short answers: whoever reads them pays for every line. Exit with 0 when all is well, and with 1 when there is an error or it finds what it was looking for. `tests/test_tools.py` runs its sample.

## New versions and withdrawals

A published edition is not modified: any change of content raises `version`. The catalogue shows the latest; earlier ones stay in the history and in the published ZIPs.

To withdraw an edition, add to `withdrawals.json` an object with `publisher`, `id`, `version`, `issuer`, `effective` and `reason`.

## Generated content

Do not edit by hand folders starting with `savia-`, folders with `remote.json` or the manifests in `sources/`: they are regenerated. What came from Savia is corrected in its text, in `shared/savia/`, and [its card is written again](docs/format.md#correct-a-text-that-came-from-savia).
