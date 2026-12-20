# Seven finite comparisons against an executed Torch reference

The candidate `69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b` (13,803,520 bytes) matches seven actually executed groups from the installed Torch 2.15.0+cpu environment. This is the candidate built from projected HIA source `d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53`. It is separate from the original NG3951 source and default runtime.

The groups cover dense aliases and transposed copies for float32, float64, int64 and bool; a partial flatten with zero-sized axes; scalar F64 backward; and weighted F64 leaf backward. The final weights include `2**-30` and `1 + 2**-40`; the complete gradient bytes match the reference. All seven candidate sessions close cleanly and pass native object audits. The complete 87 request/response frames have been checked against every recorded frame length and digest. The native comparison took 2.702315744 seconds. Original, copied and control inputs were physically unchanged.

The installed Torch reference ran separately through its existing CPython 3.12 interpreter and completed with authoritative exit 0, empty stderr and both streams at EOF. Its seven groups took 7.988826221 seconds. The exact executed controller, interpreter record and complete report were retrieved independently; the raw process/tool observations are included.

## Exact upstream source relationship

The installed wheel reports Git version `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The repository targets `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. Official Git commit objects show that the former is the latter's sole parent. Their complete root trees each have 74 entries; 73 entries, including the complete `aten` and `torch` trees, have identical object IDs and modes.

The only changed file is `pyproject.toml`. Complete old/new file bytes show exactly one 286-byte insertion: a Ruff comment and `target-version = "py310"`. The packet includes both commit objects, both complete root trees and both complete file bodies. The checker verifies the direct parent, all unchanged entries, both Git blob identities and the exact insertion.

This establishes the reported runtime source relationship. It does not equate different Git version strings, qualify every installed shared library, or complete the fixed-target interoperability gates.

## Restore and replay

Run `python3 -I -S -B verify.py --output /absolute/new/directory` to restore every indexed original byte and mode, including the candidate ELF, all six executed binding modules, full native traces, actual remote originals, complete upstream records and tool observations. Add `--replay` to repeat the seven candidate comparisons against the retained actual reference values.

For replay, the reader changes exactly two fixed input-directory constants in the retained controller so it reads the restored image and binding copies. It records the full old/new controller identities and exact substitutions. It runs the same numerical statements, checks the complete result bytes, and validates all new raw frame streams. It does not rerun the remote Torch environment or transfer any old physical identity to restored files.

The separate candidate package supplies the complete cold-build and materialization records. This packet retains that build receipt and checks the resulting executable's complete identity; it does not claim to recreate the compiler or all 37 build inputs.

All qualification fields remain explicit: no complete installed-distribution qualification, strict interoperability qualification, source33 admission, original35 admission or default promotion. The broader F64 lifetime/refusal limits and the original 19/20 focused result remain in the candidate's own evidence.
