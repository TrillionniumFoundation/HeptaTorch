# HIA self-multiplication layout repair

This increment closes the four transpose-output stride mismatches observed in the published 700e self-multiplication image. It replaces three complete HIA functions over the exact sixty-file parent restored by `tools/current_runtime/nograd_selfmul_joint_r42_v1` at commit `f6e36f63b6984a4c4afa3973db6ab65448b1c241`.

## Implementation

- `r41_selfmul_forward` allocates the output with the existing checked dense binary-layout routine.
- `r41_selfmul_fill` stores each logical element through the checked output-coordinate routine, including backward contributions.
- `r41_selfmul_valid` admits the corresponding checked dense output while retaining the original storage, version, parent, saved-value and ownership checks.

The other 3,963 complete functions, all thirteen client modules, all owner positions, the 934 earlier capacity moves, the later scalar-owner move, the partial-backward ABI and saved-error behavior remain unchanged. The aggregate remains 3,966 functions in 42 source units. The actual ELF contains 32,303 external calls, leaving 465 under the unchanged 32,768 limit. All fourteen compiler, object, image, link and stack limits are preserved.

## Actual execution

One cold build executed 42 native compilations and one native link, with no reused objects. The resulting image is 15,044,608 bytes with SHA-256 `f64ad3cdb28402cebe0f1e3b871faf7b5fa6774988e716b6bdfa4b5daa76dc5f`.

| Original or explicit derived population | Observed result |
| --- | --- |
| Original no-grad self-multiplication | 20/20 passed; 40 native sessions |
| Original retained-gradient-state controls | 16/16 passed; 32 native sessions |
| Previously executed owned-root PyTorch reference | 20/20 complete comparisons; zero stride mismatches |
| Original 154 focused cases | 150 passed and four old no-grad-refusal expectations failed; original failures preserved |
| Two complete, explicitly derived 16-case admission programs | 32/32 passed, with full original-program inverses and actual PyTorch comparison for the four changed admission cases |
| Other original focused controls outside those two programs | 122/122 passed unchanged |
| Broad original regressions | 192 and 2,130 plus 14 passed on this image |

The original comparer is byte-identical and retains its historical status text `PASS20_VALUES_MODE_OWNER_VERSION_WITH_LAYOUT_OPEN`. Its actual result fields now contain `forward_stride_parity_qualified: true`, an empty `forward_layout_mismatches` list, twenty passes and zero failures. The raw report is preserved in `reports/torch_native_comparison.json`.

The fourteen-file source component was frozen before the broad regression completed. Its original README and contract retain that historical running-state wording. The completed broad run is in `reports/broad192_2130_14.json`; `ROOT_QUALIFICATION.json` binds the final authoritative durable-process states.

## Apply or reverse

Restore the exact sixty-file parent using the published parent component. Invoke this component with fresh output and report paths:

```sh
python3 -I -S -B component/apply.py --basis /absolute/parent60 --output /absolute/layout60 --report /absolute/layout-forward.json --inputs-sha256 fc3f03d6874c7f7768004cdaac4f26dc4b39fae8351a3c8e85c012bee6f93ef7 --direction forward
python3 -I -S -B component/apply.py --basis /absolute/layout60 --output /absolute/reversed60 --report /absolute/layout-reverse.json --inputs-sha256 fc3f03d6874c7f7768004cdaac4f26dc4b39fae8351a3c8e85c012bee6f93ef7 --direction reverse
```

Both directions verify all sixty files, every complete function and source unit, all owner assignments, all thirteen client modules, and exact inverse byte equality. Source reconstruction does not itself execute a compiler; the separate actual build and execution reports above provide the native evidence.

## Reproduction and remaining scope

`PAYLOAD_INPUTS.json` pins all 236 producer files (11,338,457 bytes), including complete function bodies, controllers, original programs, derived programs, reference captures, reports and the four original failure traces. `PUBLIC_INPUTS.json` additionally pins the publication files. Every producer file was fully read from its staged source, checked against its SHA-256, uploaded and fully read back from Git before publication.

Distinct-operand/alias products, permuted-seed backward, the complete 35-group/16,365-case acceptance and full PyTorch parity remain separate work. This increment does not replace the repository's default runtime or inherit qualification from the external source commit. The parent 700e image, its four original refusal failures and its four former stride mismatches remain recoverable as historical evidence.
