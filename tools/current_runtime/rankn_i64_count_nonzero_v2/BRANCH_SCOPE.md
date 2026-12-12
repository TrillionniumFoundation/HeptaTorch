# Exact empty-output and source-v2 diagnostic scope

The six HIA function bodies, outer dispatcher and complete 1,451-function aggregate are identical to the frozen source-v1 candidate fdc418d0e7954a421cbc15e4d47623148ad25affcfa93d91ec68bdb2ac962621. The original failed SOURCE job 1a26b26a5ea-10ced-f8d4 remains failed with its complete 0-byte stdout and 2,754-byte stderr.

The failure was serialization of the original parser's set-valued diagnostic after the first source variant's checks. Source v2 adds a tagged, reversible encoding of every actual parser field and explicitly decodes a JSON roundtrip back to the complete original Python diagnostic. No function definitions, types or fields are dropped. The original 20 source variants, 40 identity refusals, full parser, 28 units and 600-second / 200% CPU / 4 GiB source budget remain fixed. None of these source checks is a numerical or native pass.

In the new fill function, both descriptors and I64/noAD admission precede the empty-output branch. That branch additionally requires input_count == 0 and returns; it does not execute the subsequent nonempty-output Storage-capacity, distinct-Storage, zero-offset and canonical-stride checks. Fresh Tensor/Storage/Version ownership for that branch comes from the unchanged constructor and complete descriptor creation/validation sequence. Own native and pure gates must still observe all 17 fields, actual Storage identity and Version independently for every empty output. The actual fixed Torch reference observed these fields; that observation does not qualify this candidate.

This document narrows the description of the empty branch without altering any HIA implementation, fixed reference, expectation, transaction guard or ownership rule.
