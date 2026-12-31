# Independent H execution of the complete final candidate

This entry runs the original four bounded stages through the connected Linux host's own user service manager. It retains the actual source checks, four toolchain processes, 65 native compiler/linker children and complete 64-object machine/stack reader. Every inner stage keeps the original 600-second RuntimeMax, aggregate 4 GiB MemoryMax, unlimited service CPU quota and stage Nice setting. All 14 source, object, image and stack limits remain unchanged.

The three controller variants are bound to their complete originals by [45 exact positioned edits](COMPLETE_DERIVATIONS.json). Changes identify the new H execution, bind the derived controller hashes, restrict the unit namespace to these four stages, and select the actual same-user systemd bus. The existing checks still require the exact cgroup, MemoryMax, RuntimeMax, Nice, control-group killing, actual User, ExecMainPID and CPU properties. The launcher never infers service resources from requested values.

The [actual Python preflight](validation/REPORT.json) compiled all six original/derived controller files and the launcher, replayed and reversed every complete derivation, and checked that the four expected terminal states match the actual driver. No native process or actual service resource observation is claimed by that preparation result.

## Execution

Use a new exact committed checkout and run the unchanged final preparation first:

~~~sh
/usr/bin/python3 -I -S -B "$REPO/tools/current_runtime/current110_final_scalar_bulk_shared_v1/PREPARE_FINAL_CI.py" \
  --repo "$REPO" --head "$HEAD" --output "$RUN_ROOT/preparation"
~~~

For each stage, in the order source, toolchain, native, machine:

~~~sh
/usr/bin/python3 -I -S -B "$REPO/tools/current_runtime/current110_final_scalar_bulk_shared_v1_h/RUN_H_STAGE.py" \
  source --repo "$REPO" --head "$HEAD" --output-root "$RUN_ROOT/stages" \
  --capture "$RUN_ROOT/launchers/source" --run-id 145 --attempt 1
~~~

Replace both source arguments with the stage name. Preserve the same exact HEAD, output root, numeric run identity and attempt across all four stages. The output and capture directories must be outside the checkout; each stage and capture is create-only. A pre-existing service or stage output is refused. Stable H operation keys reconcile the original outer job and must not be replaced merely because transport is unavailable.

The launcher has a separate 640-second manager-bookkeeping limit. This does not change the inner 600-second stage limit. Manager stdout and stderr, real stage reports, input versions and owned-unit cleanup are retained. Any launcher timeout stops only its exact owned unit; a failed or unknown launch is preserved.

The source preparation and source stage establish source consistency. A successful native build establishes a new actual native image. The machine stage must then validate every object, call and complete stack path of that same image. None of these results grants full SOURCE/Core admission, numerical compatibility, whole PyTorch equivalence or completion of the 2,590 / 688 / 17 target.
