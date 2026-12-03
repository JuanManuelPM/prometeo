# Launcher V2 candidate (not promoted)

Single self-contained launcher assembled offline from V1, tested ops primitives, profile module and R2 factory. New ASCII torus, adaptive menu, local profiles/inventory, backup commands, independent rescue, cached public news, bounded fetch, health check and transactional activation. Factory candidate only builds ISO; USB writing blocked. R2 payload checks retained, launcher bundled, first-login autostart and BASE fallback, netinst remains online. Six real desktop sessions and actual install still pending. No production signing key, no signed production update. Health check is not a sandbox. Do not use with private data until integration validated.

SHA256 candidate: 1547a820a025ad51d2ff5bce1bea150996e45d7060a3d4f70c13476f658efb58

Assembly: python3 assemble.py /tmp/prometeo.py; cmp /tmp/prometeo.py prometeo.py. Candidate not the permanent bootstrap until results verified.
