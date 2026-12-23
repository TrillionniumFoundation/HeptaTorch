# Original R3 resource replay on the frozen source basis

This package replays only the three original R3 resource cases against the exact
3950-function, 42-unit source and native image:

- Runtime SHA256: 891aff8766f2bf9d65f8db2fd2fc09a1013a2b74b34c18cff93b007e8d504782.
- Executable SHA256: 8c624412fcb8d3569bea5393631078f6a2e5f513ea1c7ab6dcd730f87104bc22.
- Original cases: tail_release_reuse, preserve_capacity_oom_recovery, and
  tail_then_saved_error_prefix. The expected complete population is 3 cases,
  112 native request/response frames, and 241 original checks.

## Required external frozen inputs

The full source basis is an explicitly frozen directory, not a claimed Git
checkout. Its 18,903 files are exactly listed by bytes, SHA256, and mode in
indexes/v20.json inside the material archive. Applying this increment produces
the exact 18,943-file v21 directory listed in indexes/v21.json. The latter totals
1,758,327,644 bytes and includes the preexisting reference PyTorch wheel,
installed library files, and historical evidence. These full directories are
**not distributed by this Git scope**. No single Git commit is asserted to
contain them.

The original source admission also reads historical component inputs at their
declared physical paths. Every static dependency actually read by the original
qualifier and native driver is explicitly listed in
indexes/frozen-external-inputs.json, including its whole-byte digest and mode.
Those original paths and contents must remain available. This release does not
redirect historical readers or silently substitute file contents. The entry
checks the complete dependency set and records nine physical stat fields before
and after execution.

The two native toolchain executables are external inputs. The complete original
cold receipt pins both binaries; provide exactly those bytes through --compiler
and --linker. A Linux environment supporting the original native executables and
an unoptimized Python invoked with -I -S -B is required. The entry performs real
native compilation and execution. The preparation and source-domain phases do
not execute Torch.

The previously published resource source-only package
validation/original35-joint-resource-source-r40-v1 provides relevant original
source proofs and canonical material. Its source-only result is not a substitute
for this frozen basis or for these three native executions. This package does
not claim that the two packages form one complete Git checkout. A self-contained
public source/dependency reconstruction is a separate task.

## Exact source increment

source/domain contains the unchanged 40-file R3 source-domain package.
source/before and source/after contain complete bytes for the only three
existing source files changed: the resource adapter, its whole observer
derivation ledger, and the helper-input configuration. The standalone apply.py
verifies the full input file membership, every byte, and every mode; validates
the full adapter-method inverse and the exact ledger/configuration derivation;
copies into a fresh directory; and applies or reverses only those declared
changes. Every other source file remains exact. Its complete before/after
inventories record newly observed physical identities.

No original numeric budget, resource recipe, allocation or rollback threshold,
owner equation, response framing, recovery assertion, or fallback predicate is
removed. The original R3 source budget remains a distinct proof of the original
F32 op0/op44 domain. The public source phase executes that fixed proof and its
six original whole-function mutation controls. Native OOM, rollback and recovery
still have to pass in the real three-case execution.

## Public entry

Obtain the exact INPUTS.json digest from QUALIFICATION.json or the separately
verified publication handoff. The input index binds every executable script,
source file, archive chunk and complete archived-input index. All output paths
must be fresh and outside the frozen basis.

    python3 -I -S -B PACKAGE/run.py \
      --basis /absolute/external/frozen-v20 \
      --compiler /absolute/stack-module-compiler \
      --linker /absolute/stack-linker-session \
      --output /absolute/fresh/r3-run \
      --inputs-sha256 EXACT_INPUTS_SHA256

The public entry physically restores every archived record, checks the explicit
external dependency closure, executes the complete source forward and reverse,
runs the original source-domain proof, invokes the original cold controller for
42 actual compiles and one actual link, and invokes the original native
controller and independent original qualifier for all three R3 cases.

All 46 native source inputs are included in the archive. The original historical
cold receipt is retained verbatim. A separately recorded path-only derivation
binds those restored source files and the supplied toolchain to a new receipt;
reversing the recorded path replacements restores every original receipt byte.
The cold controller itself is byte-identical. It compares all 42 complete object
outputs, every compiler/link input and output digest, the entire original
source/image identity, and all original limits with that original receipt.

The native controller is also byte-identical. Only its explicit request fields
for the actual repository, new inventory and new cold-build receipt/output are
rebound; a full request inverse is recorded. Its unchanged 18,943-file source
fence and complete build fence are enforced again. The unchanged independent
qualifier verifies original package custody, references, all native wire frames,
owner observations, complete 84-word descriptors and all eight physical tables,
and recovery after the original OOM budget.

## Deriving v20 from the retained qualified v21 directory

If the retained exact v21 directory is available, the same public code can
produce the required v20 basis without changing the retained directory:

    python3 -I -S -B PACKAGE/restore_records.py \
      --archive PACKAGE/materials/ARCHIVE.json \
      --archive-sha256 EXACT_ARCHIVE_INDEX_SHA256 \
      --output /absolute/fresh/materials

    python3 -I -S -B PACKAGE/apply.py \
      --basis /absolute/external/frozen-v21 \
      --output /absolute/fresh/frozen-v20 \
      --report /absolute/fresh/reverse-report.json \
      --materials /absolute/fresh/materials \
      --inputs-sha256 EXACT_INPUTS_SHA256 \
      --reverse

The whole 18,943-file input and 18,903-file output are checked. The forward
public run then checks both directions independently.

## Retained evidence and exact qualification boundary

The material archive preserves the full original native run, including original
owner records, request/response bytes, source bindings, reports, requests and
process streams. It also retains the original source preparation, whole
derivations, original cold receipt and cold-controller records, and the native,
cold and source-domain v1 failure histories. Generated old cold object/image
copies are not included; their complete output pins and all replayable source
inputs are included, and the public cold controller must reproduce them.

The current public execution and archive restoration results are recorded in
QUALIFICATION.json and qualification/. Read the recorded execution state there;
source staging alone is never native qualification. Neither this package nor a
three-case PASS grants all seven resource cases, current35, original35, a default
runtime promotion, or completion of the full PyTorch rewrite.
