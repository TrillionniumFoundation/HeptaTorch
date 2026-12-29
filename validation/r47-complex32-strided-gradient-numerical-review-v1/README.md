# C32 strided-gradient arithmetic review

This packet records a finite numerical review in the functions JavaScript isolate. It does not execute the original Python VM, a host process, raw memory, address helpers, typed load/store, or the whole strided function. All corresponding qualifications remain open.

The complete old/new function and inverse are embedded in INPUTS.json. The candidate's pure complex_element block is interpreted until its jump to store_element, using the complete pinned arithmetic helper bodies. The independent specification adds exact integer multiples of 2^-24 and finds the nearest binary16 value by binary search, with ties choosing the even encoding. Exact NaN policy is checked separately from IEEE quiet-NaN classification.

REPORT.json contains the actual result, finite populations, named boundary examples, mutations, and limitations. EXECUTION.json records only isolate wall time, not host CPU time. PROVENANCE.json binds every helper and original Git source. TABLE_INDEX.json binds all 24,282 arithmetic records in seven ordered parts; dispatch and unchanged-path regression tables are separate.

Reproduction uses the three JavaScript function expressions in EVALUATOR.js, SPECIFICATION.js, and REVIEW.js. Evaluate each function expression and call runC32NumericalReview(INPUTS, makePureArithmeticReview, binary16Specification, pin), where pin returns exact UTF-8 byte length and SHA-256. No source files or host processes are needed.

Observed result: 30,427 F16 lane comparisons, zero numerical or quiet-NaN mismatches; 259 dispatch comparisons; 324 unchanged real/half-path comparisons; six arithmetic mutations detected. This is finite arithmetic evidence, not an exhaustive test of all operand pairs or a whole-strided execution result.
