# Reconstruct the complete 3056 source from repository inputs

Run with assertions enabled from a complete checkout:

```sh
python3 -I -S -B tools/current_runtime/typed_training_unified_inplace_v1/produce.py \
  --output /absolute/fresh/path/source3056
```

The output directory must be fresh and outside the repository. Add `--plan` to read every locked source and inspect the full plan without executing a composer.

The producer first runs the unchanged canonical2971 composer. That program restores both original 60-part source snapshots and re-executes its full source lineage; its output also contains the exact common2914 program. Six unchanged composers then produce mutation2925, clone2946, elementary2962, half2975, scalar2986 and training2990. The existing unified3056 composer consumes the newly generated training2990, common2914 and canonical2971 programs.

The names `canonical2971/base2962` and `elementary2962` describe different immutable sources. The producer keeps their paths and hashes separate.

All 289 inherited source files, including both complete snapshots, are locked. The three new producer files are also read in full before and after execution. Each original source admission, original process receipt, complete stdout and stderr, resource receipt and complete output census remains in the fresh output tree. Input and output reads compare complete bytes, modes and physical identities. Failure leaves the fresh tree and its original streams in place.

The source reconstruction profile preserves the earlier canonical source task's 8 GiB disk and 3 GiB memory startup conditions, 2 GiB disk and memory reserves, 512 MiB output cap with a 480 MiB stop threshold, and 600-second outer stage deadlines. The canonical composer's original nested deadlines remain unchanged. This entry executes Python source gates only.

The exact final source is 9,998,305 bytes, SHA-256 `7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397`, with 3,056 functions. The emitted `report.json` supplies the three aggregate arguments for the existing cold builder:

```sh
python3 -I -S -B tools/current_runtime/typed_training_unified_inplace_v1/build.py \
  --parent /absolute/fresh/path/source3056/training2990/aggregate.hepta \
  --base /absolute/fresh/path/source3056/canonical2971/base2962/base2914/aggregate.hepta \
  --canonical /absolute/fresh/path/source3056/canonical2971/aggregate.hepta \
  ...
```

The producer does not invoke that builder, execute the runtime, modify a default profile or registry, or transfer any earlier numerical qualification. A successful source production report establishes only the full source reconstruction. Actual cold builds and numerical suites require their own complete evidence.

Initial publication is source code and a fixed plan. Actual validation receipts are published separately, with their precise scope.
