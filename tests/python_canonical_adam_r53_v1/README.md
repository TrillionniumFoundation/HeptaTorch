# Complete R53 canonical/matching optimizer integration

`run.py` executes three unchanged finite populations for each complete client:
40 native Adam/AdamW lifecycle cases, 26 truthiness/error cases and the existing
26 SGD cases. It checks the complete 110-file assembly and exact R51 executable
before execution and verifies source identities after all six runs.

The [actual final result](evidence/RESULT.json) is **184/184**, with **14,162**
complete frame pairs. Native optimizer state errors, caller-held/shared gradient
objects, weak-storage expiration, closures and numerical updates are tested.

`evidence/COMPLETE_RECORDS.tar.xz` contains all six final runs and all four
intermediate integration runs, including complete 14-file clients, source
composition records, original runners, native frames and fresh-build records.
The independent [readback](evidence/READBACK.json) verifies **2,298 files**,
**316 native processes** and **25,962 complete frame pairs** across that history.
Historical cases are not added to final coverage.

```sh
python3 -I -S -B tests/python_canonical_adam_r53_v1/run.py \
  --assembly /tmp/heptatorch-r53-optimizer \
  --binary /tmp/heptatorch-r51-native/native/heptatorch \
  --output /tmp/heptatorch-r53-optimizer-tests

python3 -I -S -B tests/python_canonical_adam_r53_v1/readback.py
```

The source assembler, these bounded native tests and full-project qualification
retain separate statuses. The complete optimizer and PyTorch contracts remain
open.
