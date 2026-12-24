# Actual public I64 unary gate candidate

This package adds a finite executable reference and native comparison gate for existing current4211 I64 unary kernels. It changes no HIA function and does not replace the published standalone client derivation. Actual CPython controls, Torch, HIA, and the independent stopped readers have not yet run for this package.

## Fixed population

The 19 complete physical inputs exercise neg, abs, sign and bitwise_not, for 76 actual operations. Ranks are 0, 1, 2, 4, 5, 16, 32 and 64, with dense, permuted, gapped, zero-stride, overlapping, singleton maximal-stride, and empty-at-storage-extent cases. All signed input words are Python integers packed directly into complete little-endian I64 bytes, including MIN, MAX and values surrounding 2^53. No output is computed by a Python numerical fallback.

Sixteen low-rank neg/abs operations retain opcode3; sixty operations use the existing opcode157 version1/action1..4 path. All nine output fields, including logical and physical bytes, must exactly equal the independently observed private Torch result. No tolerance is applied. The selected empty cases have offset equal to storage extent; this finite corpus does not claim to cover every empty-overhang layout.

The actual native process preserves 172 complete original Owner snapshots and the complete request, response, journal, stderr and terminal records. Original input-owned regions remain unchanged, every result owns distinct Tensor/Storage/Version objects, and all handles and geometry holds are released. The pure reader independently consumes every case, operation, Owner capture and frame after process stop.

## Same-job integration

Use native-input.json for all 67 fixed runtime paths and exact identities (48 Python files; 4,961,929 total bytes, including the original 2,227,036-byte wheel-members anchor). That anchor is an existing runtime dependency. It was not newly fetched by the small hosted construction reviewer; the original actual private reader still requires its complete bytes.

The caller must first qualify the current same-job complete original two-cold build and its binary. It must run the original private reference preparation and the full stopped reference reader. Neither arbitrary binary pins nor source proofs grant native qualification.

The reference parent uses isolated CPython3.12 -I -S -B:
```text
reference_unary.py source --repository ROOT --input ROOT/continuation/i64_unary_public_v1/native-v1/unary-reference-input.json --input-sha256 be56bd0fec42392479a0fd04c0dd0c23edcaf894f16306597e648367d2ddad81
reference_unary.py run --repository ROOT --input INPUT --input-sha256 SHA --reference-root PREPARED_PRIVATE_ROOT --output FRESH
reference_unary.py read --repository ROOT --input INPUT --input-sha256 SHA --output STOPPED_OUTPUT
```
The private Torch child retains the original -I -B, exact BASE3 entry environment, complete begin/finish/read custody and 600-second original supervisor. One child runs all 76 observations. Each actual call retains separate complete before/result files. A missing child report does not establish whether Torch ran. Source-semantics commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and actual-wheel build d0f2af8b66b20da4baa50644c0cd3f887a2eae2e remain distinct.

Import the exact native worker after whole-binding it into custody. Both APIs take the same ten arguments:
```python
run_unary_native(A, custody, repository, binary, expected_binary_pin,
                 client14, client_admission, reference_path, reference_pin, output)
read_unary_report(A, custody, repository, binary, expected_binary_pin,
                  client14, client_admission, reference_path, reference_pin, output)
```
The first starts the real original native session and returns its complete reader result. The second performs stopped replay without another HIA/Torch process. Invoke the first inside the original isolated 600-second native supervisor, then independently invoke the second in the final parent. Preserve the complete REPORT.json and all original artifacts. Returned facts exclude unrelated caller-global custody entries.

Run source_controls(A, same_loaded_worker_module) in actual CPython before native execution. It uses the complete original encoder and strict unary parser for 98 explicitly synthetic SOURCE observations: 77 positive and 21 refusal cases. It does not observe HIA, Torch or Owner memory.

## Current client admission

The caller supplies client_admission={path: absolute complete SOURCE report, pin: exact three-field identity}. The gate requires root's fixed final metadata producer 28c5ab32... and input bd9714ba..., all 14 physical files, complete five-domain interface records (396+95+302+361+469=1623), and the exact metadata repair records (214 observations, 52 intended changes, five refusals), totaling 1837 SOURCE observations.

standalone_families is read from complete_controls. The worker repeats all 361 unary SOURCE observations and all 214 current metadata observations against those actual 14 files and requires complete typed equality with the admitted records. Twelve complete unary callable byte regions must match the independent standalone derivation. The combined scalar/comparison additions and fixed metadata successor are admitted through their exact final identities; the standalone unary input remains unchanged.

## Review and pending execution

audit/replay.js exposes replayUnaryNative(H, IO). It whole-reads 34 fixed inputs (1,951,318 bytes), replays all 97 literal groups/143 occurrences forward and backward, checks the actual producer/consumer fields, and reproduces the complete 908-check finding byte for byte. This is hosted source construction review, not CPython compilation or native execution.

Publication is handled only by the root agent. Reference, native numeric qualification, original two-cold qualification and complete actual readback remain pending until the unified workflow records their real outputs. This package grants no other dtype, scalar operand, inplace/out, or full PyTorch qualification.
