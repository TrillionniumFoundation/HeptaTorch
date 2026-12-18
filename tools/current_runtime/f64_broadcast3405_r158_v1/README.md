# F64 leaf broadcasting candidate 3405

This source increment adds broadcast-gradient reduction for add, subtract, multiply, and divide when the requested operands are ordinary F64 leaves. The new broadcast domain has positive dimensions, rank at most four, and at most 256 elements in each input and output. Existing same-shape routes and complete leaf, Saved, Version, layout, and release helpers retain their original bytes.

Three original bodies change and five complete helper functions are added. The entire 3f534 parent is recoverable byte for byte; 3,397 original bodies are unchanged. The original source gates actually passed for all 3,405 functions, 37,169 blocks, and 157,476 instructions. The new sum-to path follows the frozen fixed215 upstream ordinary-tensor shape reduction and uses the existing scalar arithmetic and leaf accumulation helpers.

The complete source package, original-function inverses, provenance, terminal record, and source archive are under reports/f64_broadcast3405_r158_v1/source. Native cold builds and actual fixed-reference differential tests are still required before numerical qualification. No prior population or default runtime qualification is transferred.
