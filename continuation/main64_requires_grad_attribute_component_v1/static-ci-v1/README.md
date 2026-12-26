# Isolated requires_grad SOURCE verification workflow

This candidate runs the frozen current4403 source-structure checker on CPython 3.12. It is not activated, and no Python, checker, CI, native operation or old entry was called while preparing this package.

## Exact scope

The runtime is the 41-file inventory in the fixed static input: 1,236,030 bytes, including 33 Python source files. The separate 17,475-byte input brings the verified runtime closure to 42 files and 1,253,505 bytes. Checkout also includes this workflow, for 43 paths. The Python count describes the source inventory; it is not a claim that 33 modules are executed or compiled.

The workflow performs complete file identity and physical-file admission before the checker CLI. The checker compiles candidate client text without importing or instantiating it. It executes only the frozen original text transform and AST verifier, verifies the whole forward/inverse transformation and unchanged clients, and keeps the original 13-case native script as unexecuted source.

## Workflow behavior

- Read-only repository permission, pinned checkout action, checkout ref `${{ github.sha }}`, credentials disabled, shallow checkout.
- The source checkout is `source-package/`; output is a fresh `$RUNNER_TEMP/requires-grad-static-<run>-<attempt>/` directory outside that checkout.
- One 120-second timeout with a 10-second kill allowance covers inventory admission, the exact checker CLI and emitting the complete original report.
- The job has a 6-minute hard cap and the existing 3-minute checkout/3-minute verification step caps.
- Both stdout and stderr are inherited; exceptions, timeout and nonzero exits propagate.
- Push triggers cover only the dedicated canonical workflow, frozen checker and frozen static input. Manual dispatch is guarded to `refs/heads/hia/continuation-20261215`.

## Report and qualification

The checker writes exactly one `REPORT.json`, prints its existing compact pointer, and the workflow emits every original file byte in a single-line base64 envelope with its Git blob SHA1, byte count and SHA256. The original report JSON is never parsed or reserialized; its final LF, number lexemes and field order remain encoded in the raw bytes. A future successful status is `PASS_CURRENT4403_REQUIRES_GRAD_ATTRIBUTE_SOURCE_STRUCTURE_ONLY`. It does not establish production SOURCE, cold-build, native, numerical or whole-PyTorch qualification. No runtime-fit result is claimed.

The original HIA/client/PLAN/oracle/native source and all 14 production limits are unchanged. The output directory is separate from the checkout, and the checker admits only its fixed report write after installing its existing audit guard.

## Source derivation and review

The complete derivation preserves the predecessor workflow, actual new workflow and all eight unique full literal replacements with whole forward and inverse equality. It also includes the exact checker, static input and two tiny donor modules, the complete runtime descriptors, and 83 successful source/metadata assertions.

One initial author text assertion matched Python `>= 0` as if it were shell redirection. It failed before any candidate publication or execution. The corrected check isolates actual shell commands; the candidate source did not change. This was not a Python, checker or CI failure.

A superseded, never-activated author candidate used a workspace sibling and `cat`. The final derivation preserves that whole candidate and its whole derivation, plus the two exact changes requested by root: RUNNER_TEMP placement and the complete raw report envelope. The frozen checker and all component sources did not change.

The source component has its own independent peer. Source33's review of this package is limited to this author's workflow integration, with that authorship relationship disclosed.

## Publication

`workflow-candidate.yml` is stored only under this continuation namespace. The proposed canonical path is `.github/workflows/hia-requires-grad-attribute-static-source.yml`. Root must verify placement of every fixed source dependency, perform its fresh path lease and decide activation. This package creates no run, job, capture or result, and carries no executable author-review entry.
