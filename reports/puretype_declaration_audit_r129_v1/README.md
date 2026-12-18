# Pure-type declaration audit: source bridge and current-runtime evidence

The two selected immutable native schemas are `can_cast(ScalarType from_, ScalarType to) -> bool` and `promote_types(ScalarType type1, ScalarType type2) -> ScalarType`. They have no Tensor arguments, Tensor result, device, shape, out, or grad parameter. Their complete legal native enum domain has 48 values (0 through 47, including Undefined); the public dtype namespace has only 47 identities. NumOptions=48 is a sentinel and cannot be treated as an ordinary extra dtype.

The official source bridge compares the entire named files from target31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 against the actual reference wheel git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. All 25 complete files match by SHA256 and Git blob. This is a named-source bridge, not an assertion that the entire commits or binaries are identical.

The integrated3294 bodies are extracted from the complete source 10815705 bytes, SHA256 3b2556395ae1c4d8c032ad79805ade8920a5815e5d909fe5eac31af8444805a3, after exact reconstruction of all 3294 function bodies plus the original header. The dispatch supplement contains the full frame-family call closure. Its source scan found no literal 61100 or 61101 opcode constants. This source observation does not qualify a new implementation.

The first actual fixed reference records 11946 public-dtype and Python-boundary calls with complete original eleven provenance and full before/after custody. The successor source expands to 16554 calls by including both full 48 by 48 integer-enum products. Its source gate is passed; its real reference execution is separately journalled. Neither result registers a complete-contract verifier or changes a global parity count.
