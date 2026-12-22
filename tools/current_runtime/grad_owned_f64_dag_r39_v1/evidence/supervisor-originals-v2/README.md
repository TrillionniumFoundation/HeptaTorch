# Supervisor v2 original records

This carrier preserves all original v1/v2 supervisor files, the frozen 15-case
Linux test harness and fixtures, all 15 full receipts with embedded raw child
payloads, requests, controls, stdout/stderr and PID observations. It also seals
the serialized SDK request/response objects for this work and the final static
review of ROOT's separate native31 entry. No SDK objects are reconstructed.

The actual matrix is 15/15 PASS: three expected successful receipts, eleven
expected failure receipts, and one prerequisite rejection. There are 72
independent PID/start-time disappearance checks; the unrelated sentinel remains
alive throughout. Persistent injected SystemExit occurred five times, with four
explicit test-only nonblocking read delays. High descriptors reach at least
1100. The original test job ended exit 0 with durable complete dual EOF 1158/0.

The old v1 remains an unvalidated historical source. v2 fixes its high-FD
waiting/deadline path, exceptional receipt decoding, and early fork-return
boundary. Both complete sources and their unified delta are preserved.
Original stat values are provenance, not properties recreated at a new path.

## Format and saved-byte restoration

Concatenate the base64 files in the exact order listed by records-index.json.
Check each part's bytes and SHA256, base64-decode, check the gzip pin, decompress,
and check the payload pin. The JSON payload has schema and members. Each
member contains a canonical relative path, bytes, sha256, and content_b64.
Decode and verify every member before writing to a fresh output directory.
Paths under originals/ preserve the original absolute path spelling after the
prefix; raw-sdk/ contains SDK object serializations. source-manifest.json
contains full original byte/SHA and nine-field stat observations.

Packaging actually decoded all public parts and wrote a separate
restored-readback tree, then verified every restored member against its exact
pin and every original against its complete recorded stat identity. No process
test was repeated during packaging.

The directly published frozen driver files and original test report are copied
by ROOT alongside the native31 entry. To run that harness, supply a fresh case
root and a config JSON containing absolute python, module, root,
module_sha256, and the inputs paths to watch. Copy the frozen caller.py and
program.py into that root before running harness.py CONFIG.json. A fresh run
has new PID identities and is separate evidence.

The older missing 251-record ephemeral SDK cohort remains missing. This
bounded supervision package does not promote runtime/frontend defaults or any
of the 17 global rewrite gates. The contained native31 entry review is static;
ROOT publishes its actual cold-build/native31/22-guard results separately.
