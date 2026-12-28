# Graph owner request synchronization: exact patch and recorded lifecycle controls

This package preserves the two-client request synchronization correction and its completed materialization and lifecycle-model executions. The source/cold endpoint remains the original 0aac source and 15847199 native. Only the request method in the matching and canonical Tensor files changes. This archive does not contain a new native qualification.

## Change and lifecycle contract

The former request wrapper synchronized all graph owners after NativeSession.request completed. Every actual transport frame inside that call already passed through the unchanged observed exchange method. The new request retains the Session lock before the transport lock, keeps the original per-frame synchronization, and preserves closed-session cleanup on every BaseException. In particular, a bad no_grad acknowledgement can close the transport after exchange returns, so outer closed-error cleanup remains required.

The exact request method grows from 243 to 638 bytes. Both complete Tensor before/after files are retained in the 677,533-byte inverse. All 28 candidate client files are included, and the other 26 files match the parent exactly. The transport, graph probe, observation loop, finalizer behavior and all other client code remain byte-identical. All 82 native source descriptors remain unchanged.

## Actual records

Client materialization exited 0 in 17.037459972983925 seconds under observed RuntimeMax 180 seconds and MemoryMax 2 GiB. The lifecycle model exited 0 in 4.3088843890000135 seconds with the same original resource limits. Each actual execution includes its complete request, launch, receipt, live cgroup observation, unit-before/after records and both complete streams. Original JSON texts, including integer nanoseconds, are preserved without parsing and rewriting them.

The lifecycle model uses the exact old/new client methods and a modeled transport. It checked 40 comparisons across both clients, including retained nodes, direct frames, no_grad control frames, reentrant finalizers, acquisition, open/closed errors, invalid commands, missing owners and bad mode acknowledgements. Application/mode wire and final ownership states were equal. Probe counts were 704 before and 392 after in this bounded model. Four actually executed mutations distinguished missing closed-error cleanup and missing request lock. These model results do not establish native performance or behavior.

The overlay-prepared directory contains all seven original controls and the complete preparation report. It fixes the original 26,367-byte 196-case worker, all fourteen original functions, batches of 128, native/replay limits of 30/10 seconds, and the original 1200-second/4-GiB execution profile. Its binding runs the full unchanged 95,932-byte parent source/cold verifier before applying the explicit two-client overlay. The preparation report itself did not run that full cold verifier or native code; this distinction is retained. A new matching196 execution and its results are tracked separately by the root agent.

## Default verification

From a complete checkout run:

```sh
python3 -I -S -B tools/current_runtime/graph_owner_request_sync_r47_v1/VERIFY.py
```

The default reader verifies every archived file, both complete client inverses, the recorded model's complete cases/mutations, both original execution authorities, the explicit overlay, and the unchanged original196 control contract. It writes only its result to stdout. It does not import client modules, reexecute the lifecycle model, invoke child processes, access the network, compile HIA, or run native/Torch. Python AST/compile checks validate the preserved Python text without executing it.

The archive embeds the full parent index, parent binding and parent endpoint plus the original196 worker/selection/control inverse. It does not embed the native binary, all82 native source bodies, all65 cold-build artifacts, or the full196 reference observations. Those dependencies remain accurately declared in their original records, and the default reader does not claim to have requalified them.

Historical source/model/worker launch files retain their original absolute paths and unit identities for audit. Do not reuse them as a new execution identity. A relocated client materialization or behavioral run requires its own explicit binding and actual evidence. No previous 196, 318, 3043 or cold score is transferred by this package.
