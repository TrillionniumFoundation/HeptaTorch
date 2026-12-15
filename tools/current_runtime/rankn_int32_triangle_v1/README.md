# Native signed Int32 tril/triu source extension

This package extends the existing opcode 60010, version 1, actions 1 (`tril`) and 2 (`triu`) with dtype 7 (signed Int32). It applies only to the exact, independently reconstructed 2384-function binary/triangle-AD source composition. Four new functions produce a 2388-function source candidate. Function totals describe source composition, not completed PyTorch contracts.

## Native implementation

The existing public triangle command retains its entire frame validation, version/action checks, reserved-word checks, handle publication, response format and error predicates. Its two changed callees select a private lookup and a private dtype dispatcher.

The private lookup is a complete copy of `rankn_repeat226_lookup`. It preserves public-handle lookup, storage/descriptor validation and error paths. A new admission dispatcher routes only dtype 7 through the already derived `rankn_int32_fill_views_admit`; all other dtypes call the complete original `rankn_views_admit`. The complete current private policy is checked against its full current-parent original, including both existing legacy and index admission bodies.

The private tensor function is the complete original `rankn_triangle60010_tensor`, with only its declaration and output constructor changed. It selects the already existing `rankn_triidx32_make_descriptor`. The complete original five triangle functions, including the signed-diagonal mask and strided fill loop, remain unchanged except for the public command's two callees. The complete original tensor still handles all six original dtypes.

The original fill loop obtains the source and output widths through the existing dtype-width function, which already maps dtype 7 to four bytes. It loads selected raw words, writes zero for masked positions, and uses the complete unchanged raw store. The original Bool normalization is selected only for dtype 1. No floating-point conversion is introduced.

## Explicit domain

- Signed Int32 input and output; no gradient state or history.
- Rank 2 through 64, with the original lower-rank refusal and complete current view-admission policy.
- Signed 64-bit diagonal words, with the original exact lower/upper mask.
- Full 64-bit dimensions and strides; raw data words are 32 bits.
- Independent contiguous output, original checked offsets and storage-span validation.
- The inherited nonempty element limit is 16,777,216. Empty geometry still runs the original checked stride construction.
- All inherited ownership, publication, transaction and rollback mechanisms are retained.

This does not add Int32 autograd, arbitrary PyTorch layouts or a Python frontend.

## Whole-source validation

`source-edits.json` records the complete original five-function triangle container, the complete original lookup, three full function inverses, the whole original clone-store to raw-store derivation, the existing private constructor, all current input-policy sources, and complete checked count/stride/storage helpers.

`patch.py --output FILE` validates every source byte and runs eight mutation controls plus all seven existing unary source controls. Its parent mode additionally checks the complete actual 2384-function inventory, every original body, all unchanged inherited functions, the entire candidate-to-parent inverse, complete SSA, function/block signatures, call resolution and transitive call closures.

The static receipt explicitly records `source_only=true`, `native_executed=false` and `runtime_qualified=false`. A source receipt does not establish numerical execution or transfer any ancestor acceptance. A full 2384 reconstruction, two independent cold builds with complete readback, the complete original six-dtype triangle matrix, new Int32 references, and original allocation-failure/recovery/lifecycle checks on the same final image remain required.

Full PyTorch rewrite acceptance remains HOLD: 0/2590 full native contracts, 0/688 derivative contracts and 0/17 subsystems accepted.
