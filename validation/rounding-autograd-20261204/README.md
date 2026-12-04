# F32 trunc/floor/ceil reverse differentiation: executed evidence

The two cold builds contain 855 HIA functions in 16 units. Every object and
the final static native executable match between builds. The executable
SHA-256 is `4e9fe21b0614604667cd378c066e1fbd8cfaf09b04cdf8bfc7345ec972f2749c`.

The main suite passed 189 differentiation cases, 756 seeded backward rounds,
189 no-grad comparisons, 75 graph compositions, nine mutation cases, three
sets of parent/admission/rollback controls and three real allocation-failure
and same-request recovery cases. A separate retained-gradient suite passed
six cases with 18 seeded backward rounds, including empty gradients, gradient
clearing, repeated backward and public input release before final backward.
The two successful suites record 11,982 native protocol frames. Both passed
all eleven original locked-PyTorch oracle provenance checks.

`evidence.tar.xz` retains all 294 files from the executed parent build, both
candidate builds, the complete main execution, the successful retained
execution, the failed first retained harness and all pinned helper inputs.
The first retained harness incorrectly read a nonleaf gradient through the
leaf-only command 11. Native status 5 correctly refused it. The preserved
corrected runner uses public gradient command 91, reads its tensor through
command 39 and releases the public gradient through command 41. Clearing the
retained gradient uses the existing public assignment command 92.

Every archive member was independently decompressed and its full byte length
and SHA-256 checked against `archive.json` before publishing. Archive SHA-256:
`67953389868fa22453c680c72d32dae12d2af2a7195bc9a275a57fc7e0c4d266`.

The execution closes this finite native CPU differentiation profile. It adds
no full-declaration or full-PyTorch acceptance credit. Source transformation
and reproduction commands are in
`tools/current_runtime/opt_in_rounding_autograd/README.md`.
