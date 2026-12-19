# Fixed historical Bool source inputs for the current3777 matrix

The complete failed run 50470077051 is preserved at commit 350be76a73f8afdfefdb5a6cb485540d12854d8c. Its pin preflight stopped before compilation. The workflow requested the complete historical18f Bool checker (7640 bytes), while the actual current checkout contained the 8512-byte checker from the later exact downloader-loader repair. The root whole467-path audit found exactly five conflicting historical files and no missing files.

This repair adds one separate checkout of fixed commit 18f0367eec1feb33136857abf5932028988214ad at .toolchain/main3777-bool25-historical. All29 original namespace files are verified and copied into the original isolated historical tree. The full original contract and checker are preserved and the original main function is still invoked; argv is restored in finally. All78 other historical inputs are still read from the current producer root.

The workflow retains its467 original pin roles, resolves the29 historical Bool roles to the independent checkout, and separately checks the five actual repaired current files. The current source gate repeats both sets of whole-file checks and records their distinct physical input paths. No current legacy file is overwritten.

Five production files change: the current Bool source checker, README, source provenance, contract, and matrix workflow. The other83 matrix production files remain byte-identical. The workflow adds one checkout step (38 to39) and changes only the existing pin-admission and Bool source-command steps;36 old steps are byte-identical. The actual source process receives the required --historical-bool25-root argument. There is no new job-level runner context.

The complete original25 commands, three refusals, numeric/tensor/Owner checks, runtime adapters, required source/Owner/image identities and all compiler/linker/process budgets remain unchanged. The prior actual current3777 image qualification is still required; this repair does not grant a new application qualification.

Validation performed here:1162 complete source-generation and inverse checks,109 finite consumer-interface checks across all27 native-controller and Bool Python modules, and a fresh12-blob replay that reproduces both complete results and all five output files byte for byte. Python, HIA, native code and Torch were not executed. No workflow was dispatched and no ref was written.

The reviewer-side attempt to parse the YAML workflow as JSON is retained separately. A source-only draft local-variable name was corrected before production generation to avoid aliasing the original expected-checker pin; both fragments and their edits are retained. Neither event changed the failed original run or the current legacy files.

Replay: evaluate replay.js as a function and call replayCurrent3777BoolHistoricalCheckoutRepair(parsed replay-inputs.json, readBlobRawString). The complete source input, builder, expected generation, all27 consumer sources, reviewer, expected result and five production blobs are immutable dependencies.
