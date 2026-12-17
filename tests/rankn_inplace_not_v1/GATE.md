# Complete Bool/I64 in-place NOT qualification gate

This package tests opcode **60028**, protocol version **1**, against the entire
fixed actual Torch discovery population. Action 1 is logical_not_; action 2 is
bitwise_not_. The candidate is the separately built **2784-function** source
with **53 freshly compiled units**. Its source is
a260dead4cf21196c1badbc7e080c33c835e5250692ad7256f9605d52d0b5d7d;
the actual ELF is
b85a9acd98fc6cbeda9586ea9b3e9a6b3d85e419281b72e217927eb8422daa88.

The production cold build exists. This initial gate source does **not** claim a
completed numerical gate, pure replay, or general PyTorch compatibility.
An actual native report and a separate complete pure report are both required.

## Exact populations and predicates

The unchanged actual collector contains 289 recipes: every one of the 256 raw
Bool scalar bytes, nine signed I64 scalar boundaries, and twelve complete
geometry recipes for each dtype. Each recipe performs both operators twice:
578 full records, **1,156 actual Torch calls**, 1,140 successful calls, and
16 original zero-stride errors. The complete original errors and all raw
Storage, logical element, alias, pointer, Version and lifetime observations
remain available.

The native matrix runs all 578 records on an owning Tensor and additionally
runs all 48 geometry records plus raw-Bool scalar 0/255 on real native views.
That gives **630 complete case sessions and 1,260 literal matching calls**:
1,228 successes and 32 zero-stride refusals. The extra view cases reuse the
original recorded observations; they are not reported as fresh Torch calls.

Every native Tensor uses the complete unchanged 84-word descriptor and all
eight Owner-table decoder. No tensor/graph fields are projected out. The
original transport, whole-Owner rollback, content-addressed Owner storage,
request/response frames, and EOF/empty-stderr reader remain unchanged.

Each successful mutation must preserve both exact native Tensor handles and
all Storage, Version, geometry and alias identities. The complete Owner may
differ only in the literal target Storage bytes and the existing Version
counter, incremented once. This also applies to empty tensors. Both aliases
must see the same complete bytes; dropping the public root must preserve the
private root edge until the final real alias is dropped, after which every
live row must be reclaimed.

The separate protocol session retains malformed versions/actions/reserved
fields, invalid and stale handles, unsupported dtypes, request-local handles,
two successful writes in one transaction, and rollback of an earlier write or
release when a later command fails. A full F32 leaf enablement witness checks
every Owner byte except its documented requires-grad flag. That unsupported
F32 dtype is then rejected with **7** before the Bool/I64 AD predicate; this
does **not** claim reachable coverage of the Bool/I64 status-5 AD branch.
control-review-v2.json contains the entire earlier, never-executed control
draft and an exact whole-file inverse for this source-review correction.

Two separate resource sessions use a real child soft address-space limit of
24 MiB while retaining the original hard limit. The large I64 input has shape
[2048, 2048], zero strides and one physical element. The original complete
minmax count helper allows up to 16,777,216 logical elements, so this 4,194,304
element request is in-domain; its output needs 32 MiB. Before any numerical
execution the gate binds the three complete original allocator bodies to the
actual candidate aggregate. These bytes are in allocator-inputs.json.

Under the same pressure a complete two-command [inplace, minimum(small,
small)] request must first succeed, including full literal values, Version
and four-Tensor Owner census. Then [inplace, minimum(big,big)] must actually
return 3 and preserve the entire committed Owner. A smaller in-place recovery
must succeed in that same process without relaxing the limit. All original
/proc limits, status and mappings are retained and replayed. This tests a
later allocator undoing an earlier in-place write; it does not imply that the
in-place operator itself allocates a new Tensor.

The successful native run therefore requires **633 complete child sessions**:
630 matrix cases, one protocol session and two actual allocation-failure
sessions. replay.py consumes every retained frame, Owner, CAS block, process
resource record and terminal field, reconstructs all requests independently
with the original pure packet writer, and reexecutes the same full predicates
without launching native code or Torch.

## Complete build and reference admission

binding.py executes the entire unchanged published eight-build binder for
the real 2778 parent, then the full original cold-artifact reader specialized
by six explicit replacement groups. Reversing those replacements restores
the entire old reader. Every current object, unit source, compiler/linker
input, both process streams, actual ELF, and all five source-only predecessor
bodies are read in full. The current outer build driver is independently
derived and compared with its original complete receipt. No synthetic 2769 or
2777 cold build is created or assumed.

execution-plan.json lists the fourteen actual H build arguments. It does not
claim that the nine-build admission or numerical phases have executed.
observe_build.py can run that complete admission independently of Torch.

The reference reader never imports Torch. It reads all recorded calls and
complete physical snapshots, verifies the original collector/supervisor,
checks the original process PID/argv/EOF/control data, and rehashes the actual
three loaded Torch files. Original executable mappings must still identify
the same device/inode. The complete fixed-wheel installation proof remains
bound. A reference cannot be silently moved to another host by rewriting
paths or hashes.

For a new physical host, first run the unchanged complete collector in its
fresh fully verified Oracle. Freeze that actual output once:

    python3 -I -S -B tests/rankn_inplace_not_v1/lock_reference.py \
      --reference ACTUAL_REFERENCE_ROOT \
      --reference-control ACTUAL_CONTROL_ROOT \
      --installation-proof ACTUAL_COMPLETE_INSTALLATION_REPORT \
      --output NEW_REFERENCE_LOCK_JSON --proof NEW_REFERENCE_READBACK_JSON

The freezer preserves the complete original file census, modes, exact
physical paths, and failures. It executes neither Torch nor the native
runtime. Its lock and full reader must pass before either gate phase.

## Execution and resource scope

Use the fourteen arguments in execution-plan.json together with the actual
--reference, --reference-control, and --reference-lock for run.py.
The pure reader takes the same complete build/reference arguments, plus
--execution pointing to the entire successful native output tree.

resource.py is a separate resource-only wrapper around the complete pinned
exact-PID process supervisor. It leaves every original PID-incarnation,
cleanup, timeout and EOF predicate intact. Each complete phase uses a fresh
scope, startup disk at least **900,000,000 bytes**, running disk reserve
**512 MiB**, startup memory **2 GiB**, running memory reserve **512 MiB**,
output cap **256 MiB**, early stop **224 MiB**, and timeout **3,600 seconds**.
All outputs, control streams, source inverse and samples are included in that
scope. It grants no numerical qualification itself.

    python3 -I -S -B tests/rankn_inplace_not_v1/resource.py \
      --kind native --scope NEW_NATIVE_SCOPE --execute -- \
      /usr/bin/python3 -I -S -B ABSOLUTE_PACKAGE/run.py \
      THE_FOURTEEN_BUILD_ARGUMENTS THE_THREE_REFERENCE_ARGUMENTS \
      --output NEW_NATIVE_SCOPE/native

    python3 -I -S -B tests/rankn_inplace_not_v1/resource.py \
      --kind pure --scope NEW_PURE_SCOPE --execute -- \
      /usr/bin/python3 -I -S -B ABSOLUTE_PACKAGE/replay.py \
      THE_FOURTEEN_BUILD_ARGUMENTS THE_THREE_REFERENCE_ARGUMENTS \
      --execution NEW_NATIVE_SCOPE/native --output NEW_PURE_SCOPE/report.json

Replace --execute with --plan to read the exact command and budget without
launching it. No reduced case population, result synthesis, historical-failure
reclassification or weakened native guard is provided.

The source-only checker compiles the new files, restores the full original
cold-reader and control inverses, validates all complete frozen allocator and
Owner helper bodies, compares both original independent packet writers for
all 289 recipes, and actually invokes six CLI help commands. It does not
execute a native, Torch, or nine-build qualification.
