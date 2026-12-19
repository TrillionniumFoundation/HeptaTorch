# Adam binary64 defaults and group payloads

This component closes validation and exact word transport for binary64 Adam
options. It adds `adam_scalar64_word`, `adam_scalar64_defaults`,
`adam_scalar64_group_payload` and `adam_scalar64_resolved_word` in HIA.
It retains all eight original runtime dependency bodies, including the
original overflow-safe `optimizer_payload` range/alignment gate.

## Actual native result

`native-v3` compiled two HIA units with the fixed ABI3 compiler and linked
them with the fixed entropy-session linker. Both independent generations
produced byte-identical objects and a byte-identical executable. All seven
child processes exited 0 with complete stdout/stderr and empty stderr.

The complete frozen corpus has **467 cases: 283 accepted and 184 rejected**.
Every 96-byte reply agrees exactly with the independent Python float/byte
oracle. A second review recomputed every response using JavaScript binary64
comparisons, DataView and exact BigInt words; it also matched all 467 native
and reference replies. The corpus was frozen before native execution and
was unchanged throughout all three compile attempts.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| Payload HIA | 13,561 | `727f28ae70d435d373d6ab2b1e6491ba92240307554ad7d8eaed8498ff5ac3b5` |
| ABI3 wire HIA | 3,672 | `4f040b1621ce10c0fa3cb11d600c32c4ff866477914cd8f8e365d5c0cdb6c019` |
| Frozen oracle | 457,213 | `74d125501f838d4091fca73647a56661d622fdb37ffa88a1fbe453bb2c89c81d` |
| Native executable | 28,672 | `5245fb5211c3b61fafd3434396ced0900186d0e5ae73ebead275355118abec1e` |
| Complete native report | 299,677 | `44c0ec3f63923db4f258386eab254413034f7d5a71224bf211dc99c17425935b` |
| Native response | 52,304 | `4df784c0204650afd168b02e5daeff1bfe457706dabb606401b9be5a5d8deacb` |

The longest decoded native stack path is 9,472 bytes. The original frame,
link, 8 MiB native stack-map, 32 KiB process-stack, address-space, CPU and
timeout limits were unchanged.

## Contract covered

The corpus covers all 128 combinations of the seven option-override bits;
defaults and overrides for learning rate, beta1, beta2, epsilon and weight
decay; flags and reserved words; signed zero; subnormals; adjacent binary64
values below one; infinities and NaNs; inherited words; parameter counts
through 4,096; truncated buffers; unaligned, out-of-range and maximum-u64
offsets; unused nonzero override slots; and preservation of a prior error.

Legal binary64 options retain every bit. The helper never narrows them to
F32. In particular, beta values below one which would narrow to F32 one
remain distinct and valid. The resolved-word helper is private: its caller
must first admit the complete defaults/group payload and a field in 0..7.
The ABI3 fixture exercises that ordering and emits no partial option words
when validation fails.

## Evidence and reproduction

`source/` contains the complete current source package and frozen input
lock. `evidence/complete-originals.tar.gz` preserves every file from the
two failed initial compiles, both initial source revisions, the successful
paired build, native streams and the exact compiler/linker binaries.
`evidence/complete-originals.json` pins every original file and mode.
The initial compiles exited 2 with empty streams; those failures remain
failures. The final revision uses function-wide unique SSA identifiers and
repairs the renamed `bit.and` opcode introduced in the second revision.
The independent expected corpus and validation bounds were not changed.

After extracting the original toolchain, run the unchanged source package
from a path with at least four parents, as required by the original
`portable_input32.py` module:

```sh
python3 -I -S -B source/qualify_payload.py --toolchain native-v3/toolchain --output new-native-run
```

`assemble_payload.py` reconstructs the component and proves the complete
group-payload inverse: only its function name and the option-validator
callee differ from the original body. The existing legacy Adam entry
functions are not replaced by this component.

## Integration still open

This result qualifies the payload component only. A versioned public
optimizer wire format, persistent optimizer format, configuration dispatch,
binary64 bias-correction powers and full Adam/AdamW update validation remain
separate work. It does not qualify original14 Owner/Storage/Version,
original35, or the full PyTorch rewrite. Formal declaration, derivative and
subsystem acceptance remains on HOLD.
