# Native chained AsStrided graph endpoint

This package derives a separate HIA image from the exact 2,398-function parent.
It adds opcode 60016 and eleven native functions. The complete parent source is
recoverable byte for byte; every original function except descriptor admission
and the top-level dispatcher keeps its original body. Those two original bodies
remain under exact aliases.

The original opcode 60015 keeps its direct-leaf constructor and backward
predicates, including its explicit refusal to construct a child from an AD view.
Existing numerical or ownership qualifications are not transferred to a new
image. Separate execution reports identify the source, ELF, actual population,
complete raw replay and any remaining differences.

## Bounded mathematical scope

The new entry accepts F32 CPU tensors of rank 5 through 64. A graph begins at a
contiguous leaf with at most 256 logical elements. Every intermediate input must
be contiguous and contain at most 256 logical elements. The output may have any
valid nonnegative strides, including positive overlap or zero strides, with at
most 4,096 logical elements. Empty inputs, empty outputs, different ranks,
nonzero storage offsets and noncanonical singleton strides retain their complete
geometry. At most eight view edges may precede the root leaf.

Backward applies the existing native AsStrided VJP separately at every immediate
graph edge. Each contribution is read through the intermediate input's logical
geometry before the next edge. Consequently, output locations outside an
intermediate logical span do not reach the root gradient. The final leaf binding
uses the parent's native gradient layout contract, compact clone decision,
accumulation and Version behavior. Python computes no Tensor values or gradients.

The actual fixed 1,032-case population has 2,316 view constructions and 4,128
backward calls. It covers all sixty ranks, cross-rank chains, depths 2/3/4/8,
transposed outputs, zero strides, positive output overlap, locations outside an
intermediate logical span, empty outputs and empty intermediates. Its reference
sources were frozen before actual PyTorch execution or native comparison.

Overlapping or noncontiguous intermediate inputs, retained nonleaf gradients,
higher-order graphs, rank 0 through 4, other dtypes, general mixed-operation
graphs and unrestricted graph depth remain outside this bounded entry. Incoming
graph references are checked separately from true-root view ownership. Every
intermediate .grad remains absent when retain_grad was not requested.

## Wire contract

Each command consists of eight little-endian unsigned 64-bit words:

    (60016, 1, action, handle, argument4, argument5, 0, 0)

| Action | Meaning | argument4 | argument5 |
|---|---|---|---|
| 1 | Construct a new differentiable AsStrided view | Geometry payload offset | Complete payload byte length |
| 2 | Run graph backward with an explicit seed | Seed handle | retain_graph: 0 or 1 |
| 3 | Get and retain the root leaf's actual bound gradient | 0 | 0 |
| 4 | Clear the root leaf's gradient binding | 0 | 0 |
| 5 | Read complete rank-N public metadata | 0 | 0 |
| 6 | Read all logical value bytes | 0 | 0 |
| 7 | Release one public reference | 0 | 0 |

The geometry payload is the existing complete rank-N geometry:

    (dtype, rank, storage_offset, storage_elements, shape[rank], strides[rank])

The constructor binds the source's existing Storage and shared Version counter.
It returns a fresh canonical Tensor handle. The true base is always the root
leaf; the autograd parent is the immediately preceding view.

The existing complete HTORSP03 response and status conventions are retained.
Malformed headers are checked before handles. Failed commands retain full-frame
rollback. Backward requires a finite, contiguous, no-AD F32 seed of the exact
output shape. create_graph and nonleaf gradient retention are not encoded.

## Reproducible source and native build

emit.py checks the exact 2,398-function aggregate, the unchanged original HIA
emitter primitives, an unused opcode 60016 and every complete native function
specialization. It emits literal HIA source and an emission record.

    compose.py --parent PARENT2398 --output FRESH_DIRECTORY

The composer reruns emission, requires literal equality with kernels.hepta and
emission.json, validates every new function, resolves all native callees, checks
unchanged external dependencies and reconstructs the full parent source.

    build.py --compiler COMPILER --linker-image16 IMAGE16 --parent PARENT2398 --output FRESH_DIRECTORY

The builder performs independent cold compilation and linking twice through the
original complete paired build sequence. Omitting --parent rebuilds the fixed
parent ancestry and also requires --linker LINKER32.

    recheck.py --build-report BUILD_REPORT --source-sha256 SOURCE_SHA --native-sha256 ELF_SHA --output FRESH_REPORT

The reader reads every bound original source, process stream and product, and
redoes the full source inverse. Provided-parent and reconstructed-parent
histories are explicit distinct modes.

A build, source inverse or host-side emission does not establish numerical
parity. Only an actual new image execution against the unchanged actual PyTorch
rows, followed by complete original raw readback, can establish the reported
population's qualification.
