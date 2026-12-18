# Published Make entry for the complete-checkout 3395 candidate

The new unified3395-source target reconstructs the source. unified3395-runtime executes that producer first and then the exact paired native entry, with separate fresh output directories. The original Makefile is recovered by removing the two added output variables and this target block; existing targets and defaults remain unchanged.

H job 1a2876bbb01-774e-434a actually executed GNU Make dry runs for both new targets, including -j4 and explicit path overrides. The resulting tokenized commands exactly matched source production followed by native compilation. Both original process streams and the complete 4573-byte report are retained. This validates command wiring, without claiming a native compilation occurred in the dry run. The source and native entry executions have separate records.

A direct SSH status read timed out after execution. The original same job was subsequently observed through retained native read operations; authoritative state is succeeded, exit 0, with complete durable output. The immutable original SDK payloads were checked against their complete SHA-256 before interpretation. There was no job replay.
