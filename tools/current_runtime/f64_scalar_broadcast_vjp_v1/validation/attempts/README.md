# Preserved development attempts

These are the actual process request, terminal, stdout, stderr, and source-delta files from the six isolated source/build directories. The final frozen build receipt is also preserved at `../../cold/build.json`. Earlier records are retained as failures or intermediate build results; they do not qualify a runtime.

| Attempt | Actual result | Follow-up |
| --- | --- | --- |
| v1 | Source envelope rejected extra blank lines between functions. | Emit the frozen HIA envelope exactly. |
| v2 | Source envelope required the core unit to export every new definition. | Add the five helper names as they are introduced. |
| v3 | Native compiler refused unit 09 with exit code 2 and empty output. | Give block-local values globally unique names within each HIA function. The complete native compiler process receipt is retained under `v3/cold/build.json`. |
| v4 | Cold native build succeeded. The later fixed L1 suites passed 450/482, with 32 exact differences. | Preserve the failed observations in the L1 evidence; correct the operator-specific AVX2 dispatch width and the scalar-weight multiplication contribution path. |
| v5 | Cold native build succeeded with the multiplication contribution path. | This intermediate eight-wide image was not used for numerical qualification. |
| v6 | Cold native build succeeded with the four-wide reduction and multiplication path. | The unchanged exact L1 suites passed 482/482 plus 7 controls; separate existing MSE and DAG regression suites also passed. |

All attempts used the original compiler, linker, resource limits, and aggregate/unit inverse check. The final implementation adds five complete HIA functions and modifies one existing function; the original unit placement is preserved.
