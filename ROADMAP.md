# Roadmap

## Before going public

- [ ] Read NSA PP-26-4956 itself and upgrade its positions from `secondary`, or correct
      them. Open questions to settle from the PDF:
  - The Action 3 footnote reproduced as "2K": is it 2048-bit RSA, and does it apply only
    to roots of trust?
  - Is P-521 really absent from Table II (CNSA 1.0) while being excluded from the flag
    list?
  - The exact RFC the TLS action cites for hybrid key exchange.
- [ ] Confirm the CNSS Policy 15 milestones (2027 and 2030) from the policy itself.
- [ ] Read the full CNSA 2.0 FAQ, not just excerpts, and upgrade those positions.
- [ ] Spot-check NIST IR 8547 Tables 2 to 8 by eye. They were read through automated text
      extraction, and Table 4's RSA row did not extract cleanly.
- [ ] Turn on branch protection and signed tags.
- [ ] `python tools/validate.py --release` passes.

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
