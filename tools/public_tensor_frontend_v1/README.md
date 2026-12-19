# Finite public Tensor entry backed by main3777

This adds ordinary Python objects under `heptatorch.tensors`.
Creation, addition, metadata, logical reads and public-handle release use the
unchanged HIA image. Python frames the original protocol and converts Python
lists to and from wire values. It contains no tensor arithmetic backend.

The initial supported domain is CPU binary32, ranks zero through four, and
`requires_grad=False`. The complete Tensor/Python/C++ frontend remains open.
Canonical/default profiles and all global coverage counts remain unchanged.

## Use

The source installer adds seven files to a package already installed and admitted
by the original dtype installer. It preserves all four existing package files.
The source checkout keeps these new files beneath
`tools/public_tensor_frontend_v1/package/`, so publishing this layer does not
retrigger or alter the frozen dtype workflow.

```python
from heptatorch.tensors import Runtime, tensor

with Runtime("/absolute/path/to/main3777-build",
             dtype_runtime="/absolute/path/to/dtype/application/first") as runtime:
    a = tensor([[1.0, 2.0], [3.0, 4.0]])
    b = tensor([[4.0, 3.0], [2.0, 1.0]], dtype=runtime.dtypes.float32)
    c = a + b
    assert c.shape == (2, 2)
    assert c.tolist() == [[5.0, 5.0], [5.0, 5.0]]
    assert c.dtype is runtime.dtypes.float32
```

`build` is a complete original same-workspace build directory. It is
admitted by the unchanged original public CLI readback: all eight phase
reports, both 64-child runtime builds and every one of the 130 equal cold
products are required. A caller cannot supply a binary hash or choose an
unregistered image. This version fixes source 038670f5 and native image
8492f4f8 through the complete source-owned catalogue.

`dtype_runtime` selects one of the complete original dtype cold directories.
The existing `heptatorch.values.load_dtype` loader supplies its actual C-backed
namespace and HIA-produced dtype library. No second dtype table is created.
The original explicit `heptatorch.values.pickle_context` remains the
serialization mechanism; this layer installs no global Torch namespace or
custom pickle reducer.

## Process and lifetime

Each Runtime starts one persistent native process using the unchanged
`tools/owned_sessions/client.py` transport and
`tools/tensor_objects/protocol.py` framing. The current Owner entry really has
four arguments: read input, write output, owned state and read entropy.
The native startup supplies entropy; the Python wrapper does not manufacture an
Owner or simulate `step`.

Tensor objects strongly retain their Runtime across function returns. Their
weak finalizers only queue the exact public handle. The next safe request
boundary, explicit `collect()`, or Runtime closure sends public opcode 41.
An explicit Tensor close releases that object's public handle once. A Runtime
context releases every remaining public handle, then uses the original stdin
EOF/exit-zero/no-extra-output/no-stderr completion gate.

The dtype namespace has its original separate native lifetime. A held dtype
object may remain live after the Tensor Runtime closes. This is covered by the
new regression without changing the original library's ownership rules.

A Runtime must be constructed on the main thread. It serializes requests with a
lock and refuses use across fork. The convenience `tensor()` uses an explicit
ContextVar Runtime scope, including nested-scope restoration. This is not a
claim of complete framework concurrency compatibility.

An omitted journal creates a private standard temporary directory. Its path is
available as `runtime.journal` and is retained. Complete binary requests,
responses, original transport receipt, dtype traces, source/image custody and
public events are preserved. Failed initialization, transport and closure are
recorded. A failed close waits the original five seconds, then terminates only
that owned child if needed. No public success is inferred from cleanup.

## Request journals

Requests append one complete `STARTED` record and one complete terminal record to
`request-events.jsonl`. Each record is synchronized and independently read back;
its prefix digest and exact request ordinal preserve the complete order. The
journal writer keeps only counters and the current request. The unchanged Session
still retains its original wire records and in-memory rows.

While the Runtime is open, `runtime-state.json` reports its current counters and
the complete journal identity. `admission.json` stores the complete immutable
build and source admission once. On termination, all request records are read
independently and `runtime.json` contains the original complete final report,
including every `complete_request_events` field. The separate native reader joins
all appended events, the complete final report and every original wire frame.

A failed write is retained as a failed journal. A partial or unfinished log is
never reported as a successful complete native history. Journal cleanup errors
are attached to the original exception. These changes preserve the original
numerical, Owner, dtype and process-closure gates; their actual workflow result
is still required for this changed frontend.

Initialization and close retain the original exception when Session or dtype cleanup also raises. Each secondary cleanup failure is attached to the original exception before the complete failed checkpoint and journal close are attempted. A failed cleanup does not supply a successful native exit.

## Public protocol

| Operation | Original request |
| --- | --- |
| Create CPU F32 | Public 1 |
| Add two Tensors | Public 2, operation 1 |
| Shape, strides, count, Storage and Version | Public 13, mode 0 |
| dtype | Original native float32 namespace, fixed by the source-owned F32 operation domain |
| Logical binary32 read | Public 39 |
| Release one public handle | Public 41 |

The original one MiB request/response bodies, 120-second reads and five-second
close deadline remain. Reads use complete chunks of at most 131072 elements.
NativeError preserves the actual HIA error number. Unsupported host arguments
are rejected before sending a frame; there is no fallback arithmetic engine.

## Actual gate to run

The dedicated workflow retains the original dtype sequence and the original
main3777 controller in fixed separate checkouts. It performs fresh builds in
this job; historical image success is not relabelled as a new execution.
The same two freshly verified main3777 images then serve both public API sides.

The finite application has eight math fixtures per image: scalar, ranks 1–4,
two empty layouts and a 131073-element read-boundary case. It also exercises
all eleven explicit host rejections, nested Owners, safe queued GC release,
a real incompatible-shape HIA refusal, full committed Owner byte equality
across that refusal, function-return retention and independent dtype lifetime.
There are three native sessions per side and two isolated observer processes.
The unchanged upstream process owner keeps its 180-second qualification and
three-second cleanup limits and requires final kernel ECHILD.

The separate reader consumes every byte of both frame streams, reconstructs
every public token, checks each create/read/release and independently computes
the finite binary32 add oracle. It joins all ordinary Python observations,
complete native metadata, real error response, full before/after Owner bytes
and every original closure receipt. Test oracle arithmetic is confined to this
reader; no production calculation uses Python, NumPy or Torch.

All source, complete journals, actual process receipts and whole artifacts are
archived on success or failure. The existing original dtype comparisons remain
unchanged, including 30186 argument cases, 329 properties, 1252 controls and four
lifetime modes per cold build.

## Qualification boundary

This source package has not itself run Python or native code during hosted
preparation. A real workflow must first compile these Python sources and then
finish the complete native application and independent readback. The original
HIA image is unchanged; its prior qualification alone is not public Tensor
qualification.

The production image is used without a close-test hook. The regression records
the original EOF and exit-zero evidence, and binds the complete original Owner
source containing owner.drop. It does not claim an independent pre-exit mapping
probe. The own-child Owner snapshot is confined to the test observer; the
public API never reads process memory.

The initial API does not expose autograd, views, mutation, broadcasting
qualification, devices beyond CPU, other dtypes, or a complete Tensor wrapper.
Later layers require their own original protocol and behavior evidence.
