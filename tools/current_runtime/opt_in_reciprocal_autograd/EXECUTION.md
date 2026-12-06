# Retained native reciprocal execution

The 2026-12-06 `final2` run completed three independent Torch observers on
one native HIA image. The result is a finite F32 CPU qualification, with
`canonical_credit: false` and `full_pytorch_rewrite_complete: false`.

## Bound implementation and builds

| Identity | Value |
| --- | --- |
| Native functions / compilation units | 870 / 16 |
| Complete native source SHA-256 | `bd21274015b3bcc872fa20f1619b5e49ecf79bcc609e400a9f1dcdced6cc6e95` |
| Native executable SHA-256 | `8f705967cbfee25c3f4703eafc2c2c8e78eeb136d406658b05f84fa0788e1a37` |
| Original fixed858 source SHA-256 | `6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd` |
| Original fixed858 executable SHA-256 | `efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4` |
| Evidence archive SHA-256 | `f36f636c2b6dcedd3bf6bda1357ffdc836fe89224a4de10641bf20c5fc8bd220` |

The two cold builds originated in `ci2/first` and `ci2/second`. Both build
reports state `objects_reused: false`; all sixteen object hashes, complete
source hashes and executable hashes agree. `final2` independently admitted
both existing build directories, retained their bytes, and freshly executed
the observers. Its receipt explicitly states `new_native_build_execution:
false` and `fresh_qualification_execution: true`. No build was claimed to
have executed again during that qualification.

The actual oracle was the locked official `torch 2.15.0+cpu` wheel at
revision `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 selected and
one thread. All eleven existing provenance predicates passed for each
observer. The original wheel installation report and observed oracle
receipts are retained with the execution.

## Executed matrices

| Observer | Executed checks | Native protocol frames |
| --- | --- | ---: |
| `qualify.py` | 390 differentiation fixtures; 906 seeded backwards; 324 ordered exceptional scalar pairs; 30 graph compositions | 11,023 |
| `strided.py` | 97 geometries with and without gradients, 194 cases total; 97 view backwards; 185 actual predecessor refusals and nine retained predecessor successes | 3,031 |
| `seed_layouts.py` | Sixteen incoming seed geometries; 48 seeded backwards, retained nonleaf gradients and accumulation controls | 1,027 |
| Total | 600 primary fixtures, 954 seeded backwards and 97 view backwards | 15,081 |

The exceptional-pair and graph counts describe subsets or controls within
the differentiation corpus; they are not added again to the primary fixture
count. Every successful transport has matching complete request and response
frame counts, the admitted executable hash, responses before input EOF and
a zero process exit. Actual Torch expected words are retained separately.

Saved-version controls allowed an input-only mutation after reciprocal
forward, because the derivative saves the result. Mutating the output or
both tensors caused status 6 with exact owner rollback. Retained backwards
remained valid until final graph release; another backward then returned
status 10. The original parent still returned status 5 for reciprocal
gradients, and stale handles returned status 1.

An actual process address-space limit caused allocation failure on attempt
four. Restoring the original unlimited limits allowed the same request to
produce five outputs and complete backward. The original and restored
resource limits, the failure, complete owner rollback and successful
recovery are recorded in the differentiation report.

## Failed attempts and lifecycle evidence

The archive retains development attempts `attempt1` through `attempt5`,
unsuccessful complete-driver attempts `ci1`, `ci2` and `final1`, and the
earlier successful `profiled1` differentiation run. An unsuccessful overall
driver receipt remains unsuccessful even when its two cold builds passed.
No old run was overwritten or combined into a fictional complete run.

The separate `native-long1` supplement executes 1,000 create, reciprocal,
backward and release cycles in one native process. Its sampled public tensor,
version, saved and hold counts return to zero. Descriptor backing pages grow
from one to sixteen as recorded by the inherited owner allocator; this
supplement does not claim constant total storage or complete lifetime-memory
parity. It also explicitly states that Torch was not executed, and makes no
additional PyTorch parity claim.

Some earlier observers ended with signal 9 during the subsequently
disconnected execution environment. Their partial streams and failure
records are preserved. The evidence does not establish one definitive cause
for all such terminations. The fresh `final2` observers completed after the
environment recovered.

## Assertion-preserving CLI controls

After sealing the successful execution, five CLI files received explicit
rejection of Python `-O` and `-OO`: `archive.py`, `verify_evidence.py`,
`qualify.py`, `seed_layouts.py` and `qualify_existing.py`. The last three
previously used an `assert` to reject optimized execution, which could itself
be removed by optimization.

The archived `executed-extension/` retains the exact pre-guard source bytes
used by the numerical execution. For each of the five files,
`post-execution-guard-controls.json` records both hashes and a complete inverse
comparison proving that the only code change is the explicit CLI guard (and
the required `sys` import for two files). No native kernel, source projection
or numerical fixture logic changed. The eight executable CLI entry
points were each actually invoked under `-O` and `-OO`: all sixteen controls
refused before accessing the deliberately missing inputs or creating output.
The documentation was then updated to describe these completed results.

The later continuation added multipart transport support to `archive.py`
and `verify_evidence.py`; that change is separate from the guard-only inverse
record above. The unchanged compressed stream was split into two ordered
parts, and the updated reader successfully verified all 1,249 members and
15,081 frames again. Reordered parts and an incorrect part hash were each
actually rejected. Both changed entry points also rejected `-O` and `-OO`
before opening deliberately missing inputs. The native kernels, projectors
and numerical observers were unchanged by this transport update.

## Readback and reproduction

The 15,055,952-byte archive contains 1,249 individually hashed members. It is
published as two ordered byte parts to fit the connector request limit;
`archive.json` binds each part and the unchanged complete compressed stream.
The reader verifies both layers before reading the archive. Its
readback verifier checked every member, both cold-build object sets, native
identities, all three observer reports and all 15,081 protocol frames:

```sh
python3 -I -S -B tools/current_runtime/opt_in_reciprocal_autograd/verify_evidence.py \
  tools/current_runtime/opt_in_reciprocal_autograd/evidence
```

This command verifies retained evidence; it does not execute a fresh native
or Torch qualification. For fresh cold builds and numerical execution, use
the `ci.py` invocation in [README.md](README.md). To admit existing matching
cold builds and run all three observers again, use `qualify_existing.py` with
the pinned prepared runtime, original cold-build directory, oracle Python,
installation report and a new output directory.

F64, Half and BFloat16 reciprocal differentiation, higher-order gradients,
out/in-place overloads and non-CPU devices remain outside this extension.
