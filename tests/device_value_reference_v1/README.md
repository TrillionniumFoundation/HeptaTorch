# Independent actual device-value reference

This package observes the fixed official CPU PyTorch 2.15.0 wheel through an independent C++ executable and an independently copied private Python interpreter. It does not load a HeptaTorch binary or use a HIA implementation, scalar model, expected error table, or previously reported success as an oracle.

## Complete requested populations

| Actual interface | Requested population | Retained observations |
| --- | ---: | --- |
| Release C10 direct descriptors | 21 types × 256 index bytes = 5,376 | Actual type, signed index, has-index, hash, string, lower/upper type names and supports-as-strided |
| Release C10 string parser | 1,784 distinct complete byte strings | Actual returned descriptors or complete original exception fields |
| Public Python device calls | 43,688 | Full recipes, materialized argument types/values, ordered keyword arguments, actual outcomes, warnings and object identities |

The Python population has 13,328 constructor attempts, 14,500 equality calls, 14,500 inequality calls and 340 calls for each of four ordering operators. Each successfully returned device receives five separately recorded actual observations: type, index, hash, str and repr. These extra snapshot calls are counted from actual records; replaying a record adds no new reference call. Comparisons and snapshot calls have their own raw outcomes and warnings.

The C++ build explicitly uses Release and NDEBUG. This preserves the official release descriptor domain, including signed int8 index narrowing and nonzero CPU indices. Its actual compiler command must contain NDEBUG without an undefine override. The link command retains both complete original C10 and Torch CPU library predicates using --no-as-needed; no unrelated ATen query is added to force linkage.

The parser input file contains hex-encoded raw bytes. Python's raw-latin1-as-unicode group deliberately converts each byte string into a Unicode string before the real call. These are different interfaces: bytes, UTF-8 encodings and Unicode text are never equated. Lone surrogates, embedded NUL, overflow, negative indices, None, index-in-type error ordering, Metal and the initial unregistered PrivateUse1 name are retained. C++ errors preserve message, what, what_without_backtrace and context as original bytes. Python errors preserve their original class, message, representation, arguments and full traceback. C++ warnings remain in the complete child stderr; Python warnings have their original recorded text and metadata.

## Actual execution and complete custody

The fixed source commit is 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. The official wheel has its own Git identity d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Both are captured independently. All seven added complete device source files match across those two Git commits; the complete original 38 source pairs are retained as well. The installed wheel Device.h and DeviceType.h each contain 254 additional bytes relative to the corresponding Git file. Actual compilation is bound to the complete installed wheel headers, its independent wheel-member manifest and every copied compiler dependency, not to a substituted Git header.

The complete original private preparation, dependency resolution, copied interpreter, official wheel/member verification, source capture, process supervisor and before/after checks remain in use. The host collector imports no Torch. Exactly four actual supervised reference children are required: CMake configuration, C++ compilation, C++ observation and private Python observation. Their original 180-second deadlines, exit status, both EOFs, no cleanup, exact argv, full stdout/stderr and process identity predicates remain intact. These counts exclude ordinary private-environment preparation commands.

All outputs are fresh. Names start with device-value- where they would otherwise collide with another collector. The collector retains complete CMake configuration, compiler/linker commands, generated dependency lists, copied headers, binary bytes, process receipts and private-library mappings. Both actual reference collectors and the independent pure reader preserve complete private wheel and source evidence before and after.

## Entry points and output contract

The complete executable route is:

    python3.12 -I -S -B tools/device_value_reference_v1/run.py --prefix PRIVATE --wheel WHEEL --copied-manifest MANIFEST --source-evidence SOURCES --output FRESH --cmake CMAKE --cxx CXX

The same route with --verify-only reads all existing evidence without executing retained binaries or importing Torch. --readback-output writes a fresh final proof. The source checker is tests/device_value_reference_v1/check.py; it replays the complete original source and workflow inverses before any actual reference process.

Public Python interface:

    readback.read(directory, inputs) -> (proof, actual)

The caller may supply the unchanged public_dtype_sysv_v1 builder Inputs class: read(path, expected=None), json(path), and recheck(). Pinned JSON is loaded from inputs.read; no second argument is passed to the external json method. The internal Capture adapter forwards every full read and preserves the caller's mode checks while keeping a bounded bytes/SHA input table.

The proof schema is heptatorch.device-value.reference-readback.v1 and status is PASS_COMPLETE_DEVICE_VALUE_REFERENCE_CUSTODY. The actual mapping has exactly cpp_descriptors, cpp_parser and python_rows, with the full 5,376, 1,784 and 43,688 rows. Full process, source, compiler, header, wheel, library and raw-output facts remain in the proof and files. Stdout contains bounded population/identity summaries rather than repeating every observation.

## Reference versus candidate scope

subset.partition(requests) returns a classification for every recipe index using only the request. Its four routes are parser, explicit_index, value_comparison and frontend_observation_only. Its complete declarations are preserved alongside every raw observation. Failures are not omitted from eligible routes, and the static selector never reads an actual outcome.

This package qualifies actual reference custody only. It does not qualify a HeptaTorch candidate, Python argument dispatch, device contexts or registration, global accelerator defaults, or public API installation. All frontend-only observations have zero candidate completion credit. A native value-core receiver must independently define and check its complete eligible request scope, match actual failures as well as returns, and preserve all unselected observations.

## Source and runtime status

The source journal preserves seven complete original files through forward, positioned reverse and global reverse transformations, with all 23 declared original complete blocks byte-identical. Independent request and raw readers are source-bound separately. The complete workflow preserves the original private preparation, after-check, archive/upload and finalized artifact requirements.

At source publication, Python execution, C++ compilation and all actual reference observations remain pending. The workflow must complete and its full official logs and finalized artifact identities must be read before recording runtime success.
