# Public F32 L1 loss: HIA source and paired native build

This component adds the public L1 loss route (opcode `60120`) to the complete Saved3595 source. The implementation evaluates `(input - target).abs()` and applies `none`, `mean`, or `sum`, using the existing HIA Tensor and autograd implementations. The fixed PyTorch source and complete BSD license are included under `official/`.

## Source

The complete parent is 11,610,531 bytes / `44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15`. The new source is 11,617,921 bytes / `5598fec9563d3f826604f328760a4aef8c9705190bc88a3e59f2f6108bc38b6e`, with 3,599 functions. Four functions are added; only the original `command` dispatch body changes, with its entire previous implementation retained in an added alias. All 3,594 other parent bodies and all 16 RMSprop mathematical helpers are unchanged. The composer checks the complete inverse, SSA, call ABI, DAG, dense source envelope, and three rejected corruptions.

```sh
python3 -I -S -B tools/current_runtime/l1_loss3599_v1/compose.py \
  --parent PATH_TO_SAVED3595_SOURCE --output NEW_SOURCE_DIRECTORY
```

## Actual paired build

Durable H job `1a28a56bfcb-774e-6088` completed with authoritative exit 0, 3,005 stdout bytes, zero stderr bytes, and both stream EOFs. Both independent builds compile all 31 units without reusing objects. Their 100 product inventories and modes are identical. The native image is 13,123,584 bytes / `90999e0d642bef189d3316b6113e1d7675d2589f73babf9c67d512df731d303e`.

The original four 1,200-second build phases, 3,600-second sampled resource controller, original compiler/linker, resource limits, supervisor cleanup, and native capacity predicates remain in force. Forty-three resource samples passed. Complete reports, requests, terminal records, and stdout/stderr for all seven orchestration phases are preserved in `evidence/actual-H-paired-v1/`.

## Qualification state

This publication establishes source validity and complete paired compilation. Numerical L1 forward/backward qualification is pending and is not inherited from the parent's optimizer matrices. The new route currently admits F32 inputs; it is not a claim of full PyTorch L1 API parity, accelerator support, or full PyTorch replacement. Existing global acceptance gates remain open.
