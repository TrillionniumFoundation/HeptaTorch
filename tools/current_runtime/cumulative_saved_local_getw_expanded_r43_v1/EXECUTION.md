# Reproduce the cumulative Saved Copy capacity entry

The exact parent source is published at commit `1cadb93cfb608603f4c9dbd4dd5c41e8957f6932`. The source and test indexes below bind complete bytes. Use an absolute repository path and fresh output directories. Supply the HIA compiler and linker matching EXPECTED.json; the build checks their complete contents before invoking them.

Set the following task variables to your checkout, fresh work directory, and verified toolchain executables:

```sh
HT_REPO=/absolute/path/to/HeptaTorch
HT_WORK=/absolute/path/to/fresh-work
HT_COMPILER=/absolute/path/to/stack-module-compiler
HT_LINKER=/absolute/path/to/stack-module-linker
HT_CAPSULE="$HT_REPO/tools/current_runtime/cumulative_saved_local_getw_expanded_r43_v1"

python3 -I -S -B "$HT_REPO/tools/current_runtime/cumulative_f64_saved_entry_r43_v1/public/build.py" --repository "$HT_REPO" --output "$HT_WORK/parent" --variant tracked_saved --restore-only --inputs-sha256 e2291f21f63997e900c955e1af35f47283160c770c95e529be07208247266ae9
python3 -I -S -B "$HT_CAPSULE/build.py" --parent "$HT_WORK/parent/candidate" --output "$HT_WORK/cold" --compiler "$HT_COMPILER" --linker "$HT_LINKER" --inputs-sha256 03b7a3ac3ada63a7d846aa9326adf751763a7dce3afea9038382d3cf8f9fe75d
python3 -I -S -B "$HT_CAPSULE/tests/run.py" --cold "$HT_WORK/cold" --output "$HT_WORK/tests" --inputs-sha256 80d9d0bc7c5d48b30f638a73415f6783b01728fb2c4f5ff2cd4decf70d24af63
```

The expected native image is 15327232 bytes with SHA-256 `46ecdb17fca345c4536fe009e456bf7282c1c31dd34a711614595026fc1842a1`. It has 4,048 functions in 42 units and 20,484 external call relocations. Each cold build invokes 42 compiler processes and one linker process. It verifies every object and the full image against EXPECTED.json.

The public test command executes 44 grouped F64 gradient-descriptor cases, 43 protocol cases and the original 16 malformed protocol cases: 103 actual native cases, 94 atomic rejection checks, complete owner observations and independent raw request/response replay. Its numerical comparisons use the included original Torch reference; this command does not regenerate that reference.

CHECKPOINT.json indexes the separate same-image F32, F64, SGD, Saved Copy, Copy grad_fn, original192 and original2130-plus14 runs. Their original report bytes and binding controllers are retained. These suites overlap, so their counts are reported separately. Three independent cold builds produced the same full native image and all42 objects.

This entry preserves the 14 resource limits and all 4,016 parent function owners, relative positions and exports. The 32 local state-word helpers have identical bodies and explicit new exports. They replace 10,650 existing external calls and add 32 helper dependencies, recovering 10,618 external relocation slots.

The published default runtime is unchanged. The full PyTorch operator, derivative and subsystem contracts remain unfinished. Complex autograd factories, the separately discovered F32 Sum grad_fn gap and extended SGD contracts are tracked in successor work.
