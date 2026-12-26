# Ordinary F32 tensor truth: isolated source increment

This package adds Tensor.is_nonzero() and routes bool(Tensor) through a real native scalar query for ordinary float32 tensors of rank 0 through 4. Query 8 uses the existing inspection frame and public-handle resolver. Native cardinality checks precede the only tensor data read. Empty and multiple-element tensors use the original PyTorch RuntimeError text. For a singleton, both signed zeros are false and every nonzero F32 encoding, including NaN and infinity, is true.

## Scope and evidence

The frozen 4410 source is the independent parent. The original transform and independent verifier, full changed functions, two complete changed owners, a supporting owner, the two complete changed client files, full runtime bytes in bounded compressed parts, manifest, and exact inverses are included. The offline replay proves the complete runtime and the changed units and clients; unchanged members of the 82-source/14-client inventory remain explicitly bound by their original pins, not a claim that all those files were freshly read. No source admission is executed.

Existing non-F32 bool behavior and item() remain intact. The frozen client and main 1ffb541fa7e8103beace1a5fee7267d299a4b3b9 client are separate full-byte contexts. The main patch preserves its requires_grad getter/setter/deleter, adds query 8 without introducing query 7, and uses its existing abort interface. The main patch cannot be enabled independently of a native image implementing query 8. It is provided for explicit integration, not as a claim that an old image supports the API.

## Actual isolated compiler result

Both recorded owner27 compiler calls succeeded with the original compiler and all fourteen limits. Text is 836462 to 846010 bytes: +9548. The complete object is 955320 to 965808 bytes: +10488. Relocations are 958 to 980. The new helper accounts for 8644 text bytes and the dispatcher increases by 904. Both complete ELF files are included as compressed bytes and are inspected offline. The fill-unit allowlist change has static evidence only. There is no link, full cold build, native execution, Owner qualification, Torch execution or whole-image size result.

## Local replay

Run from any location:

    python3 -I -B -S replay_local_static.py --output /absolute/path/outside-this-package

The output directory must not exist. The command verifies every LOCK member, reruns the original typed proof, checks whole runtime/owner/client inverses, checks the separate main-client patch, and reads the recorded ELF objects. It writes REPORT.json only. It does not call a compiler, launch the Tensor backend, run Torch, or exercise source admission.

## Original tests and history

The complete original TestTorch.test_is_nonzero method and fixed PyTorch provenance are preserved. Its four unchanged default-F32 clauses are mapped: empty tensor, 0.1, -0.1, and 0.0. The remaining integer, Boolean and complex clauses are not included in an F32 pass count. No upstream clause has been executed by this package. Signed-zero/NaN/Inf and all-u64 cardinality properties are static symbolic claims, not invented native witnesses.

The original failed intake, exact repair, both successful local terminals, original streams and measurement control inverses are retained with metadata identity projection. Public metadata labels replace private machine paths and job identities; original content pins continue to identify the private original records. Complete original/public endpoints and all original records remain in the private publication ledger. The historical static/measurement controllers and prepared full-parent application code are evidence text only; the replay executes only the listed original T/V/parser/builder and its own offline checks. It does not claim to rerun historical jobs.

Two packaging failures are preserved. The first treated a parsed request object as a file pin; its six complete projected runtime records and the runner's full repair inverse are included. The second was a strict scanner match against the historical packaging producer's own pattern literals. Complete packaging-producer code, the second failure's original raw six files and diagnostic, and all original full code/request inverses remain private and are explicitly bound by their content pins. Public records carry the exact producer changes, failure status and sizes, and both full runner repair inverses. The local CLI does not claim to replay those private producer bodies or raw second-failure files. It separately verifies all public code, file, and JSON request/launch inverses. The scanner is unchanged; no exception is used. No implementation or recorded object was changed and no compilation was repeated.
