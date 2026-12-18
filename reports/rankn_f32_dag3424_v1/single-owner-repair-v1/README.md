# Single-Owner HIA repair

The fixed native compiler rejected the original source at unit43 after 44 successful compiler processes. The complete failed unit contains one ordinary call that supplies the identical mutable Owner twice to ranknf32dag_run. Its fixed compiler source rejects duplicate mutable arguments before call lowering.

This repair removes the redundant Owner parameter, nine duplicate block parameters and ten duplicate CFG edge arguments, then rebinds three buffer operations to the retained Owner and updates the sole caller. Both affected functions belong to the 30-function HIA extension. All 3,422 other source functions and all original 3,394 argument/result/effect ABIs remain unchanged. The complete aggregate is 11,231,517 bytes / a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94.

The independent reviewer parses the complete failed/repaired units and appended regions, proves parameter-elimination equivalence for the sole aliasing call, and checks both whole-string inverses. Root re-execution matches its entire output. The compiler's ownership rule and all budgets are unchanged. The private run ABI changes from nine arguments to eight, so source partitioning and native objects must be regenerated from this candidate. Prior fe13 execution results remain historical evidence, and actual repaired-source execution is pending.
