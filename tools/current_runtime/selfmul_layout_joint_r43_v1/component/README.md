# Native self-multiplication layout component

This component applies three complete HIA function bodies to the exact sixty-file source restored by the published `nograd_selfmul_joint_r42_v1` component at commit `f6e36f63b6984a4c4afa3973db6ab65448b1c241`. The previous 700e image and its four observed transpose-output stride mismatches remain preserved.

The changed functions are `r41_selfmul_forward`, `r41_selfmul_fill`, and `r41_selfmul_valid`. Their complete public before/after bodies are from commit `c8f90e30c9e7c2213f5a69eea8a638000cd48207`; exact prior bodies were independently matched to the team source. All other 3963 functions, all owner positions, the 934 capacity moves, the later scalar-owner move, the fourteen unique numerical/seed helpers, the partial58 internal ABI and saved-error behavior, and all thirteen ACK client modules remain byte-identical.

Forward allocation now uses the existing dense binary-layout logic; fill stores by checked logical coordinates; validation accepts the corresponding checked dense output. Function declarations are regenerated only for explicitly required existing callees. All fourteen limits and the complete dependency graph are checked. Functions/units remain 3966/42; actual external calls are 32303 (465 below 32768), compared with 32305 in the source parent.

## Invocation

Run with an exact sixty-file parent source directory and fresh output/report paths:

```sh
python3 -I -S -B apply.py --basis /absolute/source60 --output /absolute/new60 --report /absolute/forward-report.json --inputs-sha256 <INPUTS.json SHA256> --direction forward
python3 -I -S -B apply.py --basis /absolute/new60 --output /absolute/reversed60 --report /absolute/reverse-report.json --inputs-sha256 <INPUTS.json SHA256> --direction reverse
```

The report must be outside the source output directory. Both directions verify every input and output file, all function and unit bodies, all complete owner assignments, every client module, the original source checker, and full sixty-file inverse byte equality. Input checks include nine physical fields and exact membership.

The source component does not execute a compiler. Its contract links the separately completed native cold build (42 compilations and one link) and observed reports. On that new image, the unchanged original no-grad20 and retained-state16 drivers passed completely. The unchanged comparer against the previously executed owned-root Torch 2.15.0+cpu reference found twenty complete matches and zero output-stride differences. The original comparer retains its historical status label containing `LAYOUT_OPEN`; the actual evidence fields are `forward_stride_parity_qualified: true` and an empty `forward_layout_mismatches` list.

The broader original154 and 192 plus 2130/14 run is a separate ongoing qualification at component creation. Its previous four old no-grad refusal expectations are retained as original failures, with independently observed supported semantics evaluated separately. No external native qualification is inherited and no complete PyTorch parity is claimed.
