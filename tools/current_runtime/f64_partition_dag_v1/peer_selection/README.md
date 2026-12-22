# F64 logical selection and partition backward

This pinned source delta fixes logical select/narrow gradients, shared
split/chunk backward assembly and computed-parent release bookkeeping on the
complete peer R39 runtime. Numerical work runs in HIA; Python supplies geometry
and public handle cleanup.

The frozen standalone v4 image passed 234 observations in 33 native sessions and
the original 76 partition lifecycle observations in 34 native sessions. All 67
sessions finished with clean native audits and EOF. These 310 observations
qualify the bounded behavior below; they do not establish a full PyTorch rewrite.

| Artifact | SHA-256 |
| --- | --- |
| Peer parent runtime, 3889 functions | `73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586` |
| Parent manifest | `a5cd0036b31c97489f64bfdcb503442ab29800e65aee462901c20ff8b238651c` |
| Parent builder | `7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46` |
| V4 runtime, 3901 functions | `5b007474b1d6e0995de438889637d1543bc089f7d321abd4586dd4174adf4160` |
| V4 image | `9b02cd8e9289eaddabc15accbdbf89c288e7728ec9105b776280c1ec611c51d5` |

The oracle is the installed `torch==2.15.0+cpu` wheel with git identity
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. This is recorded separately from
the repository's pinned source-inventory commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`.

## Correctness failures addressed

An overlapping retained intermediate exposed incorrect gradients even when the
leaf gradient happened to match:

```python
x = tensor([1., 2., 3., 4., 5., 6.], dtype=float64, requires_grad=True)
q = (x * 2).as_strided((2, 2), (1, 1))
q.retain_grad()
q.narrow(1, 0, 1).sum().backward()
```

The old route returned `q.grad == [[1, .5], [.5, 0]]`; the oracle returns
`[[1, 0], [1, 0]]`. The new native operation scatters into logical parent
indices before that parent's own view backward handles overlapping Storage.

Independent narrow nodes for split/chunk also over-counted gradient Version
changes when two outputs fed one loss. A shared native group now copies disjoint
slices into one owned, zero-initialized gradient, then propagates once. The copy
preserves signed zero and avoids an extra arithmetic accumulation. Tensor_split
keeps independent narrows, matching its distinct oracle behavior.

Two release helpers now count supported binary-root graph and Storage holds
consistently. Public computed-parent handles can be released while views remain
live. Descriptor membership, generation, Storage, Version and lifetime checks
remain active. Existing peer zero-axis/reshape/broadcast-v2 arithmetic and the
generic as_strided graph 44 path remain intact.

## Protocol and admission

Standalone records are `(60134, 1, action, handle, dim, arg0, arg1, 0)`.

| Action | Meaning | arg0 | arg1 | Graph tag |
| --- | --- | --- | --- | --- |
| 1 | select | normalized index | 0 | 60131 |
| 2 | narrow | normalized start | length | 60132 |
| 3 | internal whole-input partition group | 0 | 0 | 60135 |

Canonical integration exposes **61134**, gated by `f64_selection_views`. Remap
only the wire wrapper, dispatch and reply opcode constants. Graph tags and the
frozen standalone 60134 evidence remain unchanged.

Admission is tracked F64, rank <=4, <=256 logical elements and the existing
complete <=16-node F64 DAG. Constructors reserve space for each added node;
group-plus-child needs two. Boundary tests admit 16 and reject 17. No-grad public
inputs keep their existing route; internal action 3 rejects them.

F64 descriptor 64 remains its owner. Field 176 stores axis. Field 184 stores a
selection start or the group's construction cursor. A group's effective logical
start is always 0. **Field 616 remains reserved audit scratch.**

Each child must be an exact narrow of the group, on its axis and at the current
cursor. Successful construction advances the cursor transactionally. Backward
requires the complete extent and scans all live descriptors for illegal left or
right references. Incomplete groups, foreign children and nonconsecutive regions
are rejected. Generic as_strided's gradient Version semantics remain unchanged.

## Source composition and inverse

`delta.json` pins 13 replaced and 12 added functions, placement, and two moved
unchanged bodies. `whole-function-delta.json` stores full before/after bytes.
`inverse-layout.json` records original runtime order and exact prologues for the
five affected original units. `verify_inverse.py` reconstructs 3889 functions and
verifies every byte of all 35 parent units without another full source copy.

The candidate has 36 units and preserves all 14 compiler/link/stack limits. Its
actual ELF census is 32592 external relocations, 96 fewer than the peer's 32688 and
below 32768. The local `f64selection_state_word_v1` is byte-identical to parent
`getw` after only renaming its function header, including the same
`object_address` call. The inverse verifier checks that equality independently.

### Joint integration

Graft the selection branch into the joint `command`; do not replace its newer
whole body. Preserve capability discovery, existing peer no-grad/resize/warning
commands and new SGD routes. None of the other 24 functions overlaps
`f64ad_audit_node`, SGD arithmetic or `classndlog3613_backward_*`.

The release fix in the parent directory is already included; apply it once.

| Release helper | Required original body SHA-256 |
| --- | --- |
| `typedclone2711_previous_tensor_row_release` | `810cd67c078045aa94ebdb86a78f2504eac11ad061fad6696bd517e6989ad0f0` |
| `ranknmmad3128_previous_tensor_row_release` | `2ef87774328dff352464531db00313d073ca114f08032d6ceb9c51595d3a6555` |

Reuse the exact local accessor alias in further localization. The two half
structure helpers move without body changes. `frontend/*.patch` are surgical
standalone references; preserve other merged frontend work and gate 61134 by the
canonical capability.

## Reproduction

Use the complete pinned peer parent and original toolchain. The build's source
root is the nested `tools/current_runtime/source`, not the outer basis directory.

```bash
python3 tools/current_runtime/f64_partition_dag_v1/peer_selection/apply.py \
  --parent /path/to/peer-parent --output /path/to/new-candidate
python3 -I -S -B /path/to/peer-parent/tools/current_runtime/build.py \
  --manifest /path/to/new-candidate/basis/tools/current_runtime/source/manifest.json \
  --source-root /path/to/new-candidate/basis/tools/current_runtime/source \
  --compiler /path/to/toolchain/stack-module-compiler \
  --linker /path/to/toolchain/stack-linker-session --output /path/to/new-cold
python3 tools/current_runtime/f64_partition_dag_v1/peer_selection/verify_inverse.py \
  --source-root /path/to/new-candidate/basis/tools/current_runtime/source \
  --output /path/to/inverse.json
python3 tests/f64_partition_dag_v1/run_selection.py \
  --binary /path/to/new-cold/heptatorch --bindings-path /path/to/frozen-client \
  --torch-path /path/to/pinned-wheel --output /path/to/new-results \
  --selection-opcode 60134
```

Use `--selection-opcode 61134` for the canonical joint image and matching client.
The evidence archive retains the exact standalone client and transport frames.

## Remaining limits and preserved failures

Untracked F64 reshape-alias backward seeds still hit an independent native
admission restriction. Passing explicit-seed fixtures construct the desired
shape directly; this does not close the reshape-seed gate. The original failures
are retained. Broader dtype/rank/element/DAG coverage remains unqualified.

Superseded v1 exceeded the fixed relocation limit. V2 corrected logical values
but still mismatched four split/chunk gradient Versions. V3 fixed those Versions
but stored the group cursor in 616, causing six audit failures. V4 uses 184 and
passes unmodified audits. Earlier failures remain recorded.
