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
    Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3"). Not yet read by us.
  - Also in the PDF, not yet used: Action 2 says to remove weaker EC and deprecated DH
    options "(e.g., IKE groups 22-24)"; reference [4] is draft-becker-cnsa2-tls-profile;
    reference [2] is the CNSA 2.0 FAQ dated October 2026 (v2.2) and [1] is CNSS Policy 15
    dated March 2025, the targets for the next two items.
- [~] Confirm the CNSS Policy 15 milestones from the policy itself. Confirmed from the
      CNSA 2.0 FAQ v2.2 (which states CNSSP 15's dates), and a third milestone added
      (2031-12-31, CNSA 2.0 mandated for use). The policy text is still unread: cnss.gov's
      certificate chain is rejected by standard trust stores. Read it if a trusted copy turns up.
- [x] Read the full CNSA 2.0 FAQ (v2.2, October 2026, 31 pages) and upgrade those positions.
- [ ] Spot-check NIST IR 8547 Tables 2 to 8 by eye. They were read through automated text
      extraction, and Table 4's RSA row did not extract cleanly.
- [ ] Turn on branch protection and signed tags.
- [x] `python tools/validate.py --release` passes (2026-12-03).

## Next sources

- Germany, BSI TR-02102 (current edition).
- United Kingdom, NCSC post-quantum migration timelines and TLS profiles.
- France, ANSSI; Canada, CCCS; Australia, ASD ISM cryptography controls.
- EU coordinated post-quantum roadmap.

## Next algorithms

- Hybrid TLS groups: X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024.
- secp256k1 (Bitcoin and Ethereum signatures) once an authority takes a position.
- FN-DSA (Falcon) and HQC when their FIPS are published.
- SLH-DSA split into parameter sets if a source distinguishes them.
- SSH and TLS identifiers mapped to records (`mlkem768x25519-sha256`, etc.).

## Integrations

- A small reader library so scanners can consume the feed in a few lines.
- A CycloneDX CBOM checker: judge an existing CBOM against the feed.
- The post-quantum pull-request bot reads its upgrade rules from here.
