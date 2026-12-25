# Main F32 + current86 + AdamW public SOURCE

This independent producer extends the exact published 4393 source and merged
public client. It uses the fixed main AdamW capsule's seven complete function
replacements, one new shared forward helper, and 934-byte optimizer append.
The previous source and client producers remain unchanged.

## Complete result

| Property | Parent | Candidate |
| --- | ---: | ---: |
| Runtime functions | 4393 | 4394 |
| Runtime blocks | 44939 | 44920 |
| Runtime instructions | 209423 | 209319 |
| Source modules | 64 | 64 |
| Source external calls | 24362 | 24330 |
| Aggregate bytes | 15393990 | 15390990 |
| Public optim.py bytes | 38177 | 39111 |

Aggregate Git identity: 6a599bb466f83a9aba895d4585aa7ba18c2bfa28.
SHA256: edb9eb7c2a8bf2d500ebc3eb2b3ef46687d23c6181d3d00550568b61a654709d.
It is derived from the complete fixed parent, without an unverified large-blob
fetch. Four source82 files change: aggregate, manifest, unit19 and
silu_inplace_f32_forward_v1. The other 78 files are byte-identical. Both new
units exactly equal the published root seed. All 4393 prior function ABIs and
owners, 4386 complete bodies, all nine current86 repairs, 62 other units and
all original dependency edges remain. SiLU has 256 signatures; unit19 has 216.
All 14 original builder limits are unchanged.

The six F32 forward functions use original TRANSFORM.py. The complete effect
proof is regenerated and compared by bytes. The reduce change uses its
original complete block delta, helpers, callers and typed_whole SSA/CFG/
dominator check. The original finite scope is operation 7, valid dense F32,
rank at most 4, count below 8, and the original lane/level/width/final-zero rules.
This is the capsule's reduction change, not a claim that every previous
floating-point reduction result is unchanged.

## Public client

The parent is the complete fa708a/2f50 merged client14 producer. Its complete
reader runs first. optim.py is exactly the original 38177-byte SGD/Adam module
followed by the 934-byte AdamW append. All 13 other files remain byte-identical.
AdamW inherits Adam, sets decoupled_weight_decay=True, and preserves that flag
after loading state. The public addition is heptatorch.optim.AdamW.

The producer compiles/imports all 14 files under the parent's isolated SOURCE
namespace, verifies the original nn.functional alias, public entries and
Tensor identity hash, and checks the sole new optimizer export/two methods.
No Tensor numerical operation runs.

The historical source82/client/ subtree remains part of the fixed source82
domain. The actual merged public package is client14/heptatorch/. These
domains are not interchangeable.

## Executable producer and stopped reader

Use actual CPython 3.12 with -I -S -B. The three inputs are the original physical
recovery output, original 4393 source output, and original merged-client output.
Their complete readers keep their original identity gates.

```text
python3.12 -I -S -B continuation/main_f32_current86_adamw_v1/apply_source.py \
  --mode run --repository /absolute/repository \
  --input /absolute/repository/continuation/main_f32_current86_adamw_v1/input.json \
  --input-sha256 557beea55a8953c33fa3f22d172ec5eadcc85c257c0d7cf057230742b34491af \
  --recovery-output /absolute/original-recovery-output \
  --source-output /absolute/original4393-source-output \
  --client-output /absolute/original-merged-client-output \
  --output /absolute/fresh-adamw-output
```

After the producer stops, use the same command with --mode read. Output is
exactly source82 + client14 + REPORT.json, 97 files. Reading repeats the full
calculation and requires complete JSON value and exact report-byte equality.

bind(repository,input_path,input_sha256) returns six values:
root,C,R,client_binding,I,input_fact. client_binding is the original C.bind
seven-slot return. run_source/read_source accept those six values followed by
recovery_output,source_output,client_output,output: ten arguments. Successful
read status: PASS_COMPLETE_STOPPED_ADAMW_PUBLIC_SOURCE_READBACK.

Original B.check_sources runs against both complete physical source trees.
Original T.transform_shared and J.typed_whole execute on complete inputs.
Original 4375 sources/parent/cold acceptance and native products do not qualify
this 4394 candidate.

## Evidence and boundaries

The authored hosted review whole-reads 310 immutable files, 69,511,712 bytes,
reconstructs source/client trees and passes 43,917 predicates. Prior 708 parent
and independent 9337 source results are read as complete sealed evidence and
explicitly not reexecuted in this review. Production still executes every
original parent gate.

Replay: review_entry.js; API runMainF32Current86AdamWEntry(IO,H). The entire
result must reproduce the sealed finding byte-for-byte. READY includes the
three independent source-peer pins and the bounded wrapper-interface peer.

No new CPython/compiler/linker/native/Torch execution is claimed. No numerical
or compatibility qualification transfers from main 4375, current86, the F64 run
or parent SOURCE. 64 source modules do not establish that the image fits the
original 16 MiB limit. This candidate is separate from main v6/v7 capacity
families. Future cold/public validation must bind this exact source/client.
No refs, old logs or Actions artifacts are touched.
