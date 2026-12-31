# Actual Query147 control materialization

The exact prepared materializer executed successfully on ai395 in job `1a2ca683e2a-13a23-13ff`, with exit 0, no timeout, a durable terminal record and both output streams reaching EOF. The original bounds were retained: 15 CPU seconds, a 30-second alarm, a 35-second outer limit, 512 MiB and Nice 19. The actual materializer used 0.0901 CPU seconds and 0.1124 elapsed seconds, with 39,204 KiB maximum RSS.

All 27 complete payload files were written and reread. The complete materialization report is 42,192 bytes, SHA-256 `a4d5a1fa878317bbb26800b82029b60247b08ce617a6076dc59017addec98164`; the resulting 17,261-byte asset binding exactly matches the predeclared original bytes. All 31 input identities and original integer-valued stat records, eight Python AST checks and 46/22/3 cumulative source inverses are retained.

The four bootstrap file versions match the actual report exactly. Both complete output files were read through version-pinned binary calls with identical before/after file-info records. Twenty-two exact upload chunks were committed under one upload identity; the original transient upload failure and subsequent same-offset continuation remain in the records. The later initial file-info connection failure is also retained.

Root independently read all 45 original Git records, restored 51 exact verifier inputs including the six already published expected/alias files, and executed the unchanged 7,779-byte verifier. The entire root result is byte-identical to the original complete review, preserving all large JSON integer lexemes. The actual root process report, stdout and empty stderr are in `root/`.

This successful execution materialized source controls. It did not run the Query model, the original four integrated Query groups, complete SOURCE, original32 or a native image. Those qualifications remain separate. The [prepared full integration](../query147-binding/README.md) and [isolated actual Query model](../query147/README.md) retain their own scopes.

To replay these immutable records from this directory, use a fresh output file:

```sh
python3 -I -S -B VERIFY_ACTUAL_QUERY147.py --root . --output /fresh-output/query147-materialization.json
```
