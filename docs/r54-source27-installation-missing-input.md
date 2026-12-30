# SOURCE27 installation: complete frozen controls and observed missing-input failure

This checkpoint preserves the complete prepared SOURCE27 control package, the five actual preload jobs, the independent whole-input review, and the first actual installer failure. It does not qualify the complete SOURCE run.

## Prepared and independently reviewed

The fixed request contains 1,833 unique input files totaling 503,882,159 bytes. It retains all 1,046 historical aliases (249,582,537 bytes), the current logical input population, and 26 closed-directory scopes. No original input population is removed to accommodate the execution environment.

The root review reconstructed the complete 10,613,024-byte bundle from the five frozen transport parts with bounded single-stream decompression, exact extent, SHA256, and EOF checks. All 27 stage endpoints matched the separately frozen preparation. The review verified all 18 direct forward/reverse change relations and the 11 checks in eight producer-relation documents. It also verified the two complete installer edits, the unchanged 32 original definitions, the launch transport inverse, the fixed request identity, and the original resource limits. These are preparation checks; physical input availability remains an independent runtime requirement.

The five preload jobs completed with exit code 0 and complete stdout/stderr EOF. They installed exactly their frozen parts and did not claim that the entire SOURCE bundle or the SOURCE acceptance suite had executed.

## Actual installer outcome

Job `1a2c8238eab-49c7-25c4a` completed durably with exit code 1, no timeout, zero stdout bytes and 841 stderr bytes. The installer failed while reading a required historical source alias:

```
/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/full-semantic-source-proposal-v4/candidate/source82/tools/current_runtime/source/runtime.hepta
```

Its required identity is 15,645,515 bytes and SHA256 `aae65cc9dd64336425e2f126032688c4ae12db8072d5afe5b2e1215f92a0cef3`. The original launch, start response, terminal response, complete streams and explicit failure record are preserved under `actual-failed-v1/`.

The next installation attempt requires recovery of the exact missing historical bytes and a complete input-availability check. Existing files must remain unchanged and the failed attempt remains part of the record. Installation success, complete SOURCE acceptance, and PyTorch rewrite completion remain unqualified at this checkpoint.

## Scope and resource constraints

The installer retains the original 15-second CPU, 30-second alarm, 35-second outer timeout and 256 MiB memory limits. The prepared SOURCE entry retains the original 180-second SOURCE budget, 420-second outer timeout and 2 GiB memory ceiling. The original populations and native machine limits are unchanged.

The separate unified native build and read-only replay were published previously. The later logical_not generation and copy-gradient repair candidates have their own qualification histories; their results are not substituted for this SOURCE installation.
