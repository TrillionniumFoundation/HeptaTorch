# Fixed NLL252 reference SOURCE finite readback

This package reads only the immutable capture supplied by root for run 51891247710, job 160432956871, attempt 1, activated head 828a46fbf5c53fdaed81747450cde508c779d1a0. It has no GitHub log, artifact, workflow or ref client. Root owns the single capture and the single actual entry call. All factories, read/save functions and the actual entry remain uncalled during preparation.

## Invocation after root captures the completed target

Load and whole-verify the fixed read_actual_capture.js, then use:

`await Function(entryRaw)()(IO, H, originalCapturePin, onSeal)`

IO must implement read(pin) and put(path, raw); each operation must preserve complete UTF8 bytes and the Git blob SHA-1, byte length and SHA-256 identities. H supplies identity(raw) and utf8(raw). onSeal is mandatory and receives a small event immediately after each successful physical write, before the following readback or write. It must durably record the pin. The entry calls the new reader once and the saver once in the same invocation. A lost return does not authorize another entry invocation.

The original capture path is the registered prefix plus capture.json. The program accepts the original capture helper's whole-file carrier and complete-UTF8-parts carrier, verifies the complete wrapper and terminal, and requires the wrapper's original content to equal the complete terminal. It never GETs a logical aggregate blob. Parts, manifests and identities are all checked. No original capture or terminal path is overwritten.

The unbound input-template.json cannot read a capture. Its six changed fields are explicitly derived into input-pending-capture.json: binding_complete, registered_target, target, capture_spec, bound_from_template and persistence_prefix. The complete registered target has ten fields and its spec has six. The bound head remains the activation head even if later commits publish this reader.

## What the finite workflow actually supplies

The fixed workflow runs a timeout shell command with CPython 3.12 -I -S -B. It does not use S.execute. There is no independent runner.json, standalone stdout/stderr file, PID/start-time, EOF or cleanup receipt. The complete Actions terminal contains merged output and visible unittest diagnostics. This package does not manufacture missing process receipts or split the log into supposed original streams.

The original finite workflow verifies 21 full input pins and compiles 13 Python files, then runs the 12 explicit SourceBoundaryTests methods. The reader checks the complete workflow and source input, the actual COMPLETE_FIXED_SOURCE_INPUTS_ONLY JSON, the complete finite JSON, all 12 exact ok diagnostic lines, Ran 12 tests and OK, and successful completed run/job/test-step metadata from the original capture intent. Script echo groups are excluded before JSON or diagnostics are considered. The command echo is recorded but never used as a result.

PASS_COMPLETE_FINITE_SOURCE_BOUNDARIES_ONLY requires every gate. The finite JSON must report all five bad counters as zero, all 12 method records, and no Torch, original worker, original comparator or additional numeric/native population execution. A complete unsuccessful run/job is preserved as COMPLETE_CAPTURED_FINITE_CI_NON_SUCCESS. A transport stop, missing result, incomplete metadata, duplicate result or incomplete diagnostics cannot become PASS. The whole terminal is still retained for complete failures and incomplete parses.

The JSON printed by the test runner is retained as its exact terminal substring with the observed line ending, alongside the full original timestamped log line. This is not a claim to possess the independently written FINITE-RESULT.json file's original bytes. Likewise unittest_diagnostic_log_span is a contiguous original merged-log span, not a separately observed stderr file. If diagnostics are absent, no substitute span is created.

## Preservation

Every available original body is stored without re-encoding as UTF8-safe physical parts of at most 400000 bytes, including one real empty part for an empty string. Every part and manifest is announced through onSeal and read back completely. The exact partition, byte offsets, complete identity and original availability are retained. The metadata preserves the complete capture, intent, registration, actual run/job records, finite value, diagnostics, physical reads and fixed input.

Large result metadata and the output index also use complete parts. The output index has original byte identities and physical manifest/part locators. Complete result reconstruction substitutes only the separately stored raw field into the otherwise unchanged body metadata. Original unsafe integer lexemes remain in the original raw bodies; the strict decoder's explicit decimal markers are retained in derived metadata. Any actual BigInt in derived metadata uses __derived_exact_decimal_integer__. Negative zero uses {__derived_negative_zero__: true}, with every exact root-relative property path listed in derived_negative_zero_paths. Reconstruction restores Number("-0") only at those listed marker positions; an identical marker-shaped original object at another position remains an object. These encodings apply only to derived metadata and are never asserted to be original report bytes.

Source-level readback limits are 64 MiB for the complete terminal, 128 MiB for its complete tool-response wrapper and 2 MiB per JSON candidate/ordinary source authority. These are fail-closed bounds for this new finite reader. They change neither the reference workflow's console policy nor any SOURCE/cold/worker/toolchain budget. They are not an RSS or actual fit measurement. No body is clipped.

## Scope and author state

67 direct SOURCE/metadata checks and nine bounded pure UTF8-partition checks were performed. Only the standalone pieces generator was exercised for those boundary checks. No reader or saver factory, read/save function, actual entry, Python, Torch, original worker, comparator, old CLOSED entry, log, artifact or workflow was invoked.

The 12 finite tests are SOURCE and interface boundary evidence. They do not execute the 252-reference worker, establish an installed Torch environment, perform a numeric comparison, establish a current native image, or close formal acceptance. All native/numerical/full-PyTorch qualification remains false and formal acceptance remains HOLD0/17.

Any later archive retrieval is a different, explicitly bound task. This package does not download an artifact or infer unavailable original files from a digest, summary, index, script echo or old result.

## Negative-zero correction

The original 7ec saver and old template/input/entry/D/RI/READY are retained as complete immutable before-negative-zero-v1 aliases. The five SOURCE literal edits, two entry identity literals and input identity fields have whole forward/inverse records. Four pure metadata checks cover negative and positive zero, nested arrays and an original object that already resembles the marker. No reader/saver factory or actual invocation was used for this correction.
