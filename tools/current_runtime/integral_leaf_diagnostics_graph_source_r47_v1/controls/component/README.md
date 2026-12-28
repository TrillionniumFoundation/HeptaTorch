# Integer leaf gradient queries and backward diagnostics

This component implements one HIA function change and one condition change in each of the two pinned Tensor clients. The complete HIA source gate, cold build, Owner execution and same-image native populations remain pending for this composition.

## HIA gradient query

`gradient_get_public` extends its existing integral no-gradient branch to dtype codes 9–12 (uint8, int8, int16 and int32). The existing public-handle resolver and the rank 5–64, zero gradient, requires-grad, binding and error predicates remain in place. Only the `select` block changes: six instructions are added, with no new function, block or external call.

The actual bounded HIA model passed in 0.795586894994 seconds under a 60-second / 1-GiB POSIX limit. It executed the complete function over 4,640 states, admitted 60 new states, preserved 3,520 complete old traces and preserved the legacy terminal and non-read calls for 1,060 rejected new-dtype states. Those rejected states may make additional read-only descriptor queries. Three mutations were detected. The public-handle and legacy callees are explicit bounded contracts; this result does not qualify complete Owner behavior.

`HIA_APPLY.py` validates complete aggregate/owner preimages and the full function inverse. It accepts the original `11000d…` aggregate, the repaired `0ebe6356…` aggregate, or their unchanged `scan3920v1_28` owner. Integration must update the manifest and run the original source, cold and native gates.

## Client diagnostics

The clients build on commit `b85abd37c99831d54a0137cee5616cc1f5139f6d`. The physical metadata query now restricts half-type selection only for status 2. For status 5, a valid physical leaf with requires-grad false reaches the existing missing-gradient RuntimeError. Status 2 shape/type diagnostics and success paths retain their previous behavior.

The actual model passed in 0.431132555997 seconds under the original 60-second / 2-GiB POSIX limit. Each client executed 480 backward calls from 160 original cases. It checked all 1,428 original error fields; **216 fields per client improve beyond b85**, while the remaining fields were already addressed by that predecessor or the broader metadata path. Each client also passed 88 unchanged-path controls, 24 status-7 and 24 status-5 negative controls, seven malformed/query-failure controls and six mutations. The matching client includes nine partial-backward controls. Four successful calls retain their original result and request.

The first model execution failed a query-failure oracle because its comparator used an uncorrupted baseline. The preserved V1 model and terminal identify that failure. V2 changes only that test-control comparison; the two product modules are identical between the runs.

## Original records

The original 148-case integer cluster has 1,980 differences: 1,188 backward error fields from 132 cases and 792 gradient-query fields from 88 cases; 72 cases overlap. The 160-case client population combines the 132 error-diagnostic cases with the previous 28 post-forward cases. The 16 getter-only cases are retained in the complete 148-case archive.

Both selected-record archives preserve every original plan, expected observation, actual observation and difference object as its exact UTF-8 value substring. The full records and field lists are included as lossless base64/zlib files. These are records from the old `41fa…` / `4966179e…` native endpoint; no old result is transferred to this candidate.

Run the portable record/application reader with:

```sh
python3 -B tools/current_runtime/integer_leaf_grad_and_diagnostics_r47_v1/VERIFY.py
```

Apply a client only to its pinned whole b85 Tensor module:

```sh
python3 -B tools/current_runtime/integer_leaf_grad_and_diagnostics_r47_v1/APPLY.py \
  --role canonical_client14 --input /absolute/b85/_tensor.py \
  --output /absolute/fresh/_tensor.py
```

The original full-client modules and exact candidate modules are included. The verification reader checks all packed records, full model state populations, whole-module forward/inverse application and rejection controls. It does not compile or execute a native image. The complete PyTorch registry remains 0/2,590 native declarations, 0/688 derivatives and 0/17 subsystem contracts.
