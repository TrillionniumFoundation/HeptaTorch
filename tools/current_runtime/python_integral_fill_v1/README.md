# Public I64 and Bool scalar fill

This increment connects `Tensor.fill_(scalar)` for admitted I64 and Bool tensors to the existing HIA fill operation. The Python client converts a scalar to its wire word; HIA performs the storage write, alias traversal, admission checks and shared version update. The original floating-point and complex branches remain byte-equivalent after removing the new branch and restoring the method description. All other Python AST nodes and all ten other client modules are unchanged.

The fixed population contains 106 ordinary public-API cases: 53 I64 and 53 Bool. It covers rank zero through eight, dense and strided storage, overlapping and zero-stride views, empty tensors, released roots, repeated writes, integer boundaries, float truncation, non-finite values, complex scalar conversion and rejected nonnumeric values. One fixed Torch capture supplies all reference observations. Exact comparisons check logical data bytes, alias/root contents, layout, return identity, exception class, version changes and preservation after failure. Exception message wording is outside this finite comparison.

The previous client passed 6/106; all 100 failures and the full 106-session, 2,414-frame baseline are retained. The new client passes 106/106 with 5,871 exact checks over 106 actual native sessions and 2,499 frames. Both native histories are replayed in full. The same candidate also consumes the complete historical request/response records for 50 component-view cases, 64 floating-point fill cases and 44 complex-fill cases: 158 historical sessions, 5,621 frames and respectively 4,818, 3,643 and 5,334 checks. These retained-session regressions are offline replays, not additional native executions.

The package contains complete original source, client, fixed plans, reference observations and SDK bodies, native stdout/stderr, terminal records and protocol bytes. Its public reader restores every member with exact bytes and modes, verifies the full unique-reference archive, regenerates the plan and client from source, verifies whole-file inverses, and replays 370 total recorded sessions and 10,534 frames. It runs without Torch and forbids native process creation inside the replay observers.

From this directory:

```sh
python3 -I -S -B run.py --output /tmp/heptatorch-integral-fill-review
```

Use a fresh output directory. The reader creates a complete report and child command, stream and terminal records.

Production client: 45,395 bytes, SHA-256 `de5ef9b5bba409c6d33a74303ec0c292055a9cb1263481791b8f5bb2fee65765`. It extends the 44,061-byte `ed62e4285e62f0e2bce2d6221d8d684b9c8cb6cf2cbca23391c6ec7facadc2c1` client. The exact existing HIA image is 14,102,528 bytes, SHA-256 `829b4c8a3cddf8deccdf26218f181c0674516bd91311842b50d509ed85a92c92`; source is 12,170,705 bytes, SHA-256 `abee96a87d96cea1aac9063ae7c4084dda9a7099ffbc42b2a66095b815e83439`. This increment changes no HIA body and performs no new HIA compilation.

Tensor-valued fill arguments, other mutation APIs, general autograd coverage and complete PyTorch compatibility remain open. The default 3844/HTOPT067 runtime and all complete subsystem qualification gates remain unchanged.
