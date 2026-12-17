# Complete Bool/I64 bitwise158 gate

This package tests the isolated common2699 → Bool-bitwise2704 extension. The
fixed population contains **465 recipes and 1,395 actual Torch calls**: 1,347
successful calls and 48 incompatible-broadcast refusals. Results come from the
pinned actual Torch 2.15.0+cpu interpreter; the native checker does not compute a
Python bitwise oracle.

All four Bool/I64 dtype pairs run at every rank from 0 through 64. Other recipes
cover rank-zero promotion, broadcasting, noncontiguous and overlapping inputs,
zero strides, empty tensors, extreme singleton strides, channels-last layouts,
retained transpose roots, signed I64 extrema and repeated use of one input.
Three physical layouts each contain all 65,536 raw Bool byte pairs, including
noncanonical true bytes. Mixed recipes also exercise every raw Bool byte before
I64 conversion. Every recipe invokes and/or/xor.

`derive.py` keeps complete inverses of the original min/max reference collector,
native numerical/Owner assertions and protocol/resource controls. It changes the
operator, fixed input population and explicit metadata. The coordinator adds
all 32 unsupported dtype pairs for every action, all-action invalid/stale
handles and transactions that allocate a new result before a later refusal.
The original F32 gradient-input refusal controls remain. Five actual allocation
failure stages run under the original child `RLIMIT_AS = 24 MiB`, for all three
actions; each stage is followed by complete smaller actual-reference recovery.

The binding reads all original common2699, common2678 and common2671 build
admissions, then freshly recomposes the complete child source, checks the entire
parent inverse and reads every actual2704 compiler input, object, linker request,
ELF and process stream. The observed child source is
`615260cf726ae4f5eeec77e890006b0e25efc4f1292a83867c83a374926746ee`;
the ELF is
`7c0b6d9a830e59e873661ebaf7726f0d81c827c827a76f89c512e22796d40125`.
It has 2,704 functions, 52 fresh units, 53 native compiler/linker processes and
60 complete portable build inputs. These identities describe the isolated
child; no qualification is transferred to a different composed image.

## Commands

All paths below are explicit existing inputs or fresh output directories.

```sh
python3 -I -S -B tests/rankn_bool_bitwise_v1/collect_reference.py \
  --python /absolute/pinned-torch/bin/python --output /absolute/new-reference

python3 -I -S -B tests/rankn_bool_bitwise_v1/run.py \
  --binary /absolute/bool-bitwise2704/native/heptatorch \
  --build-report /absolute/bool-bitwise2704/native/build.json \
  --parent-source /absolute/common2699/aggregate.hepta \
  --parent-build-report /absolute/common2699/native/build.json \
  --base-build-report /absolute/common2678/native/build.json \
  --common-build-report /absolute/common2671/native/build.json \
  --donor-parent-source /absolute/logical-not60026-source/aggregate.hepta \
  --reference /absolute/new-reference --output /absolute/new-native

python3 -I -S -B tests/rankn_bool_bitwise_v1/replay.py \
  --native /absolute/new-native \
  --binary /absolute/bool-bitwise2704/native/heptatorch \
  --build-report /absolute/bool-bitwise2704/native/build.json \
  --parent-source /absolute/common2699/aggregate.hepta \
  --parent-build-report /absolute/common2699/native/build.json \
  --base-build-report /absolute/common2678/native/build.json \
  --common-build-report /absolute/common2671/native/build.json \
  --donor-parent-source /absolute/logical-not60026-source/aggregate.hepta \
  --reference /absolute/new-reference --output /absolute/new-pure
```

`resource.py --kind reference|native|pure --output OUTPUT --control CONTROL --
COMMAND ...` wraps one full command in the complete original process supervisor.
It keeps the original exact-PID cleanup and EOF checks and enforces a 900,000,000
byte disk startup floor, 512 MiB running disk reserve, 2 GiB startup memory and
1 GiB running memory reserve. Reference output has a 64 MiB cap with 56 MiB early
stop; native/pure have a 256 MiB cap with 248 MiB early stop. Resource refusals and
partial runs are retained, never counted as completed numerical populations.

The pure reader starts no HIA or Torch process. It independently reconstructs
every original request, decodes every response, consumes every complete Owner
snapshot and reexecutes the whole original numerical, geometry, eight-table
population, Storage/Version, lifetime, rollback and resource-recovery assertions.
It verifies complete session EOF records, every CAS block and Owner hash, gzip
CRC/EOF, full file inventories and unchanged sources/reference/builds before and
after. Only the three resource-control I/O sites change for archive reading;
their complete source inverse is retained in the report.

Discovery and the nine actual old2699 status7 counterexamples remain separate
from the new image. The early unfrozen recipe-count assertion failure and the
first startup's missing temporary ancestor source are also retained separately.
The latter started no HIA session; both lost source files were restored with the
fixed capsules' complete member/hash/mode/XZ/tar validation. Actual native and
pure qualification must be read from their full reports. The default runtime,
public schema qualification and the full PyTorch rewrite are not claimed here.
