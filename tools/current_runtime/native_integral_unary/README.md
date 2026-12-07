# Native Bool and I64 reciprocal

Command `3`, operation `17`, now accepts the existing Bool and I64 tensor
representations. The result has dtype F32, matching the pinned Torch 2.15.0 CPU
reference with its default floating dtype set to F32. This runtime does not yet
implement global default-dtype switching; other default floating dtypes remain
outside this scope. The application performs promotion, allocation, layout selection,
element traversal, reciprocal arithmetic and ownership management in HIA.
Python and Torch are independent build and qualification hosts.

The extension preserves every function in the 898-function shared Half-view
runtime. It renames the old public `unary` entry and adds one guarded dispatcher,
one tensor kernel and one word kernel: the composed image has **901 functions
and 17 freshly compiled native objects**. Other public unary requests reach the
complete old dispatcher unchanged. The full-source inverse recovers every
parent byte; source admission pins the exact parent and all reused native
dependencies.

## Promotion and layout

I64 inputs first undergo round-to-nearest-even conversion to F32 using the
existing integer implementation `integer_i64_to_f32`. The reciprocal is then
computed with the existing integer `divf` implementation. This ordering matters
above `2^24`: the input is rounded before taking its reciprocal. Zero produces
positive infinity; negative integers produce negative reciprocals. Bool inputs
produce positive infinity for false and one for true.

The output implements the layout of the promoted temporary followed by the
ordinary unary result. The existing `dist_dense_layout` determines the compact
conversion order. Contiguous and channels-last results receive their canonical
output strides, while the remaining dense permutations retain their order.
No temporary tensor or host numerical array is inserted into native execution.
Rank zero through four, positive offsets, gaps, transposes, overlap, zero
strides, singleton axes and empty shapes are exercised. Outputs own fresh
Storage and Version objects and remain valid after every input handle is
released.

Two existing constructor boundaries remain explicit. The current I64 view
constructor rejects the tested empty view at element offset `2^30` with status
3 before the reciprocal can run. Bool constructors reject noncanonical storage
bytes outside `{0,1}` with status 7. Qualification executes both refusals on
the actual predecessor and successor and does not count them as successful
reciprocal cases.

## Executed qualification

The complete standalone run passed **256 successful cases / 107,103 elements**:
114 Bool cases and 142 I64 cases. Each of those exact requests is also executed
on the actual 898 predecessor and must retain its original status 7 refusal.
The successful cases include every signed 16-bit input, 32,768 seeded arbitrary
I64 values, every relevant I64-to-F32 conversion exponent with rounding ties
and neighbors, I64 endpoints, `2^24` boundaries, vector and scalar tails, all
rank-four permutations, gapped and overlapping layouts and zero-stride views.

Every output is compared bit for bit with the actual Torch result in both
logical and physical storage order. A separate Python-integer reference rounds
the original integer by exact quotient/remainder arithmetic, then rounds its
reciprocal from an exact rational. It uses no host floating-point calculation,
no Torch conversion and no stored numerical answer table. All 107,103
successful elements agree with both independent references.

The same run passed all eleven original oracle-provenance checks, 23 rejected
source mutations, input immutability and fresh ownership checks, two shared
input mutation controls, successful-prefix allocation and mutation rollback,
same-frame integral-reciprocal to F32-reciprocal chains, stale handles and all
four pre-existing floating reciprocal routes (F32/F64/F16/BF16). Two actual
address-space limits caused allocation failure, on attempts six and four;
the full Owner remained unchanged, and the identical request succeeded after
restoring each original limit. All 39 native processes finished with successful
transport receipts, covering **5,314 protocol frames** and empty terminal
tensor/gradient owners.

Two cold builds reproduce all seventeen object identities and the executable:

| Item | SHA-256 |
| --- | --- |
| Complete 898 parent source | `bfee021ec49bd3032845f04cf5d89176160e9c7b38904bb9520b1b2fbaedbc23` |
| Complete 901 source | `8bea17369b7433161f8fbca2f306a5c1c5e0077a34332756c9f48e43d89b6d40` |
| Native executable | `a740efb2cc11804a1faa0fe7a57f2ce2f0a0589598411dc4658ac529850c035f` |
| Complete qualification report | `a1b78197ac8e22a9afe79b88f786e136048187c559058c57fd5cf45f60364b9e` |

The retained execution receipt and compressed original run contain the exact
sources, both cold builds, the complete actual 898 predecessor build, fixed
compiler and linker, the installation report, actual reference words, native
request/response streams, process receipts and resource-limit observations.

```sh
python3 -I -S -B tools/current_runtime/native_integral_unary/ci.py \
  --parent-build /absolute/path/to/native-view898-build \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/integral-reciprocal-run
```

`project.apply_extension` supports a separately verified common source when its
pinned dependencies match. `qualify.qualify(args, source_admission=...)` permits
an exact whole-source admission callback for such integration; its standalone
inventory still explicitly requires 901 functions and 17 objects. A larger
joint image therefore needs an explicit, inverse-checked inventory adaptation
and fresh execution of this complete observer.

This evidence establishes the stated bounded native CPU reciprocal behavior.
It does not establish completion of the full PyTorch declaration, all integer
dtypes, an `out=` API, in-place operations, accelerators, a public Python frontend
or any complete system contract. The whole-project acceptance counters remain
unchanged.
