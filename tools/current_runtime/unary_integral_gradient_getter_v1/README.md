# F64 unary and integral-gradient getter composition

This frozen candidate combines the already tested F64 ReLU/sqrt change with the integral and boolean empty-gradient getter. It preserves the four binary bodies and five binary helpers, all five unary bodies, and the two complete unit 05/07 function relocations. Only gradient_get_public and unit 24 change relative to the unary parent.

## Exact scope and actual results

- Runtime: 11,948,811 bytes, SHA256 5fa7a431d3910238cb38392f2938768c965baab98aa10c44e66542afcdb90018.
- Native ELF: 13,869,056 bytes, SHA256 a4b6bc87a5eac31c2858b5a860cbf42dc331bd556eb543897f309f2ba77fdad4.
- 3,757 runtime functions; 31 units; 32 fresh compiler/linker processes, all exit zero. No reused objects.
- External calls: 32,560 / 32,768. All 14 original resource limits remain unchanged.
- Unchanged unary 7, retained-layout 4, mean 41, scalar-view 6, and prior 168 tests: 226 / 226 PASS.
- Additional integral-gradient queries 26 / 26; lifecycle controls 6 / 6; binary 32 / 32 plus 12 / 12 controls.
- Selection: 108 / 114 plus 29 / 29 controls. The six existing F64 nested-view cases remain genuine forward status-5 failures. The matrix process exits 1; no expectation is waived.
- Additional ROOT matrices ran 219 native sessions and 5,530 complete frames. These are new physical executions, separate from previous images.
- No Torch process ran during this composition. Previous finite Torch observations remain separately identified.

The six unresolved cases are float64_select_transpose, float64_select_offset, float64_select_overlap, float64_narrow_transpose, float64_narrow_offset, and float64_unbind_transpose. source33, original35, default promotion, and full PyTorch compatibility remain false. The separate IEEE peer comparison also retains two Saved-error prefix differences; this composition does not change opcode-57 error commit behavior.

## Complete recovery

The content-addressed XZ container retains all 3,422 complete files (172,986,610 bytes) from the actual cold build, all frozen tests and raw frames, the original and adapted ROOT runners/profiles, H process requests and authoritative terminal streams, source generators, all candidate and parent source units, compiler, linker, builder, and stack inspector. Identical contents are stored once; every original path, byte length, SHA256, mode, and recorded physical identity is retained. All 253 registered input records map to complete archived members.

Run with Python 3 on Linux:

    python3 -I -S -B verify.py --restore /absolute/new/recovery --rebuild-source

The reader verifies the complete public manifest, all encoded parts, the single CRC64 XZ stream and EOF, the complete tar, every content object, every reconstructed file and mode, and all registered input mappings. The optional source step executes the published generator and materializer on the recovered frozen inputs and compares all 33 source/manifest products byte for byte. It does not rerun native tests or reinterpret old physical ledgers as new ones.

Recovered files are below recovery/restored/cold-v1 and recovery/restored/root-matrices-v1. New restored physical identities are recorded separately. The generator proves exact six-body composition and inverse to the complete 108770 binary parent and checks that applying the getter before or after the five unary bodies produces the identical final runtime. The materializer preserves all complete unit inverses and original limits.

## Reproduction boundaries

The original controller source/run_successor_h.py documents the exact source admission, cold command, test arguments, and time budgets. Its historical absolute input locators are preserved; for a new machine use the recovered complete inputs and explicit new output locations. The archived original builder is unchanged (7cf05655...). The compiler and linker are Linux x86-64 binaries and need a matching host ABI. The operating system and Python standard library are external execution prerequisites, not claimed as a captured full machine image.

The original frozen ROOT tests were adapted only through exact image/source/path identity substitutions, with whole-file inverses in evidence/root-matrices-adaptations.json. Their assertions, numerical expectations, case counts, and original limits are unchanged.

Parent source packet: 50ddad0ad929fa2fe767f36656bf25d360955563, tools/current_runtime/f64_relu_sqrt_ad_v1. Its earlier failing unary iterations are preserved there; this packet captures the complete new fusion execution.
