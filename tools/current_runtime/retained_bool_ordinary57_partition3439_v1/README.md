# Retained + Bool + ordinary57: fixed3439 native source preparation

This package fixes complete3439 source at 11,299,471 bytes / e4c81b5cb6a2483aa82779ec85f02ef919bd1a6905d672f1f936ec4cd8851894, published by bf1772c55ff1570befaeae525362a3ad15b74296. It adds no further HIA change. The separate Int64 argument patch is excluded.

One hosted JavaScript execution reproduced every original3435 source unit, emitted every current source unit, and reparsed all62 complete units. It completed208697 source checks. All3435 original core function bodies, ABIs, group assignments and independent rng03 bytes remain exact. Four frozen retained helpers are appended in existing core group56. The entire candidate Owner is the same23,247-byte source used by the separately published literal-Owner regression. Only group56 and the Owner module change.

Current census:3439 core functions;3467 module-local native definitions;3450 exported symbols;3830 imported ABI declarations;38699 source call occurrences. The source-level external-call prediction is32127, leaving641 below the unchanged32768 linker bound. This prediction is not an ELF relocation count or a native link result.

## Preserved limits

The grouping thresholds remain65 core functions,3600 instructions and1000 blocks. These packing thresholds are distinct from the unchanged builder/compiler limits:256 signatures,8192 instructions,2560 blocks,256 blocks per function,16 parameters,3 results,1MiB source,1MiB object,64 objects,8MiB link and stack with4096 bytes stack reserve. The full original limit dictionary is preserved in complete-plan.json and budget-boundary.json. Actual object sizes, compiled stack use, ELF relocations, process resources and both cold images remain native gates.

The new partitioner differs from the current parent by nine exact source identity/census edits. The builder differs by exactly one owners SUPPORT SHA, from the original19,708-byte Owner to the candidate23,247-byte Owner. Both files have complete forward, global-inverse and coordinate-inverse ledgers. Parser logic, native compiler/linker identities, original check_sources and all numerical limits remain unchanged.

## Reproduce source emission in CPython

Concatenate the four published source parts in ordinal order without separators into a complete runtime file. Invoke the isolated partitioner with explicit support paths and a new output directory:

```sh
python3 -I -S -B tools/current_runtime/retained_bool_ordinary57_partition3439_v1/partition_portable.py --runtime WHOLE3439.hepta --rng tools/current_runtime/retained_bool_ordinary57_partition3439_v1/rng03.hepta --owners tools/current_runtime/retained_bool_ordinary57_partition3439_v1/owners.hepta --name retained-bool-ordinary57-3439-v1 --prefix legacy202_3434_v1 --output NEW_OUTPUT_DIRECTORY
```

The legacy202_3434_v1 symbol prefix is preserved as a module name only. The full manifest binds the current3439 source and every unit. The Python command has not been executed in this source-preparation record.

## Complete review inputs

complete-package.json supplies immutable pointers to the exact generator inputs, complete reused original parser/emitter source ranges, current plan, all62 source blobs, complete author result and both full-source derivations. replay.js accepts(packet, readBlobRawString, executeWholeSource). With false it reviews the frozen artifacts and full inverses without re-emitting the whole aggregate. With true it explicitly repeats full source generation, compares the entire result and reads every unit. The default is false. The recorded full generator execution already completed; no duplicate heavy run is needed for publication.

## Qualification

Status is SOURCE_PLAN_NATIVE_PENDING / HOLD. This record did not execute CPython, a compiler, a linker, an HIA VM, native application code or Torch. The retained3438 source-only run does not qualify this combined3439 source. The historical Bool25 CI application step failure is preserved; the controller executes reference first, so actual native execution in that failure remains unknown. The original113-frame literal-Owner fixture has a separately frozen3439 input binding; it has not been executed on3439. No historical failure, expected value or budget was changed.
