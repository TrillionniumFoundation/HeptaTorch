# Independent shared Adam entry source relation

The frozen JavaScript checker actually completed in functions V8 in 5.254 seconds. It reads both complete unit28 sources, the complete source relation, and the complete original unit00 containing so_data_base. The 27 proof parts reconstruct 5,129,168 bytes with SHA256 78cbb78b8c54741dbf04283375fd90631a259abe5e16ebdf5d6d1337d5860776.

All 156 original entry blocks are compared with arbitrary typed block parameters. The three public wrappers preserve the original four-buffer signature and pass literal mode 0, 1, or 2 by value. Every outgoing original edge preserves that mode; all 62 shared blocks are covered. Calls, buffer operations, and checked operations remain ordered symbolic events, preserving their callee, arguments, result types, and HIA-level first-trap order. This relation allows arbitrary buffer aliasing under the same primitive and callee contracts.

The two so_data_base calls in so_state_migrate are expanded from the entire actual original unit00 definition. That body consists of four total modulo-u64 arithmetic operations. All six migration blocks have identical symbolic expressions, ordered effects, and control after expansion.

Four complete mutated unit sources are present in the proof, with complete function inverses and actual refusal results: wrong public mode, mode reset on an original edge, a new read before the original bounds check, and a wrong inline multiplier. Each is refused by the same complete unit relation checker at its intended semantic gate.

The helper is physically exported. This review covers the three original fixed-mode public entries; arbitrary external calls to the helper are not qualified. New native call frames, stack requirements, machine ABI, compiled bytes, linked image, and aggregate resource admission remain separate gates. The separate Python reviewer for both entire runtime bodies and the whole 112-file package is prepared but has not executed. No native or Torch process was rerun, and qualification counts remain unchanged.

To reproduce the source proof in Node, load CHECK_WHOLE_UNIT_SYMBOLIC_V1.js and call proveSharedUnitSources with the four complete UTF-8 inputs in V8_INPUTS_V1.json. Serialize BigInt values as decimal strings using JSON.stringify's replacer before comparison with the concatenated proof. The CommonJS export exposes only hashesASCII and proveSharedUnitSources.
