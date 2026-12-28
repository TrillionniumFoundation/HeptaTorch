# Owned Node reuse: remove one redundant ownership scan

Both complete client `_native_owned_grad_node` bodies now synchronize explicitly only when they insert a newly created Node. Reusing an existing Node preserves the original public-frame synchronization, Session-before-transport lock order, and the `finally` release of the redundant incoming lease. All other 26 modules remain byte-identical.

## Executed component model

The actual bounded run used exact original client methods with a modeled transport. It passed the 40 original lifecycle comparisons, 224 dedicated Node comparisons (112 for each client), and 4 negative controls. The full proof retains all public wire/lifecycle results and every before/after private probe. Private model probes fell from 1,428 to 1,202. This is a component model count, not a native performance measurement. Actual wall time was 0.90666618 seconds and CPU time was 0.781231278 seconds within the unchanged 30 CPU second, 512 MiB, 45 wall second bound.

## Retained preparation failures

V1 incorrectly modeled the ordinary packet version flag. V2 incorrectly used the legacy class registry for the canonical owned ABI. Both failures and complete harness inverses are retained. V3 ended with signal 9 and no positive result; its exact cause is not established. V4 exhausted its 45-second wall alarm while materializing the first 53 of 56 module files, before the first semantic phase. V5 reused those 53 exact, individually verified files and three separately materialized addendum files. It rechecked every module byte and AST and executed every case with the original budget. No prior semantic result was reused.

The complete original 28-module archive and the two literal client inverses are included. `candidate/` contains the two complete changed modules; the archive supplies the unchanged peers. The recorded MODEL.v5 invocation uses the explicit input paths in the actual report. Full SOURCE admission, native replay and workload timing for these changed clients are still pending. No existing HIA image or original 344/3043 result is relabeled.

## Reproducing the physical inputs

For a fresh validation directory, decode `CLIENT28.json.zlib.b64`, verify its packed/decoded identities from `SPEC.json`, and materialize each complete 14-file group under `actual-v4/modules/{before,after}/{role}/heptatorch/`. For the after group substitute only `SPEC.json`'s complete `whole_after_utf8` tensor module. The three additional matching-client files used by the recorded run are also included under `modules-addendum-v1/client14/heptatorch/`; the model checks those bytes before import and uses the original directories for the other files. Run the exact `terminal/v5/REQUEST.json` command with its root relocated explicitly and its control manifest rechecked. Existing `actual-v5` output must not be overwritten. The recorded run's original request and all intermediate failed runs remain immutable evidence.
