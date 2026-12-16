# Independent layout and memory-format reference

This package records official PyTorch 2.15.0+cpu C++ and Python observations. It does not read HIA answers, encode expected metadata from the candidate, or qualify a replacement Python object. The original device reference namespace remains unchanged.

## Complete observation population

The C++ producer makes 24 named requests: all 12 declared enum values, 10 named enum aliases and two NumOptions sentinels. It records actual integral values, underlying types, enum hashes and complete stream bytes. NumOptions is observed as a count and is never passed to an invalid enum stream operation. The executable uses the verified private wheel headers and libraries with the original release NDEBUG build configuration.

The private Python producer retains all 7,043 result-free recipes and every actual result, exception, warning and follow-up observation. Requests include both comparison directions, equal-looking inputs of different Python types, public type construction, invalid arity and keyword order, all public bindings, repr/str/hash, own and inherited reducers, reduce_ex protocols, copy, deepcopy, pickle attempts and their entire bytes, and ordinary factory argument observations on zero-sized tensors. A failed copy, pickle, comparison or factory request is an observation and is never filtered from the population.

The 13 binding inputs name eight layout objects and four memory-format objects, including the legacy memory-format alias. Actual object relationships are recorded with process-local opaque labels held by strong references. Labels never stand for enum values or registration positions.

## Independent metadata reconstruction

The writer preserves the complete original torch namespace key order and every exact layout/memory_format namespace item. Each item retains raw repr, str, hash, exact type, complete type-dictionary keys, own-reducer membership and own descriptor observations. The pure reader independently rebuilds primary names, all aliases, own-reducer kind, family cardinalities and registration positions from those raw records.

Registration position is the actual position of a canonical primary binding among the family’s namespace items. The reader separately captures source registration order from both complete frozen initializer bodies. Unequal actual/source orders remain unequal in the report. Neither addresses nor opaque object labels define order. Metadata summaries are checked against the raw records; the writer’s summary is not accepted on its own.

Raw pickle data is retained but never unpickled by the reader. Nested serialization and cleanup calls have explicit counters and are not added again as new primary requests. Metadata snapshots and returned-value snapshots are reported separately; the total Python observation counter includes both.

## Complete custody

The package retains the complete successful device private-reference framework: the original private interpreter and dependency preparation, isolated locked Python import, whole installed wheel members, all compiler-reported header copies, actual mapped libraries before and after, compiler/linker command receipts, original process ownership checks, full stdout/stderr and clean-environment intent. Four actual children run: configure, compile/link, C++ observation and private Python observation. Every original child budget remains 180 seconds.

Source capture recursively preserves all 45 original paired source files and adds 14 complete paired layout/memory-format sources, for 59 pairs, 118 files and 55 distinct upstream paths. Both source commits are fixed. Installed wheel headers are verified against their independent wheel identities; their bytes are not assumed equal to Git source headers.

Every source migration records the entire original file and reversible full-context edits. The source gate replays forward, positioned inverse and global inverse, parses every current Python source, checks all 38 preserved whole helpers/classes/files, checks the 24 compiled result-free C++ recipe literals, and verifies checkout/archive closure and the whole workflow inverse.

## Entry points and outputs

Prepare the private interpreter with the unchanged tools/strict_private_reference_v1/prepare.py workflow. Capture sources with tests/layout_memory_format_reference_v1/upstream.py --output FRESH_SOURCE_DIRECTORY.

Run tools/layout_memory_format_reference_v1/run.py with --prefix, --wheel, --copied-manifest, --source-evidence, --output, --cmake and --cxx. All output must be fresh. Child evidence is under cpp and python, with independent layout-memory-format receipt names. The final collection is layout-memory-format-reference.json.

Add --verify-only and optionally --readback-output to run the complete pure entry again. The public pure API is tests/layout_memory_format_reference_v1/readback.py::read(directory, inputs) returning (proof, actual). External Inputs.json takes exactly one path; pinned JSON is read through Inputs.read(path, expected) and json.loads.

The proof schema is heptatorch.layout-memory-format.reference-readback.v1, with status PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE_CUSTODY only after all custody and data checks. Actual has exactly cpp_rows (24), python_rows (7,043), and python_bindings (the complete raw namespace/type/binding record). See output-contract.json for every field.

## Qualification boundary

The standalone workflow can establish fresh official observations and complete custody. It executes no HIA program and grants no new metadata ABI, Tensor backend, Python object, parser or whole frontend qualification. A separate candidate must compare these actual observations and run its own unchanged gates. Historical device or dtype successes do not qualify these new types.
