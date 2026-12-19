# Original Bool archive receiver: workflow environment correction

The original attempt 50425491670 at commit 1275d5e9495b410dc03ced98a0719c243e9269bb completed with failure before creating any jobs. The complete official run, jobs, check-runs, artifacts and workflow responses are preserved in complete-input.json. No receiver code or archive download ran in that attempt. The connector returned no commit check runs and does not support the check-suite endpoint; no official annotation text is claimed.

The published workflow contains two runner.temp expressions in jobs.receive.env. The complete official github/docs contexts source, blob 0721e2f445919a3cfa87743a9d8cc1dd67099645, specifies that job-level env cannot access runner, while step-level env can. This is a concrete source validation defect consistent with the observed pre-job failure.

The correction moves those exact two values to the two existing run steps. The original four steps, all script bytes, checkout, permissions, timeout, upload behavior and eleven receiver production files are unchanged. The script generator records each literal change, coordinate inverses and a complete structured inverse back to the exact old workflow. Forty-seven source checks actually passed. This does not claim GitHub has accepted or executed the new workflow.

Replay with the complete original input and existing identity implementation:

```js
const result = correctBoolReceiptStepEnvironment(input, identity);
```

The old generator and old source review remain historical evidence. This small correction is the successor derivation. Root publishes the one changed workflow; the real new run/head/attempt must subsequently be received before any actual receipt claim. No native build, application, Torch, Python or archive receiver was executed for this correction.
