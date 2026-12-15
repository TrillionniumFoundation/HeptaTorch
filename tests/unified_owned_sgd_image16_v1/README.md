# Original F32 owned SGD with the pinned image16 linker

This transparent adapter runs the unchanged
`tests/unified_owned_sgd_v1/run.py` coordinator, its unchanged streaming native
and pure workers, all 22 frozen original source files, and the actual Torch
comparison. It selects the independently reproduced 16 MiB linker identity
in the original build reader and performs whole-input identity checks with
bounded memory. The original numerical and ownership predicates remain intact.

It first checks the complete original coordinator/support/reader hashes,
the source-built image16 derivation, and unchanged input and stack limits.
The original build reader still reads the entire selected source/ELF,
compiler/linker, all source/object/stderr triples, complete link request and
all real process receipts. The original twelve ownership-function checks and
family discriminator check also execute unchanged. An explicit
`image16-admission.json` records this adaptation, including after a later
native gate failure. Passing admission never implies passing the native gate.

## Complete input checks with bounded memory

The actual comparator body is loaded from its fixed, unchanged source. Its
initial official-wheel identity expression uses the already pinned
`StreamInputs.hash_file` implementation instead of allocating the complete
209,530,490-byte wheel as one Python byte string. A checked AST derivation
replaces exactly that expression in the whole original `actual_torch`
function; all version, commit, AVX2, immutable-member, wheel-size and SHA256
predicates execute unchanged.

The same existing streamed hash implementation rechecks every bound input
after comparison. It reads every byte and preserves the ordinary-file test,
all seven metadata fields, exact length and SHA256 comparisons. Semantic file
reads and JSON decoding retain the original implementation. The actual
comparator still executes all five complete original numeric traversals and
both complete 12,567-member Torch installation checks. Its separate
`streamed-recheck-admission.json` is bound into the supervisor receipt and
records the complete-byte denominator and peak process RSS.

The first full run passed all 21 native cases and all 21 separate complete
pure replays. The actual comparator was then killed with signal 9 after
writing numerical observations and the installation-after record. A second,
diagnostic comparison with only the final recheck streamed was also killed
before its installation-before record. Both failures remain failures;
neither implies a completed actual comparison. A third diagnostic, with both
identity checks streamed, was killed after the installation-before record.
All three failures and their producer identities remain preserved. The exact
cause of signal 9 was not independently established.

After 421 MB of this task's verified, Library-archived duplicate raw files
were reclaimed and concurrent work was coordinated, the same complete
streaming comparator exited 0: all 3,736 queries and 10,632 numeric values
passed, all 288 updates were present, and all 12,567 installed members were
unchanged. Peak process RSS was 286,076 KiB. This diagnostic verifies the
complete comparator; it does not replace a successful full coordinator run.
Both initial and final identities still consume every byte. The complete
native21 gate is run again with the fixed adapter.

## Completed 2260 observation

`observed-2260-complete.json` records a full fresh coordinator run on source
`f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae`
and ELF `b903642821d2fc0aad64cf15c07ef2e83b6abbe33a9f40701a9903d4cddcd02f`.
The coordinator and actual Torch child both exited 0. All 21 native cases and
21 separate full pure replays passed, including the five complete schedules
with 288 total long-schedule steps, 16,138 frames and 33,099 full Owner captures.
The final original Torch comparator passed 3,736 numeric queries and 10,632
values. All 413 coordinator inputs and all 12,567 official installed members
were rechecked. The complete 4,922-member archive retains every raw frame and
Owner record, the actual reference, exact producer files and selected source
and executable. Its full manifest, SHA256 and persistent Library identity
are recorded in the observation.

The earlier killed runs remain separately preserved. This result qualifies
only the named F32 gate on that exact image; a different image must execute
the same complete gate again. The original explicit-state283 gap remains
open, and neither original35 nor private-reference custody is claimed.

## Completed combined2269 observation

`observed-2269-complete.json` records the entire gate executed again on source
`184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839`
and ELF `57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126`.
All 21 new native workers, 21 separate full pure replays and the final actual
Torch comparator completed with exit 0. The complete population again
contained 288 long-schedule steps, 16,138 frames, 33,099 whole Owner captures,
3,736 numeric queries and 10,632 compared values. All 413 coordinator inputs
and all official installed members were rechecked. The 4,919-member archive
retains this image's complete raw capture and the actual reference. Its
manifest, complete-byte readback and Library identity are in the observation.

No 2260 native acceptance was transferred to 2269. This F32 regression is
separate from the typed kind3 momentum/maximize populations on the same ELF.

## Run

Use an existing complete cold build, including every file named by its input
manifest and its native source/object/process artifacts. The old reader
expects byte-identical copies of the build's fixed tools in
`NATIVE/toolchain/stack-module-compiler` and
`NATIVE/toolchain/stack-linker-session`; the latter must be image16
`63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.
All copied tool bytes are checked again by the original reader.

First collect a new actual reference:

```sh
python3 -I -S -B tests/unified_owned_sgd_v1/collect.py \
  --torch-python /absolute/venv/bin/python --wheel /absolute/fixed-torch.whl \
  --output /absolute/new/reference
```

Keep the venv interpreter path without resolving its symlink. Then run the
entire unchanged gate with the actual selected source/ELF hashes:

```sh
python3 -I -S -B tests/unified_owned_sgd_image16_v1/run.py \
  --binary /absolute/native/heptatorch --reference /absolute/new/reference \
  --torch-python /absolute/venv/bin/python --wheel /absolute/fixed-torch.whl \
  --expected-source-sha FULL_SOURCE_SHA256 --expected-native-sha FULL_ELF_SHA256 \
  --output /absolute/new/native21
```

The denominator is exactly original indices 1–13,15,18,19 plus all five
trajectories of 64,64,64,64,32 updates. The final trajectory retains the full
300-public-prefix population and both original capacity-growth events. All
native cases run in fresh workers, followed serially by independent full pure
replay workers. The complete original numerical comparison then executes with
the fixed actual Torch wheel. All original error, state, Version, metadata,
raw Owner, lifetime and eight-table reclamation predicates remain intact.

The existing streaming implementation stores every structural record on disk;
each native/pure worker retains its 768 MiB address-space bound. Use a disk
location with enough space for full evidence. Neither individual four64-step
prefix success nor `PASS_CURRENT_NATIVE21_AND_COMPLETE_PURE_REPLAY` is the
final actual-Torch result. Only
`PASS_UNIFIED_OWNED_SGD16_AND_LONG5_ACTUAL_TORCH` after all 288 updates and all
original comparisons qualifies this limited F32 gate. No kind3 typed optimizer
or full original35/whole-PyTorch qualification is implied.

