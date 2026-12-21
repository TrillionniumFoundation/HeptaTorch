# Tensor.T / Tensor.mT and t() rank rejection

This is a one-file Python dispatch increment. Tensor.t(), functional t(), and functional transpose() already existed. The actual gaps were the two T/mT properties and t() raising ValueError instead of the upstream RuntimeError for rank greater than two. The functional wrappers remain byte-identical.

T calls the existing native permutation with all dimensions reversed. mT calls native transpose(-2,-1) for rank at least two, raises RuntimeError for rank one, and returns the same validated Tensor for a scalar. Three independent source-defined deprecated-use warnings are emitted once per imported client module, under a lock. No numerical calculation or storage emulation happens in Python.

## Fixed ordinary test result

The unchanged 84-case fixture covers no-AD F32/F64/C64/C128, ranks 0–4, empty, contiguous, transposed, gapped and overlapping layouts. It includes root/intermediate release, surviving-view reads and fills, shared Storage/Version observations, raw words, layouts, grad flags, object identity, cleanup, warning events, and ordinary rank rejections. There are 76 successful operations and 8 reference exceptions.

The original client has 8/84 exact semantic matches; 72 missing-property cases and four wrong exception-class cases remain as complete old failures. The candidate has 84/84 with 11,568 exact compared fields. Baseline 84 native sessions/1,656 frames and candidate 84 sessions/3,790 frames are clean, with all inputs physically unchanged. Original fixed Torch2.15.0+cpu reference job 1a29927caa4-d253-4235 ran once in 1.920428287 seconds under the shared nonblocking finite lock, which was released. Full reports, environment pins, source, SDK, stdout/stderr and all 95 remote originals are retained.

Warnings compare exact category and message after removing only the upstream C++ diagnostic location suffix. Complete original warning paths and lines remain diagnostic records. During portable wire replay, that path-dependent diagnostic field is explicitly rebound to the captured original; all semantic warning fields, all numeric/lifetime fields and every request/response byte are regenerated and compared. The public entry additionally validates every raw warning diagnostic against its semantic category/message. Exception classes are exact; full error messages are retained without requiring equality. Warning filters/callback concurrency beyond this finite ordinary population, arbitrary rank, sparse tensors, autograd, and full PyTorch behavior are not qualified here.

## Exact basis and integration

The complete 12 modules were independently matched byte for byte to ROOT main19db2e922b18d6f1f28c490cba2d2092f0a31d8f's axis110 live client. nn is 10e555684a36a5ecce5f4e31eff364c2745bffdaed9bfbf434caf9f3da36b263; _hooks is 65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4. The Tensor before is the axis implementation20f5cd78…; after is4d74a37455630105fee3913192a70b024c740eb0b3f731fb5b9649e9f6cb5abd (51,082 bytes). All other11 modules and all preexisting Tensor definitions except the documented t() rejection are unchanged. The byte inverse and all other AST inverse are executable. Preserve independent future reduction/nn/hooks increments: integrate only T, mT, the t() rank rejection, warnings import and the named warning helper/state.

Native ba739c958c5e2faae2de5e173d5c818ced17aadefdfe0ec438362b009dc5ca36 is reused exactly. The first native attempt stopped before process creation because an old rootfs product path had disappeared. Its exit1/1,144-byte stderr/empty partial directory are preserved. Four exact products were restored from the fully published axis archive under a new physical identity; the successful captures use that explicit identity. There was no new compilation and no runtime/HIA/limit/default change.

## One offline public entry

```sh
python3 -I -S -B verify.py --output /absolute/new/output
```

The output directory must not exist. This verifies all public bytes/modes, decodes the complete single-EOF CRC64 archive, restores1,582 originals/36,326,714 bytes under fresh identities, checks historical terminals and transport, reruns the unchanged Python materializer, and replays both full84 populations with the original observer/encoder/parser. Original and candidate semantic comparison reports must reproduce byte-for-byte, including the old8/84 FAIL. The wire reader forbids creation of native processes. The entry launches only local Python, with no Torch, native, compiler or network activity.

All old failures and prior source records remain immutable. An initial source-audit sentence guessed a prepared.json escaping issue; actual full-byte parsing disproved it and equals authoritative stdout. The old note is preserved, with the exact correction and proof in source-audit-correction.json; no fixture, source execution or comparison expectation changed.

## Upstream and qualification

The full pinned d0f2af8b66b20da4baa50644c0cd3f887a2eae2e TensorShape.cpp/native_functions.yaml, LICENSE and complete Git SDK are in the archive. Their readback index and license are exposed alongside this file. The relevant t/numpy_T/_adjoint/mT implementations were read before the fixed reference was captured. source33/original35/full-AD/default qualification stays false. This is a publication-only namespace; ROOT remains the sole main-ref writer.
