# Checked native word I/O projection

This opt-in package replaces five HIA function bodies in the exact shared 933
image: `getr`, `getw`, `putw`, `so_uget`, and `so_uput`. Each fixed eight-byte
loop becomes eight ordered, individually checked `u8` accesses. The little-endian
assembly, address wrapping, tagged Owner address resolution, return values, and
the partial writes preceding an invalid access are preserved.

The 928 other complete function bodies, their order, Owner allocation and clone
transactions, view synchronization, numerical kernels, and validation predicates
remain byte-identical. This package does not change the canonical runtime or CI
timeouts.

## Why these helpers

The timed-out LeakyReLU observer uses one long-lived native process. Its
descriptor high-water mark grows throughout the 9,672 cases. Every tensor frame
still clones its complete Owner, and each successful command still runs the
complete `to_view_sync_requires` scan. Metadata requests therefore also execute
many word reads as the session grows.

The actual 933 `clone_state` machine code already uses `rep movsb`. Replacing
that copy with another HIA byte or word loop would not address the observed
code. The five helpers above, in contrast, retain their eight-iteration byte
loops in the actual native object. Unrolling removes repeated loop branches and
block-argument movement while preserving every memory access and bounds check.

## Current execution evidence

`evidence/native-20261209/manifest.json` binds the retained reports and compressed
native transports/Owner snapshots. The evidence has the following scope:

| Gate | Observed result |
| --- | --- |
| Complete source inverse | Exactly five changed bodies; all 933 original functions recovered byte for byte |
| Independent cold builds | Both candidate builds reproduce every object and the same native ELF |
| Native helper differential | 22,838 cases passed against the original compiled HIA helpers |
| Invalid helper ranges | Real native `SIGILL`, including identical partial writes in shared memory |
| Byte and address coverage | Lengths 0–65, every valid offset in that range, all eight alignments, all 256 byte values at each word position, wrapped and tagged addresses |
| Complete runtime differential | Entire bounded request and response streams are byte-identical |
| Complete Owner snapshots | Byte-identical at descriptor high-water marks 2, 256, 1,024, and 4,096; the largest retained Owner is 4,369,040 bytes |
| Actual allocation refusal | Metadata, logical-read, and typed-metadata requests all refuse with status 3 under real child `RLIMIT_AS`; complete Owner rollback and identical-request recovery pass |
| Full 9,672-case observer | Pending completion of both images and their full result comparison |
| Canonical/full PyTorch acceptance | Not credited |

The native helper benchmark alternates baseline and candidate order over four
trials, with one million actual HIA calls per trial. The median paired CPU-time
speedups are 2.89× for `getw`, 2.95× for `so_uget`, 2.81× for `getr`, 2.62× for
`putw`, and 2.79× for `so_uput`. Each native loop's returned aggregate is checked.
These are helper measurements, not a claimed full-observer speedup. The bounded
runtime timings show substantial shared-host variation and are retained without
turning them into an acceptance claim.

Both an earlier profiled full baseline and a subsequent unchanged, unprofiled
baseline were terminated by `SIGKILL` with process exit 137. Their causes were
not established; neither is a numerical failure or a completed baseline. The
second run's last 405-second monitor sample records Python RSS 382,796 KiB and
host available memory 1,212,984 KiB. Its actual monitor and final case marker are
retained; no full-observer success is inferred from the helper or bounded gates.

The five original bodies also match the admitted 1027 source
`43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4`
byte for byte. That read-only check is recorded separately and grants no 1027
execution credit. This projector currently admits only the exact shared 933
parent.

## Exact identities

- Original shared 933 source: `54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10`
- Candidate source: `b234c12cb2283b637555c2caeaf4f475636e9c7e4f19fe60bf5aa48568446b66`
- Candidate native ELF: `e92b02ab8a09db5c6e4d83d33bc7183c70c3053cc541765f131f507c0f4a28f5`

`original-words.hepta` retains the exact old bodies for the complete inverse.
`words.hepta` contains only the five replacements. `project.py` checks the whole
parent and candidate identities, signatures, definition order, and every
unrelated body.

## Reproduce

Use the fixed ABI3 compiler/linker admitted by `tools/current_runtime/build.py`.
Build into new directories; the scripts refuse to reuse an output directory.

```sh
python3 -I -S -B tools/current_runtime/owner_word_io/project.py \
  --parent-source /path/to/shared933/runtime.hepta \
  --output /path/to/word-projection

python3 -I -S -B tools/current_runtime/build.py \
  --manifest /path/to/word-projection/source/manifest.json \
  --source-root /path/to/word-projection/source \
  --compiler /path/to/stack-module-compiler \
  --linker /path/to/generator-session-linker \
  --output /path/to/word-native-1
```

Repeat the cold build into `word-native-2`, then run the helper differential and
the native benchmark:

```sh
python3 -I -S -B tools/current_runtime/owner_word_io/qualify_words.py \
  --parent-source /path/to/shared933/runtime.hepta \
  --candidate-source /path/to/word-native-1/runtime.hepta \
  --compiler /path/to/stack-module-compiler \
  --output /path/to/word-probes

python3 -I -S -B tools/current_runtime/owner_word_io/benchmark_words.py \
  --probe-output /path/to/word-probes \
  --compiler /path/to/stack-module-compiler

python3 -I -S -B tools/current_runtime/owner_word_io/qualify_micro.py \
  --baseline-build /path/to/shared933 \
  --candidate-build /path/to/word-native-1 \
  --output /path/to/word-runtime-differential
```

The helper probe uses the fixed compiler for both sets of actual HIA bodies.
The system `ld` builds small callable test libraries; it does not link the
production runtime. Python supplies the documented 16-byte HIA argument slots,
transports bytes, and checks results. Invalid accesses execute in child processes
with shared memory so the exact writes before their bounds trap remain visible.

Finally run the complete original observer with the pinned Torch environment:

```sh
env ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  /path/to/pinned-oracle/bin/python -I -B \
  tools/current_runtime/owner_word_io/leaky_replay.py \
  --repository /absolute/path/to/HeptaTorch \
  --parent-source /path/to/fixed858/aggregate.hepta \
  --build /path/to/word-native-1 \
  --second-build /path/to/word-native-2 \
  --predecessor-build /path/to/original927 \
  --install-report /path/to/pytorch-install.json \
  --output /path/to/word-complete9672
```

The replay executes the complete original observer bytes, supplying only its
existing source-admission callback. The inverse first restores the original 933
source; its complete inherited admission chain then runs. No case, request,
Torch criterion, ownership predicate, resource control, or timeout is removed.
The full baseline and candidate must both finish and their case rows, expected
bytes, protocols, ownership results, and controls must agree before this package
can close the complete-observer gate.
