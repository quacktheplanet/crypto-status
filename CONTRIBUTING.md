# Contributing

## The review bar

The question is not "is this algorithm weak." It is **"did an authority say this, and can
a reader check it."**

A position merges when every answer is yes:

- [ ] **Official.** It cites a document published by the authority itself: a standard,
      policy, advisory or FAQ. Not a news article, a blog, a conference talk or a tweet,
      however expert. Those can go in `secondaryReferences` to help a reviewer find the
      text; they cannot be the source.
- [ ] **Locatable.** `locator` points to a section, table, action or page a reviewer can
      open and find.
- [ ] **Faithful.** `status` and `statement` say what the document says, in its scope.
      If the document says "flag", the status is `flagged`, not `deprecated`. If it says
      "after 2030", `asWritten` says "after 2030".
- [ ] **Honest about verification.** `primary` only if you read the official document.
      If you could only read excerpts or quotations, say so.
- [ ] **No rumours.** Readings between the lines, leaks and unconfirmed cryptanalysis do
      not belong here, even when they come from people who are usually right.

## Adding an authority

1. Add `sources/<id>.json`. If the authority's scope is new, add it to the `scope` enum in
   `schema/source.schema.json` and to the table in `tools/status.py`.
2. Add positions to the algorithms it covers. Create algorithm records it needs.
3. Add an entry to `watch/watchlist.json`: the SHA-256 of the PDF you read, or a version
   string from the page that lists editions. Use `manual` only if the site refuses scripts.
4. Run `python tools/build_feed.py --write`, `python tools/validate.py` and
   `python -m unittest discover tests`.

## Adding an algorithm

One file per algorithm or parameter set that authorities treat differently. P-256 and
P-384 are separate because the NSA treats them differently; SLH-DSA is one record until a
source distinguishes its parameter sets.

Give it the `aliases` scanners and config files actually use (`secp256r1`, `ES256`,
`ssh-ed25519`). Aliases may repeat across records when one name covers several uses.

## When the watcher opens an issue

A GitHub Action (`.github/workflows/watch.yml`) checks every watched document once a day
and opens an issue labelled `source-watch` when one changes or cannot be reached. Read the
document again. If the guidance changed, update the positions. Either way, update `expect` in
`watch/watchlist.json` in the same pull request and close the issue. The watcher never
edits the registry itself.

## Before a release

`python tools/validate.py --release` must pass: every position, source and milestone
checked against its official document, none left `secondary`.
