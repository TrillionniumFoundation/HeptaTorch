# DAG 34-unit cold-build evidence

This bounded package records two fresh builds of the exact a2bb manifest / 0f6a runtime and image 44b1d6d7494fba55677836a06468765b134b271963740efe9076ef8c5e7a5f63. Both builds produced the same 34 objects, link request, image, runtime and manifest, with 35 compiler/linker processes per build and no object reuse. All 14 original capacities remain unchanged. Actual ELF undefined-symbol relocation counts are 32643 for the prior 310f partition and 32626 for this partition, leaving 142 of 32768 entries.

The source is published by the parent tools/current_runtime/f64_dag_partition_r39_v1 package. This validation package does not transfer the older 310f numerical qualification to the 44b image. All 17 global gates remain HOLD/open; source33/original35/default are not promoted.

Restore the exact original SDK records and verify saved evidence:

    python3 -I -S -B restore_sdk.py --output /new/path/dag-sdk
    python3 -I -S -B verify_saved.py --sdk-root /new/path/dag-sdk --output /new/path/dag-check

The SDK-only mode validates original authority/status/complete streams, both frozen build reports and the saved ELF census. For current artifact byte checks plus a fresh run of the unchanged ELF parser, supply all three native directories:

    python3 -I -S -B verify_saved.py --sdk-root /new/path/dag-sdk --parent-native PARENT310F_NATIVE --cold1-native DAG_COLD1_NATIVE --cold2-native DAG_COLD2_NATIVE --output /new/path/dag-object-check

The native directories contain their build.json, unit-name.o files, heptatorch, runtime.hepta, manifest.json and link.request.bin. Use the exact source and original compiler/linker identities from the frozen build records. The SDK capsule omits these large binary artifacts; it is not a scientific capture capsule. Both reader modes run only Python file verification and never execute the native image or Torch. Output paths must be new.

All original request/result objects are retained byte-for-byte as their saved files, including the first SSH deadline-expired read followed by successful reconciliation of the same verifier job. The capsule retains complete cold-controller inputs, original preflight failure records, original verification source/input, and the verifier's full original SDK. The explicitly recorded historical SDK gap from the earlier r38 work is not reconstructed or claimed closed.
