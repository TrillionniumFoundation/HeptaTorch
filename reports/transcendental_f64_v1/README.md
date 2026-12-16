# HIA binary64 exp, log, sigmoid and tanh

The 2448-function candidate extends the complete 2436 source. Public dtype4 unary operations12–15 execute new HIA arithmetic. Ten emitted scalar helpers and two tensor/dispatch adapter functions retain the whole original unary implementation under an alias; all other 2435 parent functions are byte-identical. The tensor adapter preserves the original allocation, layout, ownership, unsupported-autograd and transaction machinery through four counted edits with a whole-function inverse.

The retained ARM optimized-routines and Sun/OpenLibm sources, tables and notices are stored in full with exact byte identities. The implementation uses the existing software binary64 arithmetic and FMA primitives and adds no external math dependency. This source-and-build report does not qualify their entire IEEE domain.

Both cold compilations completed with the fixed HIA compiler and image16 linker: 2448 functions,45 units,46 native compile/link processes each. All142 final product identities match. The complete original build reader was derived through counted whole-source inverse edits and read382 complete inputs,9 reports,284 paired products,92 native processes and4 coordinator processes. Original source, process and product predicates remain enabled.

The complete ReLU776/fifteen-unary numerical gate is separately versioned in tests/f64_transcendental_relu776_v1. Its execution and qualification records are separate from this build-only publication. The old2350 F64 exp refusal remains preserved as FAIL. Full PyTorch, autograd for these new F64 functions, arbitrary rank and general IEEE numerical equivalence remain open until their corresponding actual reference and native gates pass.
