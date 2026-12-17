# Normal Half clone gradient layout and initial Version

This source successor fixes two real differences in the ordinary low-rank
`clone` / `backward` path (public opcodes 18 and 57), for both Half and BFloat16:

1. A clone of a dense permutation keeps its forward layout, but its first retained
   gradient is a contiguous copy. The previous runtime copied the clone's forward
   strides to that retained gradient. For shape `[2, 3]` with strides `[1, 2]`,
   the retained gradient now has strides `[3, 1]` and the matching physical bytes.
2. A leaf with holes receives a contiguous gradient through a different copy path
   from a non-overlapping dense leaf. Its first gradient Version is 0. Runtime2833
   applied the dense-leaf copy bump to every leaf and returned Version 1. The bump
   is now conditional on the existing native `is_dense` predicate.

Both differences were observed against actual CPU Torch 2.15.0+cpu with build
commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The new normal108 reference
executed all eleven predicates from the complete original `pytorch_oracle.py`
in the same process. It is a new execution; it does not inherit the historical
desktop reference's full private-environment custody qualification.

## Source change

`compose.py --parent <exact2833 aggregate.hepta> --output <fresh directory>`
changes only `halfclone2806_empty_like` and `halfclone2806_accumulate`. It preserves
the original bodies under two unused aliases, checks the whole parent inverse,
all remaining 2,831 function bodies, call arities and the call DAG. No Tensor data
or gradient arithmetic executes in the Python composer.

The exact parent is 9,396,091 bytes with SHA256
`ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820`.
The successor has 2,835 functions, is 9,401,638 bytes and has SHA256
`12ec3417d71801273b51e27e98db4808d157c7ed2fe688c45496ac7cc60636a0`.
The actual cold native build has SHA256
`be382f54c2693c56c76ae890441283f66eb2be9561ad791eaa0b08274439fc2a`.

## Actual validation

- The four original failures (two layouts times two dtypes) pass after the fix.
- The unchanged normal108 comparison passed all 108 cases, all fourteen observed
  fields, TensorImpl/Storage alias relationships, 21,060 frames and 42,120 complete
  Owner endpoints. Every native child exited 0. These cases include rank zero,
  ranks one through four, empty dimensions, clone depths 0/1/3, retained gradients,
  four backwards, gradient clearing and old-gradient lifetime checks.
- The same 108 cases also pass on the combined2908 native image containing this
  donor and the independent rank-N leaf-layout lineage.

`tests/lowrank_half_clone_layout2835_v1/qualify108.py` runs a fresh reference with
`--mode reference --project <repo> --oracle-root <complete original oracle root>
--output <fresh reference>`, then runs the unchanged native one-case observer with
`--mode native --project <repo> --binary <actual image> --reference <reference>
--output <fresh native output>`. Run the native observer under `python -I -S -B`.

## Explicit remaining failures

The new `layout96.py` population additionally covers arbitrary singleton strides,
empty strides, overlapping expanded leaves, contiguous/transposed/hole seeds,
both dtypes and retained/non-retained chains. Runtime2835 completes every native
case and every Owner/lifetime check, but 48 cases have strict stride differences:
the existing dense leaf allocator normalizes arbitrary singleton/empty strides;
two of those cases also expose a repeated retained-sum singleton-stride difference.
All other fields match. These failures remain visible in the report and require
successors; this profile does not claim general layout closure.

The six-route diagnostic also preserves a separate cross-route blocker. A true
opcode211 view is rejected during construction by runtime2833. Combined2908
constructs the view successfully, but ordinary opcode18 clone still rejects it
with status 7. The rank-N view/clone route and the ordinary clone route require a
further integration change. This profile does not claim a full PyTorch rewrite.
