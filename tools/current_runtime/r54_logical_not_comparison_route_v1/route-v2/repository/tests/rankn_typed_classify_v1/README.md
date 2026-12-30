# Actual typed unary classification reference

This package captures **731 fixed inputs × 3 literal operations = 2,193
actual Torch calls** for protocol 60027: `isnan`, `isinf`, and `isfinite`.
Every input/graph recipe is the complete original unary fixture. A whole
inverse restores the previous `[1]` action list; the new list is `[1,2,3]`.

The noAD population has 376 Bool/I64 and 262 floating inputs. The remaining
93 fixtures exercise the existing F32 graph arrangements. The input fixture
may include a retained second graph operand even though the public unary
call consumes only its first input; these are graph-preservation fixtures,
not a claim that every call consumes a gradient-bearing input. Common-runtime
F64 autograd is outside this qualification scope.

`reference.py` retains the original complete actual collector and snapshot,
layout, Storage, Version, graph-identity, and fresh Bool-output assertions.
Only operation names, action counts, schema labels, and the unary operator
call specialization differ. The full previous collector and each nested
specialization restore exactly. `collect_reference.py` likewise restores
the original subprocess, timeout, complete-stream, EOF and exit predicates.

Before and after the actual calls, `installation.py` streams the original
official wheel and all **12,567 immutable installed files**, validates the
installed RECORD entries, and checks the actual executable Torch mappings
with the complete original mapping reader. Compressed inventories, installed
RECORDs, maps, official member manifest and the original pip report are saved.
Both physical inventories must match, including bytes, modes, device/inode
and timestamps. This does not claim the separate eleven-predicate physical
snapshot-pool custody profile: the existing index-installed oracle has no
PEP 610 direct-url record and this gate does not duplicate its installation.
The prior `full_wheel_and_installation_custody=False` field is retained.

```bash
python -I -S -B tests/rankn_typed_classify_v1/collect_reference.py \
  --python /path/to/torch-reference/bin/python \
  --wheel /path/to/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
  --pip-install /path/to/torch-reference-install.json \
  --output /fresh/typed-classification-reference
```

The runner uses the supplied venv interpreter path without resolving its
symlink, `-I -B`, the shared strict-oracle lock, AVX2 and one intra/inter-op
thread. Do not substitute a derived expected-output model for these actual
calls. At this source freeze the new actual reference and the common native
gate have not yet executed; their receipts will be added separately.
