# Scalar source compaction candidate v1

This isolated candidate replaces exactly two complete HIA functions from the fixed twelve-function Scalar extension. The other ten functions, including default-state mutation, command error packing and reply validation, remain byte-for-byte unchanged. No production profile, native image, Owner implementation, resource cap or qualification count is changed.

## Actual source observation

The complete source abstract checker V2 executed in a functions V8 isolate in 0.223 seconds. It parsed all twelve original and candidate functions, validated local register and edge types, checked both directions of the complete source inverse, and admitted all 738 Cartesian boxes. The type function covers all four independent u64 arguments (450 boxes, 2^256 values). The default command covers five padding words, argument word 2, opcode and current dtype (288 boxes, 2^512 values).

The default command retains the same ordered calls to the unchanged full address adapter: indices 3, 4, 5, 6, 7, followed by index 2 exactly when all five padding words are zero. Buffer identity and the entire u64 record position are shared arbitrary parameters. This establishes equality of reads and fault prefixes under the same immutable buffer and unchanged getr; it does not assert that every record address is accessible.

Four complete-source mutants were actually refused: strict unsigned boundary, rejection of complex high words, ignored padding word 7, and swapped reads 4/5. Each complete mutant source and first counterexample is retained.

The source has 12 functions before and after. Blocks decrease from 46 to 34 and instructions from 219 to 215. These are source counts, not measured machine-code savings. No native compilation, linker retry, Torch execution, process exit/EOF or aggregate resource admission is claimed for the V8 observation.

## Artifacts and replay

PROVE_COMPACT_SOURCE_V2.js exports proveCompactSources and hashesASCII for Node. Pass the full original source, candidate source and COMPLETE_TWO_FUNCTION_INVERSE.json as exact strings. Their fixed Git identities are required. The entire 2,463,008-byte proof is divided into 13 ASCII parts; proof/PARTS.json pins each part and reconstructed full identity.

The first checker had a syntax error before proof execution. Its full source and actual failure terminal are preserved. CHECKER_COMPLETE_SYNTAX_REPAIR.json contains the complete before/after source and single missing closing-parenthesis repair. The HIA candidate was unchanged.

Original formal runtime and readback evidence remain bound to the old f16eca image. A future combined image requires its own unchanged-budget fresh build, machine and live Owner gates. Global qualification remains 0; the existing two explicit-profile declarations are unchanged and are not additive.
