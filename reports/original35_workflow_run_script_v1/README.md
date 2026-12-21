# Original35 native workflow run-scalar extraction

This successor fixes the existing 96,299-character run scalar without changing the original input binder. The complete scalar becomes .github/scripts/main3908-original35/bind-inputs.sh. Its original shell program is exactly set -euo pipefail followed by one complete python3.12 -I -S -B stdin heredoc. The return statements inside that heredoc belong to Python and are not shell source-return controls.

The workflow sources the verified exact file through $GITHUB_WORKSPACE/current35, which is the existing current-revision checkout. The script is added to that checkout's sparse list and the push path filter. It is mode100644 and does not need executable permission. The SHA256 check precedes same-shell sourcing. The original step's explicit bash selection, working directory, all environment handling, pipeline/exit behavior and entire Python body remain unchanged.

Only two production paths change: the workflow and the new script. The three exact text edits are fully reversible. All18 step names/order/conditions,13 run scalars and original artifact handling remain. The maximum new run value is640 characters, below the documented21,000 limit. The original510 inputs/85,787,987 bytes and strict722 current-cold union/173,147,883 bytes remain exactly in the unchanged Python code. No gate, physical-stat/EOF check, native test, resource constraint, Owner assertion or private-Torch condition was removed or relaxed.

Reproduce with replayOriginal35RunFile(input, readRaw, U, G), using replay.js and replay-input.json. The shared extraction library is the fixed complete extract.js from the Exp/Cumsum SOURCE package. The author generator passed64 SOURCE checks. Fresh replay passed21 binding/inverse checks after8 full immutable reads totaling750,673 bytes; all289,382 generated result bytes matched. No shell, CPython, workflow or native program was executed.

The baseline was whole-read at52b908c; the exact before blob is ac29913964c0861dd75818fd700babd7e167742f. Root must recheck the current beforeimage and new-path absence at its actual publication head. Root is the only ref writer.

Official limit: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idstepsrun
