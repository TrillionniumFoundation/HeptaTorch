# Genuine source/index views in gather, with mutation and ownership

This finite suite exercises gather on real source and index views after their
public parents are released, observes later fill_ mutations, and checks that
fresh outputs survive mutation and destruction of the inputs. The exact actual
execution status is in qualification.json. This suite changes no production
HIA source. The original 4,710-case ordinary gather suite remains frozen and
has its own fresh 1660 qualification.

The complete retained run passed actual fixed Torch collection, full reference
replay, native execution and complete physical replay. The same source freeze
was used throughout; no test or production code changed during the run. The
authoritative driver exited zero with complete durable logs and both EOFs.

## Fixed scenarios

There are 1,312 cases: 216 base geometries crossed with source-view, index-view
and both-view roles and two parent-release policies, plus 16 I64 cases where
source and indices share the very same real root. The shared cases cross four
layouts, two parent-release orders and two input-release orders.

The selected population covers F32/F64/F16/BF16/Bool/I64 sources, I64 indices,
scalar/rank 1/2/3/63/64 inputs, empty inputs, scalar/vector combinations,
contiguous/gapped/permuted layouts, broadcast zero strides and expanded indices.
It is a finite selected population, not an exhaustive enumeration of ranks,
geometries, values or API domains.

Every view input has a real root, a genuine intermediate view and a final
narrow/transpose/squeeze view. The final geometry exactly recovers an ordinary
fixed input recipe. Both public parents are released before the first gather;
the final view retains the real root privately.

| Operation or observation | Full population |
| --- | ---: |
| Input root constructions | 2,608 |
| Genuine intermediate/final view calls | 3,520 |
| Gather calls | 5,248 |
| fill_ calls | 7,872 |
| Explicit public releases | 11,376 |
| Native stale-public refusals and full rollback checks | 11,376 |
| Native children | 82 |
| Transaction frames, including initialization | 42,082 |
| Complete physical Owner observations | 53,376 |
| Tensor snapshots joined to actual Torch | 128,560 |
| Snapshot field checks | 1,414,160 |

Input population SHA:
cb2e98cdc6e2cc86394bf3cf8b703ea7d715be4cc12fa17e56f9c42395a8a80e.

Four outputs remain alive together. Gather observes the original inputs, two
different fills of the indices, then a source fill. Two additional input fills
occur while all old outputs remain alive. Both inputs are released; outputs
must remain unchanged. Finally, one output is filled and the other outputs'
bytes and Version values must remain unchanged before final reclamation.

The index mutations precede the constant source fill so a constant source cannot
conceal a stale-index read. The fixed model has 682 index-mutation-sensitive
cases and 820 source-mutation-sensitive cases. Empty and repeated-address cases
still verify versions, identity and lifetime when logical bytes do not change.

## Native and actual-reference checks

Each public and privately retained root snapshot is compared directly with the
corresponding actual Torch record: dtype, shape, strides, offset, numel, width,
storage extent, physical bytes, logical bytes, version and view status.
All public query metadata is checked. The frozen physical decoder verifies all
84 descriptor words and exact flattened root, Storage, Version and geometry
ownership. Fill_ may alter only destination bytes and one shared Version word
in the entire Owner. Structural operations may alter only the exact ownership
counts in each surviving pre-existing object.

Every released public handle is rejected immediately by the original shape-view
stale-public operation with status 1, without partial output or any committed
Owner change. Final inspection permits only permanent descriptor-page resources.

The actual Torch collector records Tensor and Storage identities, flattened
base objects and weak lifetime callbacks for roots, views, outputs and original
data buffers. The pure reference reader consumes every full phase, mutation
receipt and callback history. The native gate uses these actual observations,
alongside the Cartesian byte-address model.

## Reference custody and exact image

Sampling uses the independent half-oracle-private-v1 installation and its
existing single lock. The original unchanged verifier checks 12,567 immutable
wheel members (751,277,549 bytes), including their fixed modes, and 8,399 copied
Python/support files before and after collection while the same lock remains
held. All private files are ordinary, singly linked and independent of the old
shared installation. The lock itself is an additional installation file.

Fixed Torch is 2.15.0+cpu at commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; wheel SHA
0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3.
The actual import and libtorch_cpu mapping must come from that verified prefix,
with one CPU/inter-op thread and AVX2. The collector retains real argv/PID,
complete stdout/stderr, exit/EOF, observations, environment receipts, process
maps and every executed producer file.

- HIA source: 6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904
- Native image: a8c0a92dd6e472e925248fbfb247ede389af9886fc74dccd586bb27cc2403a3b
- Profile: c24404ba440e37ff574dbe69b6b27cd46728cd0efcb1b23e6904f2cdad052e55
- Functions / object files: 1,660 / 31.

The exact 1660 binder verifies the retained complete cold build. No ancestor
numerical qualification is inherited. All requests/responses, Owner bytes and
child exits/EOFs are retained. Final replay reconstructs every request using the
unchanged independent wire decoder and consumes every frame, Owner record and
compressed CAS block. The event semantic checker is shared with the native
controller; the independently executed fixed Torch run supplies the numerical
oracle. The replay is not a second independent numerical oracle.

This suite covers ordinary CPU sharing and lifetime behavior. It does not claim
autograd through gather/fill_, out variants, negative strides, invalid index or
shape domains, OOM behavior, accelerator execution, original35 completion or a
complete PyTorch rewrite.

## Reproduction and retained artifacts

The collector uses the exact private installation declared in common.py. Run
with assertions enabled and bytecode disabled, using fresh output paths:

~~~sh
python3 -I -S -B tests/rankn_gather_view_interop_v1/collect_reference.py \
  --output /ABS/FRESH/torch
python3 -I -S -B tests/rankn_gather_view_interop_v1/reader.py \
  --reference /ABS/FRESH/torch/reference --output /ABS/FRESH/reference-audit.json
python3 -I -S -B tests/rankn_gather_view_interop_v1/native.py \
  --binary /ABS/COLD/native/heptatorch --build-report /ABS/COLD/native/build.json \
  --reference /ABS/FRESH/torch/reference --output /ABS/FRESH/native
python3 -I -S -B tests/rankn_gather_view_interop_v1/replay.py \
  --execution /ABS/FRESH/native --build-report /ABS/COLD/native/build.json \
  --reference /ABS/FRESH/torch/reference --output /ABS/FRESH/replay.json
~~~

The reports directory contains unchanged compact execution/reference originals
and authoritative process status/streams. The qualification report records raw
locations and exact identities. Large frame and complete-Owner CAS evidence
remains in the durable work directory. Whole source-freeze and producer copies
are retained with both actual reference and native execution.
