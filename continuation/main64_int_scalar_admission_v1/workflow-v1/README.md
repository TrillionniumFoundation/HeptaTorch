# C4 integer scalar SOURCE workflow candidate

This is a SOURCE-only, unactivated GitHub Actions candidate. The four frozen C4 admission files are unchanged. The proposed canonical path is .github/workflows/hia-int-scalar-static-source.yml; only the root publisher may place or activate it. No run, job, actual capture or reader entry is created by this package.

## Complete source and checkout

The sparse checkout contains 31 paths: 28 fixed SOURCE files, the separate C4 input and runtime roster, and the proposed canonical workflow. The inline preflight reads all 30 data/source paths in full, totaling 1,271,221 bytes. The 28 SOURCE files total 1,242,517 bytes and include 24 Python files; this inventory is not a compile or test count. The input is 10,202 bytes and the roster is 18,502 bytes.

The preflight retains the original framework's complete whole(pin) physical-read helper, including its real newlines, no-follow file opening, stable metadata and full byte/hash checks. It verifies the exact input, roster and two program pins, all source paths and all full identities before running either program. Its success output is one plain diagnostic line. There is no independent preflight JSON or supervisor receipt.

## Execution boundary

The future job uses CPython 3.12 with -I -S -B and optimize zero, contents: read only, the original fixed checkout action, the exact github.sha checkout and source-package working directory. Both programs and their preflight/output-processing overhead share the original 120-second timed shell with 10 seconds of forced-cleanup grace. The job limit is six minutes. Checkout and the SOURCE step retain their original three-minute step limits. These are hard failure limits, not a promise that every stage maximum fits.

The source checker freshly loads the verified original C3 static tool with its own fixed C3 input and retains the full C3 report explicitly as C3. It then performs the independent C4 insertion, AST, client14 and compile checks. Neither a client module, donor transform nor native program is imported or executed. The finite program runs four SOURCE-contract tests and four isolated-method tests. Its eight methods, complete report fields and scope are fixed by the unchanged admission input and contract.

## Original outputs and failure propagation

The checker prints its original four-field pointer. The workflow whole-reads REPORT.json with stable physical metadata, emits a seven-field lossless envelope containing all original pretty report bytes, and then checks the checker exit status and the exact 36-field C4 report, including its complete 28-field fresh C3 report. Finite execution starts only after that gate.

The finite command forwards its stdout unchanged through tee into the fresh FINITE.stdout file. Its original unittest stderr remains unredirected. Both PIPESTATUS values are captured immediately. The workflow then whole-reads FINITE.stdout, emits its seven-field lossless envelope before interpreting the result, and checks both program and tee status plus the exact 27-field finite report, eight methods and zero bad counters. A complete SOURCE report therefore remains emitted if a later finite test fails, and an available complete failed finite report remains emitted before its nonzero status is propagated.

This workflow adds no artifact upload. The temporary original files and complete console envelopes are the available outputs; durable remote preservation requires a later root-owned complete terminal capture. It does not invent independent stderr files, PID, EOF, cleanup or S.execute receipts. Missing, partial, oversized or timed-out output stays failed or incomplete and is not replaced by an INDEX or a synthesized successful result.

## Two MiB gates

The new workflow explicitly limits each raw REPORT.json and FINITE.stdout body to 2,097,152 bytes, and independently limits each serialized lossless envelope to the same size. These are per-body and per-envelope gates, not a combined console limit. The fixed new C4 checker also caps its report before writing.

The parent 84ca framework had no explicit two-MiB assertion in its REPORT envelope script and did not envelope finite stdout. The old 2449 C3 checker contains no explicit report-size cap. The additional explicit workflow raw/envelope gates and the FINITE.stdout envelope are changes made here; they are not attributed to the parent framework.

## Rejected draft and complete derivation

The first unactivated candidate 3f5e1b6e incorrectly flattened the original whole(pin) helper into one physical line during source extraction. Both peers identified the invalid Python source before execution or publication. The old candidate and checkout descriptor are preserved under before-preflight-LF-fix/. PREFLIGHT-LF-CORRECTION.json records their complete bytes, the exact one-region forward/inverse correction and the three resulting checkout descriptor changes.

The corrected candidate 2895982c restores the exact original helper's 26 newlines and YAML indentation, a single 286-byte increase. The earlier author comparison checked against the same flattened extraction and therefore did not detect the defect. The final direct SOURCE review compares the corrected helper against the original 84ca source region itself. No Python parser, AST, compile, fixture, candidate or workflow was run for this review.

The complete physical derivation records eight original-to-final workflow replacements, full forward and inverse reconstruction, the complete inline source regions, exact checkout unions and output contracts. Logical derivation identities are not standalone Git blobs; use only the listed physical parts and their manifest.

## Qualification

All candidate, Python, AST, compile, fixture, native, Actions, reader and actual calls are zero. The root and independent peer must review the final package before activation. Any future passing SOURCE/finite result has only its declared SOURCE and isolated-method scope; it cannot qualify production SOURCE/cold, a native image, numerical behavior or formal acceptance. Formal acceptance remains HOLD0/17.
