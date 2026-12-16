# Native dtype argument binding

This additive source layer gives the two public dtype rules a native argument-status ABI. It preserves the complete 12 original HIA functions, the independent public 47-type enumeration, both original two-u64 exports, and every existing private Tensor dtype guard. Four scalar HIA functions are appended; three are new public SysV exports.

The native functions select positional or keyword inputs, normalize the four exact builtin type tags, enforce arity and left-before-right type checking, classify duplicate and unknown keywords, and delay dispatch until parsing has completed. A seven-argument bind export exercises the stock compiler's stack-passed SysV argument path. No Tensor, Owner, raw pointer, allocation, external symbol, or buffer enters these functions.

## Source and ABI

`arguments.hepta` contains the four new complete bodies. `exports.hepta` contains the entire original body plus that tail and the five-export header. `compose.py` reads all fixed original files, checks every complete function identity and direct call arity, and reverses the entire candidate back to the original exported program. The original C header is included without modification.

The return value is a u64 with a high32 status and low32 result or bound record. The original rule error numbers1–7 remain unchanged. Status8 requests the remaining keyword scan; status9 requests host dispatch;16–26 identify argument failures;255 rejects malformed native ABI records. The exact tag, field, and ordering contracts are in `source-contract.json` and `heptatorch_dtype_arguments.h`.

The host must classify object values in parser order. In particular, it can call the native binder with missing tags before object reflection to reject excess positional arguments, then with the second value still missing to finish first-argument validation before inspecting the second value. It must preserve original keyword insertion order, argument containers, object identities, and callback exceptions. Missing tags are not substitutes for present invalid Python objects.

## Qualification boundary

The source model checked151 classification/boundary values and15,606 complete builtin/dtype/form bindings and finished results against the unchanged original native rule bodies. Those are JavaScript source interpretation checks, not native, compiler, dynamic-loader, or PyTorch execution.

The existing frozen actual PyTorch run49742353136 contains30,186 public observations and60,372 ordinary calls before/after them. It remains the independent reference for a subsequent real frontend gate. Its wheel commit and the public source commit have separately preserved whole-file equality evidence; no reference outcome is generated from this HIA implementation.

The required runtime gate will independently compile this complete exported source with the actual stock native compiler, preserve both raw objects and compiler receipts, pass the objects through the already implemented pure HIA bounded ET_DYN linker, and invoke every export through actual C/C++ and an explicit transitional Python bridge. The original static/shared gates remain separate and unchanged. None of those new runtime results is claimed by this source package.

A Python bridge will still supply CPython object classification, error text, `__torch_function__` callbacks, and mode-stack ownership. This is an explicit transition layer. The stock compiler and bounded linker do not yet support the general external imports and CPython object operations needed for a pure HIA `PyInit_*` extension. The package therefore does not claim a production HIA Python frontend, complete dtype-object methods/properties, all Tensor dtype arithmetic, a general dynamic linker, or closure of either full public API contract. Production registry and acceptance denominators remain unchanged.
