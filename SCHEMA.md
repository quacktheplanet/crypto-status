# Schema guide

The JSON Schemas in `schema/` are normative for structure. This document is normative for
meaning.

## Records

- **Source** (`sources/<id>.json`): one official document. Its `scope` says who it binds;
  its `verification` says how the document itself was read.
- **Algorithm** (`algorithms/<id>.json`): one algorithm or parameter set, with every
  **position** recorded about it.
- **Position**: one statement by one source about one algorithm, optionally narrowed to a
  use (`scope`) and dated (`start`).

The filename must equal the `id`. Ids are permanent from the first tagged release.

## Statuses

What the source says, normalised. Listed most severe first; `tools/status.py` uses this
order to pick a headline when several positions are in force at once.

| Status | Meaning |
| --- | --- |
| `disallowed` | Must not be used. |
| `deprecated` | May still be used, with risk the authority acknowledges. |
| `not-approved` | Absent from the authority's allow-list, or below its required parameters. |
| `flagged` | The authority tells people to inventory it for replacement. **Not a claim that it is broken.** |
| `not-flagged` | Explicitly left out of a flag list. Not an approval. |
| `interim` | Acceptable as a stop-gap during transition. Not an end state. |
| `restricted` | Approved only for the uses in `scope`. |
| `approved` | Approved within the source's scope. |

A status describes the authority's position in **its own scope**. `not-approved` under
CNSA 2.0 means "not approved for U.S. National Security Systems", nothing more. ML-KEM-768
is `not-approved` there and `approved` by NIST, and both are true.

## Basis

How directly the source supports the position. Scanners may want to treat these
differently.

| Basis | The source… |
| --- | --- |
| `explicit` | names this algorithm or parameter set. |
| `category` | names a class that contains it. The NSA advisory flags "elliptic curves other than P-384 or P-521"; it never writes "P-256". |
| `list-membership` | publishes an allow-list or a minimum, and this algorithm is on or off it. |

## Dates

`start` is the first day a status applies, in ISO form. Sources rarely write dates that
way, so any position with `start` must also carry `asWritten`, the source's own words.
"Deprecated after 2030" is stored as `start: 2031-01-01`, `asWritten: "Deprecated after
2030"`. A position without `start` applies from its source's `published` date.

## Verification

| Level | Meaning |
| --- | --- |
| `primary` | Checked against the official document. |
| `primary-excerpt` | Checked against excerpts of the official document, not the whole of it. |
| `secondary` | The official document was not read. Checked against independent outlets quoting it. |

A position cannot claim a higher level than its source. `secondary` is allowed while the
registry is private and blocked by `tools/validate.py --release`.

## `quantumVulnerable`

True when a large enough quantum computer running Shor's algorithm breaks the algorithm.
It describes the class of algorithm, not any recent discovery, and it is the only
judgement the registry makes itself.

## Quotes

`quote` holds a short exact excerpt, only where the exact words matter (the NSA's flag
list, for example). 25 words at most; everything else is paraphrased in `statement`.
