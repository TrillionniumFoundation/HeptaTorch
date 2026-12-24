# I64 tensor/tensor heaviside candidate

This isolated candidate adds opcode 150, version 1, action 7 to the fixed current 4211-function HIA runtime. It composes directly with the complete signed `floor_divide`, `remainder`, and `fmod` repair, retaining actions 1–6. It does not modify any published workflow or branch reference.

## Defined scope

For signed I64 inputs, the exact fixed upstream kernel computes `left == 0 ? right : (left > 0 ? 1 : 0)`. A zero left input therefore preserves every bit of the right input, including INT64_MIN, INT64_MAX, and negative values. A zero right input is valid for action 7. The original division guard remains limited to actions 4–6.

The upstream source is the complete pinned `BinaryOpsKernel.cpp` at PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. Its complete 300-byte heaviside kernel and exact file offset are recorded in `complete-function-derivation.json`. The existing reference wheel has build commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; these are separate identities. No observed wheel result is inferred from the source contract.

Only I64 tensor/tensor, no-autograd behavior is proposed. Other dtypes, gradients, public Python `heaviside` routes, and full PyTorch compatibility remain unimplemented by this package. Existing minimum/maximum kernels were found in the original runtime and are left unchanged.

## Exact HIA composition

The original complete source70/client14 contract is retained. From the original runtime, three functions change: `rankn_i64_binary_combine`, `rankn_i64_default_fill`, and `rankn_i64_default_command`. All three include the existing div/rem repair. Relative to that repair, only the combine and command functions change:

- The combine gains two blocks and nine instructions before the entire unchanged div/rem body. All new SSA names are distinct.
- The command accepts actions 1–7, retaining the original version, reserved fields, handle lookup, result, and error paths.
- The complete repaired fill function remains byte-identical. Its original 4–6 zero-divisor range is unchanged.

There are no new functions, imports, exports, unique callee edges, or heaviside call sites. The composed standalone counters are 4211 functions, 43194 blocks, 198494 instructions, and 22155 external call sites. The extra existing `terror` call is inherited from div/rem. All fourteen original builder limits remain unchanged; unit 08 still has 255 declarations against the original 256 limit.

Every whole function has explicit forward and reverse literal routes. The complete owner units 08 and 13 are reconstructed and reversed independently. The aggregate, both units, and manifest are rebuilt and fully checked by the original builder at actual SOURCE execution. This is a composition from original source70; it does not replace or silently relax the existing joint candidate's fixed full-function guards.

## Original and new controls

The complete original 50 recipes and 183 action observations remain fixed. SOURCE first exactly reconstructs the original div/rem function bodies and invokes its unchanged complete controls. It then checks the final composed bodies separately, covering:

- All 39,123 original nonzero arithmetic results and 243 internal zero guards on the final body.
- 6,561 I64 heaviside scalar comparisons over the same 81 signed witnesses.
- 192 full command observations, 188 unchanged original traces, and 14 missing-handle observations.
- 94 full fill observations, including 81 complete inherited trace pairs, valid zero-valued heaviside, late division zero, and empty output.
- Twelve concrete semantic and protocol mutants evaluated through the same fixed interpreters.
- Fifty-two new fixed heaviside recipes: all fifty original operand pairs, preserving their original layouts, plus two focused signed-extrema cases. These comprise fifty valid results and two shape errors.

The source mocks observe the actual complete HIA function bodies but are not real Owner transactions. Native qualification must retain the complete original 50/183 gate and independently run the 52 new observations against actual fixed Torch output on the same newly built HIA image. Raw words are hexadecimal, and signed boundary witnesses are decimal strings. Existing original Python reports may contain exact Python integers; their original bytes must be retained or parsed losslessly.

## Actual SOURCE entry

Use the complete original recovery output, with `SOURCE70` and `CLIENT14` pointing to its source70 and original hardsigmoid-client14 directories. The output must be fresh and outside the repository and both source roots.

```sh
/usr/bin/python3.12 -I -S -B "$REPOSITORY/continuation/i64_heaviside_v1/apply_repair.py" \
  --repository "$REPOSITORY" \
  --input "$REPOSITORY/continuation/i64_heaviside_v1/input.json" \
  --input-sha256 d6c0b5b91961b7bcb0ed382f83f579b00d233428d11f8f98bc09cf62f5d0798b \
  --source "$SOURCE70" \
  --client "$CLIENT14" \
  --output "$FRESH_OUTPUT"
```

The output contains complete `candidate/`, unchanged `client14/`, and `REPORT.json`. Expected SOURCE status is `PASS_COMPLETE_SOURCE70_DIVREM_AND_HEAVISIDE_SOURCE_ONLY`. The input contains thirty-one fixed files, including fifteen Python modules, and preserves all twenty-two original dependencies as an ordered prefix. Its own file is an external hash-bound CLI input, avoiding self-reference.

The imported API retains `calculate(repository, I, parent_source, parent_client, custody)` and `verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody)`. A joint composer must preserve its other exact function changes and use this package's complete final-body controls; a standalone image cannot inherit unrelated joint repair qualification.

## Evidence and remaining execution

`audit/review.js` exports `review(IO, H)`. It reads all pinned input files and complete owner units, checks full forward/reverse transformations, and executes the complete HIA bodies in a hosted BigInt interpreter. Canonical key-sorted compact JSON plus one final newline reproduces `audit/complete-hosted-review.json` exactly. The sealed report contains 1728 relationship assertions, 35 whole files (1792076 bytes), all command/fill observations, and all twelve mutant observations. These are hosted source checks.

The command/fill interpreter interfaces also received an independent whole-source review from the source33 agent; no definite interface blocker was found. This does not substitute for actual CPython, cold compilation, Torch, native values, or Owner qualification.

At this checkpoint, actual CPython SOURCE, two cold builds, the unchanged original 50/183 native population, and the additional 52 real-reference/native observations are pending. This package grants none of those qualifications.
