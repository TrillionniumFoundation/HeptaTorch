# Combined1877 inherited float regression

This suite executes all four frozen F32/F64 arithmetic populations on the actual
combined1877 native image. It does not transfer the parent1551 or float1660 test
results to the combined image.

The retained local validation passed the complete four-family native matrix,
the actual private Torch reference, all four full physical/numerical joins,
and the original controls replay. The exact census and original report hashes
are in `reports/validation.json`.

The tested image is fixed by the production combined reader:

- Aggregate source SHA-256: `ef404b2fec21c5651c2dbdd9becf13a12781752759503385811e7c8912efb38b`.
- ELF SHA-256: `b0a77fd61837e66d1d20a2dfcdb9aaed347256801c3dc10193b3bde2f76cd239`.
- Complete source functions: 1877; compiler units: 34.
- Combined profile SHA-256: `31b4678097a2be2c47095c3ad481022ac37e91486017203c9011dd7517538152`.
- Compiler, linker32, build-stream, stack, source, object and ELF predicates are
  the full production `rankn_combined_v1/check_build.py` reader. The linker input
  budget is explicitly 32 MiB. Other resource contracts remain unchanged.

## Frozen original populations

`frozen.json` fixes all five original arithmetic-suite Python files and all 68
original dependencies. The adapter checks the complete inventory before and
after execution and retains the actual source files. Original case generation,
native execution, output/layout/ownership checks, and physical replay bodies
execute unchanged. Only the explicit cold-build reader dependency selects the
new combined image.

| Family | Cases | Calls | Frames | Owner observations | Logical words |
| --- | ---: | ---: | ---: | ---: | ---: |
| F32 add/sub/mul | 496 | 1488 | 3503 | 3472 | 8742 |
| F64 add/sub/mul | 512 | 1536 | 3616 | 3584 | 11814 |
| F32 division | 572 | 572 | 2896 | 2860 | 7538 |
| F64 division | 588 | 588 | 2977 | 2940 | 8562 |
| Total | 2168 | 4184 | 12992 | 12856 | 36656 |

The frozen original status strings contain `ARITHMETIC_1551`. They remain in
inner receipts because the original checkers are unchanged. The outer receipts
identify combined1877 by its full actual source/profile/ELF binding.

The original controls also execute on this image: per dtype, 33 refusal
transactions, five retained-view calls, and one real child-process OOM followed
by recovery in that same child. The resource test retains its original 56 MiB
address-space limit. Mixed F32/F64 operations and late transaction rollback
checks remain part of that suite. Resource recovery uses a later request in
the same original child process. Numerical acceptance includes all eleven
typed snapshot fields, every physical output byte, fresh storage and complete
input/output lifetime checks; a separate integer IEEE oracle checks each
output word.

## Actual private Torch reference

The reference executable must be a complete private CPython 3.12 installation.
The actual wheel, full wheel-member anchor, and complete copied Python/support
manifest are validated by the unchanged full custodian in
`rankn_float_copysign_v1/reference_environment.py`. The independent inventory
in `rankn_half_arithmetic_v1/private_inventory.py` checks the exact set of all
installed files, including bytes, SHA-256, modes, device/inode identities,
link counts and timestamps, before and after the original collector.

Expected inventory counts are derived from the immutable wheel anchor plus the
actual copied manifest. The accepted local installation has 12,567 wheel
members, 4,957 copied support/Python files and one existing shared lock: 17,525
files total. Those counts are evidence about that installation, not replacement
acceptance constants.

The same existing `strict-oracle.lock` inode is exclusively held during each
outer inventory epoch and by the actual Torch collector. The outer engine
releases its lock before launching the collector and reacquires it after the
collector exits. Reports explicitly state
`continuous_outer_exclusive_lock=false`; the suite does not claim a continuous
outer lock. The collector's original seven files and exact process streams are
retained unchanged, alongside complete independent inventories.

F32 binary and both division families use their unchanged original reference
entry points. Their original three-library checks remain part of the original
reference readers. They are not treated as a complete installed-environment
custodian; the independent outer inventory supplies that separate check.

### Explicit F64 binary entry adaptation

The historical F64 binary producer requires the lock at
`<repository>/build/strict-oracle.lock`, and the historical reader requires the
same recorded path. The initial actual run failed before executing any case
because that historical path does not exist here. Its exit, failure report and
original process streams are retained.

`f64_portable.py` is a separately identified actual entry. It loads the entire
frozen original reference source and executes the original `main`,
`collect_case`, case generator, snapshots and all semantic/lifetime bodies.
Only `reference_identity.LOCK_PATH` is injected with the actual existing private
lock path. The new supervisor retains the real new child command, actual
adapter source identity, the one dependency override and complete two-stream
EOF. It does not claim that the historical entry was executed.

Its reader replaces exactly one closed metadata span of the frozen original
reference reader with explicit private interpreter/wheel/lock and new child
command/source checks. Reversing that one span must reproduce the entire
original reader byte-for-byte. All original integer arithmetic, input,
snapshot, layout, ownership, lifetime, wheel, maps and stream checks remain.
Comparison receipts explicitly report the historical entry-metadata exception;
they do not claim every historical reference predicate is unchanged.

`reference_f64.py` applies the same unchanged complete private custodian around
this new entry and retains the adaptation separately. No historical receipt is
rewritten or reused.

## Commands

Run heavy jobs serially. Full build binding and complete private inventories can
consume substantial memory. An executor disconnect occurred during the initial
concurrent attempt; its cause is unconfirmed. That attempt has no recoverable process exit receipts and is
recorded as interrupted, never passed.

Create each reference in a new directory using the actual private interpreter:

```sh
PRIVATE=/absolute/private-prefix
REFERENCE=/absolute/new-reference-root

"$PRIVATE/bin/python3.12" -I -B tests/rankn_combined_float_v1/reference.py \
  --family f32_binary --prefix "$PRIVATE" --copied-manifest /absolute/private-copy-manifest.json \
  --output "$REFERENCE/f32_binary"

"$PRIVATE/bin/python3.12" -I -B tests/rankn_combined_float_v1/reference.py \
  --family f32_div --prefix "$PRIVATE" --copied-manifest /absolute/private-copy-manifest.json \
  --output "$REFERENCE/f32_div"

"$PRIVATE/bin/python3.12" -I -B tests/rankn_combined_float_v1/reference.py \
  --family f64_div --prefix "$PRIVATE" --copied-manifest /absolute/private-copy-manifest.json \
  --output "$REFERENCE/f64_div"

"$PRIVATE/bin/python3.12" -I -B tests/rankn_combined_float_v1/reference_f64.py \
  --prefix "$PRIVATE" --copied-manifest /absolute/private-copy-manifest.json \
  --output "$REFERENCE/f64_binary-portable"
```

The serial native phase executes all four full populations and the full controls
on the selected combined image. Each process has fresh stdout/stderr files,
observed exit and EOF, and a retained exact invocation:

```sh
python3 -I -S -B tests/rankn_combined_float_v1/matrix.py native \
  --build-report /absolute/combined1877/native/build.json \
  --output /absolute/new-float-execution
```

The comparison phase performs the complete original physical replay and
numerical comparison for each family, and the complete controls replay:

```sh
python3 -I -S -B tests/rankn_combined_float_v1/matrix.py compare \
  --build-report /absolute/combined1877/native/build.json \
  --output /absolute/new-float-execution \
  --reference-root "$REFERENCE" --wheel "$PRIVATE/pytorch-reference-wheel.whl"
```

`entry_controls.py` additionally accepts the actual F64 entry metadata and
rejects five independently mismatched child-command, lock, source and override
records. It changes only in-memory copies; all actual reference files remain
unchanged.

Individual entries are available through `suite.py native`, `suite.py
controls`, `suite.py replay`, and `compare.py`. Every output is created anew;
failed and interrupted directories remain separate.

## Scope of evidence

A successful matrix establishes these complete inherited F32/F64 families on
the actual combined1877 image, including the original resource/refusal/rollback
controls and independently observed actual Torch values. It does not qualify
every operation present in the combined image, certify all PyTorch APIs, or
close the whole PyTorch rewrite. Those broad completion flags remain false.

