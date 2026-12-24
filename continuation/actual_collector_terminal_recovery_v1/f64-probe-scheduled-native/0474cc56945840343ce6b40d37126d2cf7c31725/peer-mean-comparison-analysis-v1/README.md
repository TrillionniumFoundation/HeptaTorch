# Lossless analysis of the six original mean comparisons

This package prepares a diagnostic analyzer for the original run 51486147435, native job 159119817955, head 0474cc56945840343ce6b40d37126d2cf7c31725. No actual six comparison report has been read by this package at construction time. The recovery runs and all actual acquisition remain under the root agent's control.

## Fixed original producer contract

The analyzer completely reads eight fixed original bodies: core suite, public suite, both plans, both actual fixtures, and both actual drivers, totaling 752,475 bytes. The core suite is the original 47,754-byte a6328cca962eea610459cc7da4adf4f5d5d81a62 body. The public suite is 9c058d0cbab01022a78bfe49ce3e295ab3172ca0. Each fixture must bind its real suite, plan, and driver. Complete original comparator, float-word projection, snapshot, and collector function identities are retained in analysis-contract.json.

The required original files are:

| Role | Original comparison rows | Public call form |
|---|---:|---|
| core_mean/a | 71 | none |
| core_mean/b | 71 | none |
| public_mean_tensor/a | 75 | tensor |
| public_mean_tensor/b | 75 | tensor |
| public_mean_functional/a | 75 | functional |
| public_mean_functional/b | 75 | functional |

The top-level population is 442 rows. For each public report, outer rows 4 through 74 must match the 71 rows in complete_original_AD_comparison, with exact names, values, types, and numeric lexemes. This checks 284 nested aliases. The inner ordinal remains 0 through 70; the corresponding outer ordinal is 4 through 74.

Each original schema, complete field set, ordered case name, integer ordinal, local PASS row, boolean equal field, and final PASS/FAIL state is validated. A diagnostic result never changes the stored original verdict.

## Exact values and original bytes

The parser does not decode integer tokens through JavaScript Number. It retains their original lexemes and uses BigInt for exact integer comparisons. It also reproduces the original Python JSON-value equality for bool/int/float combinations; an exactly integral floating-point value is compared to the exact integer it represents. No tolerance is used.

The result contains every unequal scalar or empty-container value with its native and Torch JSON pointer, exact original JSON token, UTF-8 byte range, and type. A missing leaf is distinguished from an existing value. Container-kind changes are recorded separately; equal children under different container kinds do not become invented missing values. Different lexical representations that compare equal under the original Python predicate are retained in a separate list.

All numeric token lexemes are preserved in a complete census. All present IEEE/logical/storage hexadecimal strings are retained with their paths and original ranges. Signed-zero words remain distinct bit strings. Per-row references include the identity and byte range of each complete original native and Torch subtree.

The original float_words function intentionally projects NaNs to a class-only comparison object. Raw NaN payloads live in the original observation reports, which are outside these six comparison files. The analyzer marks that boundary and never reconstructs a payload absent from the comparison. It makes no CPU, AVX, threading, or numerical-implementation causal inference.

## Actual input API

1. Read the complete analyzer and analysis-contract.json by their immutable pins.
2. Read every body in contract.sources, preserving that object's role order.
3. Reconstruct the six complete original raw strings from the root-retained immutable parts.
4. Root creates a new immutable actual-input manifest after all original identities and receipt mappings are available.
5. Call the pure analyzer:

    const create = Function("return " + analyzerRaw)();
    const engine = create(H, contractRaw, sourceBodies);
    const result = engine.analyzeActual(actualInputPin, actualInputRaw, sixRawBodiesByRole);

sourceBodies is an object keyed in the exact contract.sources order. sixRawBodiesByRole is keyed in the six-role order shown above. Values are complete original UTF-8 strings, not parsed or re-serialized objects.

H.identity must compute the full UTF-8 byte length, Git blob identity, and SHA-256. The analyzer performs no network I/O and never asks for an aggregate original blob, log, artifact, or storage object.

The pending template has a deliberately different schema and null original identities. It is not executable actual evidence. The new actual manifest must contain only schema, evidence_kind, original_run, analysis_contract, and reports. Each report binding contains role, original_identity, original_relative_path, and retention. Retention contains the fixed original receipt pins and explicit completed-read facts.

The immutable root input manifest is the trust boundary for the original a/b file mapping and run provenance: comparison bodies do not independently identify their cold side. Root must obtain expected identities from original retained receipts, rather than compute expected identities solely from the supplied report bytes. The analyzer verifies each entire raw body against those bound identities and preserves the provenance pins; it does not fetch or independently review the receipt bodies.

The analyzer has explicit new diagnostic budgets: 64 MiB per complete report, six such reports in aggregate, depth 256, two million JSON nodes per file, and 4,300 characters per numeric token. These are analyzer limits, not claims about an original producer limit. A violation stops analysis without silently truncating data.

## Synthetic controls and complete replay

Sixty explicitly synthetic hosted controls have executed. The complete positive synthetic set exercises all 442 rows and 284 nested aliases, with 58 intentionally unequal rows, 58 unequal leaves, six container-shape differences, and 24 equal-value representation differences.

The controls cover adjacent integers above 2^53, unsigned 64-bit values, int/float rounding boundaries, bool/int equality, signed decimal and IEEE zero, subnormal decimal values, JSON pointer escaping, UTF-8 byte offsets, duplicate decoded keys, invalid or nonfinite numeric tokens, depth/token limits, exact schemas and case order, forged equality or PASS fields, wrong public call forms, wrong nested aliases, missing original values, identity mismatch, and synthetic/actual evidence mixing.

The full 3,192,101-byte synthetic analysis is retained in eight ordered parts, at most 400,000 bytes each. Its aggregate blob was not created. Read the parts through synthetic-positive-analysis.complete-manifest.json; do not GET the computed aggregate identity.

The sealed review entry is:

    await verifyMeanComparisonAnalyzerCandidate(H, IO, candidateReviewInput)

It whole-reads 21 input bodies totaling 4,018,431 bytes, re-executes all sixty synthetic controls, reconstructs all eight retained synthetic output parts, and compares every generated byte. The sealed run passed 64 additional review predicates; the complete synthetic output and control summary are byte-identical to their retained versions.

## Publication and qualification

All files are new immutable candidates under this namespace. The eight original source paths were independently verified at base 4490a1312c41355eab27e15e02a7783d481b453d / tree 4ada7cd38ffb2a1cc25b53abb3db8f337619ac44. Their three identities were verified from complete body reads. Git tree metadata supplied the existing blob IDs and modes, not byte-size or SHA-256 evidence. This new namespace was absent at that base.

No original HIA program, Runtime, suite, plan, numerical population, assertion, or qualification gate was modified. No actual numerical or native qualification is granted. The root agent remains the sole ref publisher and actual log/artifact acquisition authority.
