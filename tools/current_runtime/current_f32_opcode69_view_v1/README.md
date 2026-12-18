# F32 opcode 69 view ownership on actual candidate3205

This component repairs the source-level cause of the actual Owner69 qualification failure from run 50216933501, job 154874881037. The complete reports were received from read-only relay run 50251992202 and published in commit f2bd92afd3eda88286553bf9f12feb20deadb5e6.

The original qualifier compares fourteen fields. Across its five selected trajectories, 224 Tensor pairs and 3,136 field comparisons, the complete actual reports contain eighteen differences, all `is_view=false` versus the pinned Torch reference's `true`. They occur in the two opcode69 strided inputs and their subsequent observations. The original failure, complete reports and exact comparison remain preserved.

## Actual source cause and repair

The exact current3204/actual3205 dispatcher routes opcode69 through `entry -> ua2019_entry -> rng_command -> rng_strided_view -> scalar_previous_rng_strided_view`. The legacy constructor shares Storage and Version and writes the requested geometry. It registers an integer view root for I64, but it does not register the F32 view root. The existing opcode111 route calls `to_strided_view`, which already performs the missing ownership and history work.

Only the original opcode69 call in the complete `rng_command` body changes. The new `owner69_f32_strided_view` bridge first calls the unchanged original constructor. A zero result, a pre-existing global error, or a non-F32 result returns without new writes. A successful F32 result uses the unchanged `to_view_root_retain`; when the source requires a gradient, it performs the existing `to_strided_view` postlude: write the result's requires-grad field and call original `record` with operation44. All original constructor rejection order, dtype checks and geometry checks run first.

The existing root retain function records the base node, incarnation, Version and root flag at offsets640/648/656/664, sets the view flag at408, and retains the root through its existing private reference and root-view count. The existing release chain clears that tuple and releases the corresponding reference. These functions, all 69 observer ABI bodies, every arithmetic function, and the original fourteen-field qualifier are unchanged. The complete 413-function constructor/history/release closure is pinned by the contract.

## Exact source gate

Run:

```sh
python3 -I -S -B tools/current_runtime/current_f32_opcode69_view_v1/compose.py --parent /absolute/path/to/actual3205/aggregate.hepta --output /absolute/new/output
```

The gate requires the exact complete 10,447,236-byte actual3205 source, exact ten-file component census, full input hashes and ordinary stable single-link files. It replaces one complete function, appends the complete bridge, and reverses both transactions globally and by position. The output is exactly 10,450,036 bytes with SHA256 `592b1b9fbe6a29170742b2850fb494fd0a79696d851a4ec1d69f5c8b7ea6c802`, containing 3206 functions and 3204 untouched input functions.

All three original production parser, whole-function SSA and call-DAG/arity gates run against the whole successor. The original typed affected-function checker validates every block and instruction in the new bridge. The existing command's entire body is constrained to one literal call-target substitution with exactly equal argument, return and effect types. The command contains existing buffer/loan operations outside the small typed helper checker's accepted operations; those operations are retained byte-for-byte and still pass the original whole-source gates. No existing operation is accepted by weakening that checker.

The source component keeps actual3205 as its construction parent. The native regression must keep current3204 as its original comparison parent and use this successor as candidate3206. Otherwise the original finite-cancellation counterexample in the unchanged qualifier would be lost. The 13 original recipes, 26 processes, 232 frames, 244 whole Owner reads, six protocol refusals and original budgets remain required. The observer's complete-source identity list must explicitly bind 3206; its 69 function bodies, Memory/Tensor decoding and all 14 comparison fields remain unchanged.

## Evidence boundary

The frozen hosted composition checks complete source bytes, both inverses, function census, unchanged ABI bodies, call graph and bridge types. No Python source gate, compiler, HIA interpreter, native program or new Torch reference run is claimed by this source package. Native qualification remains HOLD. The bridge's requires-grad and release semantics require their own executed regression evidence; the historical failure cases only exercised two non-gradient strided inputs.
