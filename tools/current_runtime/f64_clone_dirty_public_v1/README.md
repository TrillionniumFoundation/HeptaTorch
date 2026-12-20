# Public F64 clone-parent and Version-dirty view build

This entry reconstructs the combined NG runtime from the fixed completed
3924-function basis. The seven source stages compose scan/view lifecycle,
permutation views, binary view gradients, bounded strided views, view matmul,
dense clone parents, and Version-dirty owning-leaf view rebasing.
All tensor arithmetic and reverse propagation execute in HIA. The Python
drivers supervise the original tools and check independent finite expectations.

## Rebuild and reproduce

From a checkout containing the pinned inputs:

```sh
make -f Makefile \
  -f tools/current_runtime/f64_clone_dirty_public_v1/Makefile.inc \
  native-f64-clone-dirty-reproduce \
  HT_F64_CLONE_DIRTY_BASIS=/absolute/path/to/completed/native-first \
  HT_F64_CLONE_DIRTY_AGGREGATE=/absolute/path/to/3924/aggregate.hepta \
  HT_F64_CLONE_DIRTY_OUTPUT=/absolute/path/to/new-output \
  HT_F64_CLONE_DIRTY_PYTHON=python3 \
  HT_F64_CLONE_DIRTY_WORKERS=4
```

Use a fresh output directory. `native-f64-clone-dirty-build` performs the
source stages, two cold builds and pair readback without numerical matrices.
The standalone include selects this candidate. N, M, D and default3844 retain
their separate profiles and behavior; the root Makefile is unchanged.

The profile pins 242 repository files: 207 inherited N inputs, 22 complete NG
source/checker files, the dirty-view checker and frozen matrix, six unchanged
auxiliary lifecycle/control files, and five entry files. The six auxiliary
files are exact copies of the sources used by the published original 535-case
run. Every assertion is preserved. The source manifest and dirty-view files
were read from immutable Git objects at source reference `cf54502`.
The N parent profile and all twelve reversible entry edits are retained.

The 69 fixed basis materials, including all 31 source units, 31 object
identities, both original tools and the full aggregate, are archived.
All fourteen compiler, linker and stack limits remain unchanged. Source and
numerical phases retain 1200-second budgets. Each native phase retains its
1200-second total, 120-second per-tool and 60-second outer cleanup budget.
The unchanged whole-command controller retains its 4980-second budget.

## Complete source composition

The final stage replaces the eight complete dispatch/inspection bodies
published in the NG delta and appends its one helper. The helper explicitly
checks the complete original owning-leaf predicate before the source lookup
expanded by N. Whole-function and whole-source inverses return the exact
admitted N source. The unchanged `dtype_backward_admit` body is relocated
as declared in the source delta. There are still 31 admitted units.

A first lazy rebase requires an unrecorded flag-1 F64 view of a dense owning
tracked leaf, a strictly older Version snapshot, rank at most four, no more
than 256 elements and complete address membership. Ordinary tracked views
through dense clone chains retain the N behavior. Independent flag-3 view
leaves and unmutated empty-edge arithmetic remain outside this increment.

## New actual public execution

The public entry completed in **299.748538344 seconds**, with exit 0, zero
stderr, all **22 phases** successful and **535 / 535 cases** passing.
Two new cold builds each compiled all 31 units and linked a new image,
using 64 original tool processes and no reused objects. Pair readback compared
31 objects, the native image and both pinned tool copies: **34 / 34** exact
byte and mode matches. It also independently rebuilt both full link requests.

| Matrix | Actual result |
| --- | ---: |
| Existing integration cases | 260 / 260 |
| Existing F64 lifecycle cases | 52 / 52 |
| Strided | 16 / 16 |
| Permutation | 8 / 8 |
| Binary permutation | 9 / 9 |
| View matmul | 18 / 18 |
| Clone-parent views | 36 / 36 |
| Clone-parent matmul | 36 / 36 |
| Version-dirty owning-leaf views | 32 / 32 |
| Scan lifecycle | 22 / 22 |
| Frozen reconstructed F64 controls | 4 / 4 |
| Clone/dirty interactions | 42 / 42 |
| **Deduplicated total** | **535 / 535** |

The first eight groups preserve N's 435 cases. Adding 32 + 22 + 4 + 42 yields
535, counting previous matrix overlaps once. The two independent 32- and
42-case expectation files match their previously frozen complete bytes.
The original lifecycle and F64-control wrappers and child runners execute
unchanged; their nested reports, source snapshots and native identities are
checked as well as the outer receipts.

The 42 interactions combine a dirty owning-leaf view with a normal tracked
clone view in addition, multiplication and matmul, using both operand orders,
one- and two-level clone chains, existing root gradients, retained gradients,
repeat backward, Saved-version rejection, rollback and freed-graph controls.

Both new native images are **13,795,328 bytes**:

`866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac`

The complete aggregate has **3,951 functions / 13,023,463 bytes**:

`7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235`

The reachable source has **3,747 functions / 11,882,484 bytes**:

`0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`

External calls total 32,382 under the original 32,768 limit. The maximum
stack path is 359,344 bytes, with the unchanged 4,096-byte reserve.

## Complete originals, compact transport and independent readers

The original controller's gzip is preserved unchanged. It contains
**4992 original files / 479102933 original bytes**.
Its identity is **78523134 bytes**, SHA256:

`929ef5c58bf6e88b1d0efdbaee526a509f71364b358c022f8defc2f8ac56b12c`

For repository transport, the complete original tar stream is compressed
losslessly using XZ. Two independent decodes compare the entire raw streams
byte for byte, including tar headers and padding. Every original member byte
and mode is also checked. The raw tar is **483368960 bytes**, SHA256:

`f3590098f55a56b2f5b07388b9a5d3c2906e7b6292162f01a316da0764cfefd5`

The published XZ container is **51153964 bytes**, SHA256:

`5838100c7fcba774d1fc9333a40e1465dbcf585f6cce867ceec5666bc785839c`

The Git payload contains the XZ representation of the identical raw tar.
It does not duplicate the original gzip container bytes. The gzip identity,
original archive index, original result and complete equivalence proof are
retained explicitly in `evidence/actual-public-clone-dirty-v1`.

The first archive-only packaging attempt terminated with exit 137 and no error
text. An executor reset then removed the temporary run directory. Its complete
gzip, original index, successful execution result and packager sources survived
in persistent workspace storage. The cause of exit 137 is not established.
Recovery checked every original member and the complete gzip trailer before
resuming with streaming reads and low-memory XZ preset 1. The interrupted
packager, recovery source, actual SDK record and complete inverse are included.
No successful native execution was repeated and no old inode identity is
claimed for restored files.

```sh
python3 -I -S -B tools/current_runtime/f64_clone_dirty_public_v1/verify_archives.py \
  --restore /absolute/path/to/new-restore
python3 -I -S -B tools/current_runtime/f64_clone_dirty_public_v1/verify_actual.py \
  --restored /absolute/path/to/new-restore/public-actual-v1
```

Add `--original-gzip /absolute/path/to/complete-originals.tar.gz` to the first
command when the preserved gzip is available. This additionally checks that
container's complete identity and compares both raw tar streams directly.
The recorded independent verification used this option.

The archive reader checks every transport part, the complete XZ stream,
the exact raw tar identity, the complete member population and all modes.
The independent execution reader checks the entry inverse, 242 admitted
inputs, all 69 fixed materials, seven source stages, 22 phase receipts,
two native builds, all 34 products, both link requests and all twelve
matrix reports from restored originals. Neither reader executes native code.

Restored `artifact-1` contains the complete frozen input repository and entry.
`artifact-2/basis` and `artifact-2/full-aggregate.hepta` supply the fixed
inputs for a new reproduction with a fresh output directory. Restored physical
identities are new, and readback conveys no new execution qualification.

## Remaining scope

This remains a bounded F64/autograd candidate with the stated owning-leaf and
clone domains. Other nonleaf parents, unmutated zero-edge arithmetic, additional
dtypes and operators, device backends, distributed behavior and complete PyTorch
parity remain separate work. Historical qualification records retain their
original status. Full-rewrite acceptance remains open and the default runtime
is not promoted.

