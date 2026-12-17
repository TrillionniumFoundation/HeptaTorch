# Zero axes followed by positive-stride overlap

This increment targets a legal typed view that broadcasts along one or more
axes and also maps distinct remaining coordinates to the same storage
element. The frozen 2841 runtime creates these views and their clones but
rejects backward with status 2.

Four actual fixed-Torch / native cases established the gap. They use Half
and BFloat16 with either shape [3,2,2], strides [0,1,1], or shape
[3,3,2,2], strides [0,0,1,1]. Canonical base storage is padded to 12 or 36
elements so the logical view count does not introduce a separate capacity
restriction. The reference gradients start with [3,6,3] or [9,18,9],
respectively. Every positive creation/clone/retain prefix succeeds, and
all four rejection paths preserve the complete Owner bytes and release
all eight ownership tables.

## Production change

The only changed existing function is tvjp216_tensor. A new selector
requires at least one expanded zero-stride axis and a remaining layout
that fails the existing reduced non-overlap predicate. It retains the
same typed descriptor, rank, source-parent, shape, storage, version,
count and span admission conditions. Every unselected input goes to the
complete original public body preserved as an alias.

The new path uses the existing multizero2831_stages unchanged. Each zero
axis is reduced in reverse original dimension order, and every stage is
stored in its original two-byte dtype. It then visits the reduced logical
coordinates in C order and accumulates repeated destinations.

The accumulation reuses the complete existing
rankn_as_strided_vjp_overlap_add function. That function performs the
index_add_ alpha-one product, a dtype conversion, and a dtype-rounded
addition with the established Half/BFloat16 NaN operand rules. No sum or
addition numerical kernel is modified in this increment.

The added scatter is a reversible derivation of the complete original
multizero2831_scatter. Its checked source and destination offsets, full
iteration count and write checks remain in place. The change carries the
admitted dtype through the loop, reads the previous destination word,
calls the original overlap add, and stores the resulting word.

Seven functions are added: six derived helpers and the complete old
public-body alias. The parent has 2841 functions and the candidate has
2848. Parent byte SHA256 is
eefc98e9d91675263e9a93cf74a26a0fca84145736d99ef71dc9a2230914470d.

## Actual source admission

Source reconstruction has passed with 9,301,375 bytes and SHA256
972e4d17a63bf0b888d819afd1291e4170ce0a15d4292892a3883a7d8e4f823a.
The admission checks the entire parent inverse, every unchanged original
function and every non-function byte; all 2848 SSA/block structures;
acyclic call graphs; and 89 internal calls in the changed and added
functions.

The original unpublished marker2 allocation and finish_command collection
remain unchanged. The source retains rank <= 64, positive count <= 262144,
the original intermediate allocation and geometry limits, original
transaction retry/failure behavior, and all original cleanup paths.

These are source checks. The first desktop cold-build launch received an
MCP timeout before its authoritative job identity or terminal was
returned. That request remains associated with its original stable key;
it has not been reissued under another key. No native qualification is
inferred from source admission.

## Exact reference implementation

The reference follows pytorch/pytorch commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e:

- torch/csrc/autograd/FunctionsManual.cpp, Git blob
  94f18a437f6e0edf57d44872d46c011b2b1b6853, reduces zero strides before
  using index_add_ for remaining overlapping output geometry.
- aten/src/ATen/native/TensorAdvancedIndexing.cpp, Git blob
  a011d35bd5290dd74ab850bda0a1d63c0a8e8489, implements the one-dimensional
  index_add_ loop used by the storage accumulator.

The mathematical and ownership assertions in the original diagnostic
observer are unchanged. Broader dtype, geometry, special-value and
lifecycle qualification belongs to subsequent actual native results.
