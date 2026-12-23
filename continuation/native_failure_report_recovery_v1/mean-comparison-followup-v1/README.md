# Original F64 mean comparison recovery

This focused follow-up reads only the original `comparison-a.json` and `comparison-b.json` from failed run **51199491086**, job **158138606415**, head `cb98c3f53feea9cabb6b89f055268f469b5dc421`, artifact **17617001572**. It neither executes native code nor reruns the original comparator.

## Why these two members

The complete original collector `0e7e838e584fa27016111cef92b3330d5639ce0b` writes `out/("comparison-"+side+".json")` directly from `suite.compare_paired(...)`, independently for sides a and b. This happens after all three child collector readbacks and before the final strict comparison verdict is enforced. The exact selectors therefore are:

- `hia-f64-mean-noad-51199491086-1/qualification/comparison-a.json`
- `hia-f64-mean-noad-51199491086-1/qualification/comparison-b.json`

The original suite `34b9b11daef08406e3d793d82fa8846411132348` and plan `7f9684cf3bfddba77d13088676cb7c68db9b24a4` supply the fixed report schema, strict flags, and all 36 case names. The workflow verifies these complete source identities; the diagnostic imports only the unchanged artifact reader.

## Existing evidence remains scoped

The complete earlier diagnostic is `a10ce792bcb24b1214818088251c71c768afb577` (57,521 bytes, SHA256 `ce3d2b986aa3fa37350b9ed03c2e797d3b0dfae8069ffb344e9d7ae243971ebc`). Its full collection member is 30,195,011 bytes and console is 40,703,876 bytes, both above the fixed 16 MiB member limit. The earlier **FAIL_RECOVERY** is preserved.

The new input carries only the three already recovered suite status/identity projections from that diagnostic. Those local PASS results explicitly performed no cross-backend comparison. These suite members, the collection report, and console are not selected again.

## Boundaries and output

The executing reader remains byte-identical `2fd7bcea3c30ba746fff9f87ed862cd00a0658da`. Its original nine-field run/job/head/workflow/artifact/name/size/digest tuple and every limit remain unchanged: 16 MiB per member, 64 MiB attempted selected bytes, 128 MiB reserved HTTP reads, and 256 HTTP attempts. Failed attempts remain charged. Original reader self-controls still execute before HTTP.

Both comparison roles are required. If either is absent or refused, the unchanged reader fails and preserves complete selection metadata. A subsequent unconditional diagnostic step, gated only on successful source admission, records that absence or refusal. A successful diagnostic projection never changes the reader's failure or the old full-collection failure.

When complete comparison files are recovered, the diagnostic preserves all 36 original stored equal flags per side. For original unequal rows, it locates one display difference while retaining the complete original comparison members and identities. It does not replace original stored verdicts, introduce tolerances, or claim original collector success. Even two passing comparison reports do not prove final retention or workflow success.

The source step compiles all four involved Python files without executing the original suite/collector. Six focused controls cover fixed admission, extra-selector rejection, unchanged member cap, required comparisons, actual in-memory ZIP absence metadata, and faithful projection of synthetic stored pass/fail verdicts. They are source-only CPython controls, not native or Torch evidence.

The workflow runs one first-attempt-only job, with a 600-second reader deadline and a 30-second kill bound inside a 12-minute step, a separately bounded 120-second diagnostic, and a 20-minute job limit. Complete and partial outputs are uploaded even on failure. The original comparison files stay in `recovery/`; the compact result is `phase/original-comparison-phase.json`. No recurring schedule or manual dispatch is installed.

## Publication

All five files in this batch are new relative to `0bc78dacd4bbdfdf3d98d4aa300c681b8ebf0db0`; their inverse is removal of those new paths. Existing readers, inputs, suites, plans, original reports, and qualification workflows are unchanged. The roster lists complete identities and existing dependencies.

Current preparation used complete source reads and hosted JavaScript identity checks only. Real CPython controls, HTTP recovery, and original-member observations remain pending execution of this workflow by the root agent.
