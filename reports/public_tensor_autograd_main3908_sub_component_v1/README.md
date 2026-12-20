# Main3908 native Tensor subtraction — SOURCE component

Status: complete source component; consumer integration and actual native/Torch qualification remain pending.

The immutable production parent is `083f40522eb8d0913e22e1f9e035ec594739596e`, the full Abs 25-file publication. The three candidate texts in this package are stored under this report directory. They are not a replacement for the active package until the existing observers, raw-wire reader, source lineage, contracts, and workflow pins have been integrated.

## Native path and scope

The existing HIA request is public opcode 2, binary operation 2. Its F32 forward path reaches `f64_previous_binary -> scalar_binary -> subf`; its graph node is kind 2. The native backward path carries the upstream contribution to the left parent and `negf` of that contribution to the right parent, using the original broadcast indices and incoming-gradient accumulator. The full source cut contains 180 complete function bodies from 34 unchanged source modules, with typed headers, byte offsets, identities, call edges and the complete unchanged 26,483-byte Owner module. It explicitly lists 310 unexpanded existing callees and does not claim an entire transitive HIA closure.

`Tensor.sub`, `Tensor.__sub__` and `Runtime._sub` are the only added Python methods. The method requires live Tensor operands in one Runtime and sends `(2, 2, left_handle, right_handle)`. Native code owns broadcasting, arithmetic, graph construction and backward. Every one of the 72 prior method definitions, including both grad definitions and NativeError methods, is byte-identical. No scalar/alpha/reverse-scalar fallback, Python derivative computation, new retain target, selected-matmul provenance or Owner implementation is introduced.

## Complete fixtures

All 48 original autograd cases and the separate baseline 8 remain intact. Eight appended cases cover scalar ordering; signed-zero forward and signed upstream gradients; rank2 and rank3 broadcasting; untracked rank4; empty broadcasts; shared-operand cancellation/clear/replacement bindings; and incompatible shapes followed by backward after an intermediate wrapper is collected. The full candidate has 56 cases, 734 actions, 402 observations, 138 grad actions, 65 backward actions, 7 native refusals and 26 host refusals. Existing 6 native and 20 host refusals remain unchanged. The new None observations do not add intentional nonleaf warnings.

Every new expected binary32 value has an explicit complete hexadecimal representation. Raw JSON `-0.0` inputs are preserved: the appended data contains 31 such tokens. An initial host-store object serialization lost those signs; its complete old/new texts and correction are retained in history. No native or Torch process consumed that draft.

## Reproduction

Read `replay-input.json` and `replay.js` at their complete recorded Git identities. Compile the JavaScript text as a function and call `replayMain3908SubtractionComponent(packet, readBlobRawString, onEvent)`, where the callback returns complete raw text for the requested immutable Git blob. Serialize the returned object with `JSON.stringify(result, null, 2) + '\n'` and compare it to the complete `fresh-replay.json`.

The replay reconstructs the full additions, all three candidate texts, all 180 selected native bodies, the finite fixture source calculation and the component review. Each whole output is compared byte for byte with its original result. It uses only read callbacks. The recorded result has 65 complete source bindings (the identity helper is also embedded verbatim in the fixed input; 64 other blob texts were freshly fetched), 15,388,125 bound text bytes, 223 replay checks and 68/2045/913/217 complete constituent source checks. Read-roster slots are allocated before asynchronous reads, so completion order does not reorder the evidence.

## Qualification boundary

No Python compilation, native/HIA process, Torch reference, archived code, actual log, ZIP/TAR or prior payload was executed/read for this component. SOURCE fixture algebra is not a runtime oracle. The unchanged HIA/image identities remain fixed inputs; they do not qualify the newly exposed API. Existing warning controls, getw 326 guards, resource limits and native source are unmodified. Full consumer integration and supervised CI must precede any claim of new numerical or lifecycle PASS.
