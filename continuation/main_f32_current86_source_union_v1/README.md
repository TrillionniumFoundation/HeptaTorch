# Fixed main F32 and current86 source composition

This is an independent SOURCE-only candidate, `main-f32-current86-source-union-v1`. Its parents are the complete 96-body main F32 export from run 51719462207 / job 159882360813 (fixed source e452f2518b743c202ee12d4f073f7a7b7aef8cf6) and the complete current86 aggregate 86c827b0aca6be4d5d16339d5561e58e693a7b3c. It does not include the later independent main capacity or AdamW candidates.

## Exact composition

The complete aggregates share 4,211 function names: 4,101 bodies are identical and 110 differ. The main aggregate contributes 163 additional functions; current86 contributes 19 selected-input functions. This candidate replaces nine complete main functions with their complete current86 bodies and appends those 19 current86 bodies. The other 4,365 main bodies, all 163 main-only bodies, all 4,374 existing ABIs and all 4,374 existing module owners remain unchanged. Of the main-only changes relative to 6fa, 101 complete bodies remain; three explicit I64 regressions are restored from current86.

The two overlapping changes are `rankn_i64_binary_combine` and `rankn_i64_default_command`. Their main action-1/2/3 add/subtract/multiply blocks and caller layout, broadcast and validation paths remain. Explicit gates add actions 4–8. The other three I64 exceptions restore the existing divide-by-zero gate and bitwise shift actions 4/5. Former rejection of these added actions is intentionally changed; this is not a claim that every old rejection remains identical.

The four remaining whole-function changes retain current86 targeted-gradient error handling, mode-1 dispatch, empty-page collection and F64 root-buffer ownership. The Owner file changes only its complete `step_impl` and two external declarations relative to the main Owner; the other nine definitions and 20 original external ABIs remain exact. The earlier statistics/reset behavior difference of empty-page collection remains an explicit candidate boundary.

## Module capacity and limits

The candidate contains 4,393 functions, 44,939 blocks, 209,423 instructions, 64 modules and 24,362 SOURCE external calls. The 19 added functions fit in existing modules: three guards in `scan3920v1_14`, and 16 execution functions in `normalization_activation_interop_high_r46_v1`. That host retains its four original exports in their original relative order, followed by the 16 additions. No 65th module is created.

The complete SOURCE graph is acyclic and all import/export ABIs are checked. Eight modules change and 56 are byte-identical; 11 of the 82 source files change and 71 are byte-identical. All 14 original builder limits remain exact, including 64 objects, 1 MiB per object, 16 MiB image and the original stack limits. These source checks do not establish that the new objects or image fit. Actual compilation, relocation, stack, link and native execution remain pending. This 4,393/24,362 candidate is distinct from the newer main v6/v7 capacity lineages.

## Physical production interface

First run the frozen `main_f32_actual_source_recovery_v1/recover_source.py` with its original input and independent readback. The materializer below accepts only that complete recovery output. It invokes the original recovery reader before deriving or reading the new candidate, then calls the original fixed builder's complete `check_sources` on the physical result.

```sh
python3.12 -I -S -B continuation/main_f32_current86_source_union_v1/apply_source.py \
  --mode run \
  --repository REPOSITORY \
  --input REPOSITORY/continuation/main_f32_current86_source_union_v1/input.json \
  --input-sha256 d78213d6d51b5302c7da56ce0d2c43fe19ce5b29c0e6670b5d77feabce3a3c81 \
  --recovery-output EXISTING_COMPLETE_RECOVERY \
  --output FRESH_SEPARATE_OUTPUT
```

Use the same arguments with `--mode read` for a fresh interpreter's complete independent reread. `bind(repository, input_path, input_sha256)` returns `repository, R, I, input_fact`; `run_source` and `read_source` each take `(repository, R, I, input_fact, recovery_output, output)`. Both require actual CPython 3.12 with `-I -S -B`.

The output is exactly `source82/`, `main-client14/`, `current86-client14/` (110 files total), plus `REPORT.json`. The source82 retains its historical parent client subset. Neither separate 14-file client set is silently substituted into it. The full report is recomputed and compared as bytes and values on reread.

## Remaining public API work

The two complete 14-file client sets have six identical and eight different files: `__init__.py`, `_functional.py`, `_functional_binary.py`, `_functional_ops.py`, `_rankn.py`, `_tensor.py`, `nn.py`, and `optim.py`. Their semantic merge is a separate next step. This candidate does not claim a merged public client or numerical equivalence. AdamW's later independent 934-byte client addition is outside this package.

## Evidence

The sealed hosted review checks complete source bodies and identities, both forward and inverse derivations, all module ABIs and ownership, source populations, all limits, and both complete client sets. It also invokes the original complete 96-body recovery review. The initial complete review passed 35,533 checks over 252 pinned files (80,936,089 bytes). The hosted review does not execute CPython, HIA, a compiler, a linker or Torch. No source, build, native or numeric qualification is inherited from a different aggregate.
