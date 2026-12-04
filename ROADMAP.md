# Roadmap

## Before going public

- [x] Read NSA PP-26-4956 itself and upgrade its positions from `secondary` (done
      2026-12-03, all 7 pages; every quote matched). What the PDF settled:
  - The PDF itself writes "2K" (and "RSA 3K" in the sentence the footnote hangs on). It
    never spells out 2048; we read it as 2048-bit by analogy. The footnote is attached
    to the roots-of-trust sentence, so it is scoped to roots.
  - P-521 is absent from Table II: CNSA 1.0 lists only P-384 for ECDH and ECDSA. Action 1
    still leaves P-521 off its flag list. Both recorded as-is; no interim position for it.
  - Hybrid key exchange: "IETF RFC 10024 specifications" (reference [5], "Post-Quantum
    Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3"). Read 2026-12-03; its three
    groups are now records.
  - Also in the PDF, not yet used: Action 2 says to remove weaker EC and deprecated DH
    options "(e.g., IKE groups 22-24)"; reference [4] is draft-becker-cnsa2-tls-profile;
    reference [2] is the CNSA 2.0 FAQ dated October 2026 (v2.2) and [1] is CNSS Policy 15
    dated March 2025, the targets for the next two items.
- [~] Confirm the CNSS Policy 15 milestones from the policy itself. Confirmed from the
      CNSA 2.0 FAQ v2.2 (which states CNSSP 15's dates), and a third milestone added
      (2031-12-31, CNSA 2.0 mandated for use). The policy text is still unread: cnss.gov's
      certificate chain is rejected by standard trust stores. Read it if a trusted copy turns up.
- [x] Read the full CNSA 2.0 FAQ (v2.2, October 2026, 31 pages) and upgrade those positions.
- [x] Spot-check NIST IR 8547 Tables 2 to 8 by eye (2026-12-03). All rows match; Table 4's
      RSA row is clear (SP 800-56B, deprecated after 2030, disallowed after 2035). Fixed: the
      AES statement ("does not expect to transition away from AES") is not in the final text
      and was restated from Sec. 4.1.3; SHA-384/512 categories made exact; ML-DSA-44 footnote added.
- [x] Turn on branch protection (2026-12-03). Signed tags still open.
- [x] `python tools/validate.py --release` passes (2026-12-03).

## Keeping current

- [x] Daily source watcher (GitHub Action, opens issues; added 2026-12-03). NSA documents
  are `manual`: media.defense.gov and nsa.gov refuse scripted requests.

## Next sources

- [x] Germany, BSI TR-02102-1, -2 (TLS) and -4 (SSH), all version 2026-01 (added 2026-12-03).
  Open: TR-02102-3 (IPsec); SSH hybrid methods (BSI intends to recommend the P-curve ones
  once draft-ietf-sshm-mlkem-hybrid-kex is an RFC) have no records; no records yet for FrodoKEM, Classic McEliece,
  Brainpool curves, ECGDSA, TLS versions or cipher suites. BSI says it will recommend
  SecP256r1MLKEM768 and SecP384r1MLKEM1024 once their RFC is out; the watcher covers its
  next edition.
- [x] United Kingdom, NCSC: PQC white paper, migration timelines, TLS guidance (added 2026-12-03).
  Open: NCSC's cryptographic agility blog (2026-12-03) is a blog post, not guidance.
- [x] France, ANSSI-PG-083 v3.00 (added 2026-12-03). Open: ANSSI's 2021 selection guide
  (ANSSI-PA-079) lists Curve25519 and Curve448 as recommended but predates the quantum
  revision; ANSSI's PQC position papers sit on cyber.gouv.fr, which blocks scripted requests.
- [x] Canada, CCCS ITSP.40.111 v5, ITSM.40.001 and ITSP.40.062 v3 (TLS and SSH lists; added
  2026-12-03). Open: ITSP.40.062's IPsec, SNMPv3 and S/MIME lists; its next version is expected
  to add post-quantum (hybrid) configurations.
- [x] Australia, ASD ISM Guidelines for cryptography, December 2026 (added 2026-12-03). The
  watcher can't reach cyber.gov.au; new quarterly releases are a manual check.
- [x] EU coordinated post-quantum roadmap, Part 1 v1.1 (milestones; added 2026-12-03). Later parts
  with technical recommendations are still to come.

## Next algorithms

- [x] Hybrid TLS groups: X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024 (RFC 10024).
  Open: NSA's advisory does not say whether its curve flag list applies to the classical half
  of a hybrid, so the X25519 and P-256 hybrids carry no advisory position. NSA's CNSA 2.0 TLS
  profile is still an Internet-Draft (pure ML-KEM-1024); record it when it becomes an RFC.
- secp256k1 (Bitcoin and Ethereum signatures) once an authority takes a position.
- FN-DSA (Falcon) and HQC when their FIPS are published.
- SLH-DSA split into parameter sets if a source distinguishes them.
- SSH and TLS identifiers mapped to records (`mlkem768x25519-sha256`, etc.).

## Integrations

- A small reader library so scanners can consume the feed in a few lines.
- A CycloneDX CBOM checker: judge an existing CBOM against the feed.
- The post-quantum pull-request bot reads its upgrade rules from here.
