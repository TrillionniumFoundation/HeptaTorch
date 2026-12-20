# Shared Version and alias mutation regressions

These suites add lifecycle coverage beside the original 50 detached-leaf
cases. They do not change any original case, expectation, or native input.
Every tensor operation runs in an owned HIA native session. Python constructs
wire requests, compares fixed numerical oracles, and records evidence; it
does not compute a replacement tensor result. Neither Torch nor NumPy runs.

## Suites

`check_versions.py` contains 32 unchanged cases covering F32 and F64 scalar,
vector, transposed, offset-strided, and rank-5 layouts in both alias-mutation
directions. It checks shared Storage and Version identities, an actual typed
fill, one shared Version increment, stale Saved refusal with exact status 6,
preservation of preexisting gradient bindings and bytes, source-release
lifetime, clone isolation, and whole-frame rollback. F32 Module/Parameter/SGD
training and an F64 Parameter Saved case are independent controls. All F64
backward calls use explicit seeds, so these tests do not depend on F64 sum.

The typed fill wire formats are extracted from HIA source, not inferred from
an opcode number: inline tensors use opcode 100 with handle, raw typed word,
and `no_grad`; extended tensors use opcode 201 with version, action, handle,
raw typed word, and `no_grad`. The source-function fingerprints are recorded
in each 32-case report.

`check_alias_mutation.py` adds eight independent cases. Its three F32 cases
check rank 5 and rank 64 bound-gradient mutation, the grad-mode guard, and
compound Saved/Version rollback and recovery. Its five F64 cases check native
111 offset/transposed leaf views, released source lifetime, stored-gradient
preservation, root requires-grad synchronization across one or three views,
child release, flag-transaction rollback, and Saved validation on a root with
a retained view. This matrix is deliberately a desired-behavior regression
matrix: a refused operation remains a failed case.

## Recorded results

| Native image | Original 32 | Complete frame pairs, all 32 cases | Additional 8 | Complete frame pairs, all 8 cases |
| --- | ---: | ---: | ---: | ---: |
| F64 detach v1, `428b2f5b…` | 25 / 32 | 2,224 | — | — |
| Canonical handle v2, `e713f2d7…` | 26 / 32 | 2,271 | — | — |
| Rank-N leaf dispatch v3, `ad3685ab…` | 26 / 32 | 2,271 | 0 / 8 | 141 |
| Rank-bound-only v4, `913695d0…` | 26 / 32 | 2,271 | — | — |
| Final F32 fill v5b, `cc79cd62…` | **28 / 32** | **2,447** | **3 / 8** | **339** |

The four remaining original-matrix failures on v5b are F64 tracked transpose
construction, status 7, and F64 root reenable with a live offset-strided view,
status 5, each in both directions. The five remaining additional failures are
the F64 view/root cases. These results do not imply that the broader F64 view
or PyTorch rewrite goals are complete.

The v5 intermediate patch was rejected by the native compiler because it
reused block SSA parameter names. No linked v5 image was used for tests. Its
source and available compiler artifacts are preserved with the earlier
failed candidates. The earlier filesystem-full interruption is classified as
an infrastructure interruption, separately from semantic test failures.

## Frame and source accounting

For historical compatibility, `check_versions.py` reports `frames` for
successful cases only: the v5b report therefore contains 2,433. The separate
`versions-v5b.trace-readback.json` includes all 2,447 completed frame pairs,
including the four failed cases. Each pair is read back in full and compared
against its event hash and actual native response status.

An unexpected semantic refusal in the original 32-case runner exits its
session context with an exception. The transport then stops that subprocess
with exit code -15. Those failed sessions have complete completed-frame logs
but do not claim a clean EOF or a per-session `binary_after` hash. The outer
run still verifies unchanged complete native-image and source bytes. The
additional eight-case runner records semantic failures inside the session,
then closes it normally: all eight sessions have clean EOF and complete
before/after binary hashes on both recorded images.

The old runs used the 678-byte `__init__.py` with SHA-256
`a88f67d76a0b159a6ba8b9a01709c8eac9fc61d197173d6c60d71eec949961da`.
That exact executed source is archived with the tests and binding modules.
Later addition of the public `nn` export does not alter those historical
snapshots or their reported hashes. Each archive was opened after writing,
and every member was compared byte for byte with its input.

## Native transpose observations

The separate 16-route observation matrix has 417 complete clean frame pairs.
For the tested untracked F64 inputs, both opcode 159 and opcode 60014 return
actual aliases: Storage and Version IDs are shared, strides are transposed,
native writes propagate to the base, and explicit leaf-view backward works.
The word `copy` in older internal function names is insufficient to classify
that runtime behavior as a data copy. Opcode 111 also shares Storage and
Version, but reenabling its F64 view is refused on v3. All four tested F64
tracked-input routes are refused on v3; no host fallback is used.

## Run

The current binding, including `nn.py` and `optim.py`, is required. Supply the
matching native binary and full or projected runtime source used by its
candidate build. Output directories must not already exist.

```sh
python3 -I -S -B tests/f64_detach_leaf_v1/check_versions.py \
  --binary /path/to/heptatorch --sha256 IMAGE_SHA256 \
  --runtime-source /path/to/runtime.hepta --output /fresh/versions

python3 -I -S -B tests/f64_detach_leaf_v1/check_alias_mutation.py \
  --binary /path/to/heptatorch --sha256 IMAGE_SHA256 \
  --runtime-source /path/to/runtime.hepta --output /fresh/alias-mutation
```

`evidence_versions/` contains four archives and their full member manifests:
earlier candidate histories, the v5b original matrix, the v3/v5b additional
matrix, and the native transpose observations. The latest reports and full
original-matrix frame readback are also provided as plain JSON.
