# Native F16/BF16 strided views

This extension admits command 111 directly for F16 and BF16. Native HIA
constructs a view of the existing storage, retains its ultimate root, and
shares the original Storage and Version objects. Rank-zero through rank-four
views use the existing checked offset, shape, stride, capacity and alias
machinery. Positive and zero strides, overlapping views, transposes, gapped
layouts, nonzero offsets and empty layouts are admitted within the runtime's
existing resource bounds.

For an empty Half view, offsets through signed 64-bit maximum are represented
without allocating the unused span. Element offsets through `2**62 - 1` use
ordinary two-byte offsets; larger offsets retain the element offset under the
existing high-bit tag. The new liveness checker verifies dtype, empty shape,
alignment or tagged form, descriptor state, actual Storage/Version handles,
data pointer, slot identity and reserved fields. Existing F32 and F64 empty
offset rules retain their original checks.

`project.py` composes the existing empty-F32 projection with four exact native
function replacements and two new liveness helpers. It verifies pinned
dependencies and a complete source inverse. The standalone candidate has
863 functions in 16 translation units. Independent additions can use
`apply_extension()` after the empty-view projection when every dependency
still matches.

## Execution status

The complete standalone coordinator has executed successfully with
**SCOPED_PASS: 1,843 cases, 38,443 wire frames, 34 controls and two actual
allocation refusal/recovery pairs**. Its two cold builds reproduce all 16
objects and the same ELF. All eleven independent Torch provenance checks
pass, and all 81 retained F32 backward cases pass.

The candidate source SHA-256 is
`d17f519bbaea8a6da2a54b73d0aacb22b7bcfdea565a4e153a20d3736e3f343e`;
its ELF SHA-256 is
`2160cc76f6bf04146c54958a648337fe07dc7a108658c6de3fc205f2b5e61dca`.
The [evidence index](evidence/index.json), [complete coordinator receipt](evidence/ci.json)
and [independent qualification](evidence/report.json) retain the actual result.
The complete [raw archive parts](evidence/index.json) contains 319 files,
93,649,986 expanded bytes and 18,692,859 compressed bytes, including actual
native/oracle streams, exact Torch expected bytes, both cold builds, parent
source/image, native tools and the executed module. Every member was read
back and checked for length, mode and SHA-256. Run
`python3 -I -S -B tools/current_runtime/opt_in_half_strided_view/evidence/verify_archive.py`
to repeat that physical readback. The executed-module README in the archive
is the original pre-qualification status text; the execution receipts record
the completed result.

## Independent qualification

The full observer keeps the fixed858 predecessor running beside the new
candidate. All 1,600 Half view requests must still be refused by that old
image and must have actual Torch numerical, layout and ownership successors
on the candidate. The remaining 243 F32/F64 cases retain view and backward
checks, including 81 F32 gradient cases. Four exhaustive cases use every one
of the 65,536 Half encodings in contiguous and transposed layouts for each
dtype. No expected result is derived from the candidate.

Each case checks raw Storage bytes, logical readback, dtype, shape, strides,
offset, shared Version identity, unchanged input, failed-frame rollback,
view survival after root release, nested view construction and complete
release. Thirty-four controls include invalid geometry and two actual
write-through-alias checks with Version propagation and transactional
rollback. Two additional controls require an actual OS allocation refusal
under `RLIMIT_AS` followed by successful execution of the identical request
after restoring the original limit.

```sh
python3 -I -S -B tools/current_runtime/opt_in_half_strided_view/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-half-view-run
```

The coordinator requires two identical cold builds, all 1,843 cases, all
controls, both allocation recoveries, actual native and oracle execution,
complete streams and unchanged input bytes. `--first-n` on the observer is
only a diagnostic and cannot produce a complete passing report.

The earlier whole-root dense Half-view prerequisites and their observations
remain preserved. This module is separate from the common integrated image:
its old Half-view refusal controls need explicit retained-request successors
before integrated adoption. Half autograd, negative strides, ranks beyond
four and complete PyTorch API coverage remain separate implementation work.
