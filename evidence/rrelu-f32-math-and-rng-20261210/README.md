# RReLU arithmetic and RNG: complete original model evidence

The original 1,826-case reference and integer HIA word/RNG model completed successfully. An independent read-only audit consumed every stored case, checked the exact interpreter and source bodies, recovered the four original RNG functions byte for byte, and matched all 3,733 machine-code bytes of the recorded CPU function against the pinned oracle library.

The model contains 1,097 HIA functions: the exact unchanged 1,083-function parent plus 14 arithmetic/RNG helpers. This is a source-model result. It is not a count of completed PyTorch APIs and does not qualify a native RReLU Tensor implementation.

## Exact results and limits

The original population is 1,754 successful cases and 72 refused parameter cases. All 107,766 forward words, 107,766 backward words and 54,693 generated training-noise words match the fixed reference. The full 5,056-byte RNG state matches for every successful case: 1,754 states and 8,868,224 state bytes, including the complete normal-cache tail. The original checker also verifies unchanged model RNG state on refusals; those 72 saved model rows contain only errors and differences, so the later independent reader does not claim to reconstruct omitted refusal-state bytes.

The original model runs actual HIA iteration-phase helpers and word arithmetic using the frozen interpreter. It does not replace arithmetic or RNG calls with host floating-point or library math. The 1,754 layout checks compare recorded forward C strides against their formula. Tensor allocation, physical output descriptors, direct-gradient metadata, leaf accumulation, repeated backward, SavedTensor lifecycle, full Owner rollback and actual memory exhaustion are not qualified by this word model. Reference observations of those fields remain preserved as data; they are not promoted to model or native coverage.

The reference uses the existing strict pinned oracle configuration, including AVX2, one CPU thread and MKLDNN disabled. All original provenance and complete before/after custody records are included. The six recorded full RReLU/distribution source files are identical between the oracle and requested target commits. This does not assert global equivalence between those commits.

The CPU source audit retains the complete symbol table, original disassembly and exact machine-code comparison. The training slope path uses separate binary64 subtraction, multiplication and addition, followed by one narrowing to F32. No fused multiply-add appears in the complete recorded function. The externally installed locked libtorch_cpu.so remains an explicitly declared dependency, with complete hash and size; the 440,280,512-byte library is not duplicated in this source archive.

## Complete original files and recovery

complete-members.json enumerates every original relative path, size, exact mode and SHA256. All reference observations, all model comparisons, original source captures, complete RNG states, full symbol table, full interpreter and parent aggregate, and authoritative process logs are inside the new deterministic CAS archive. Identical file bytes are stored once inside the container, while restoration creates a separate regular single-link file for every original path.

Concatenate the complete-math-reference.tar.xz.part-NNNN files in their declared order and verify the archive and manifest hashes in archive-index.json. Run restore.py with --archive, --manifest, --expected-archive-sha256, --expected-manifest-sha256, --output and --report. The output directory must not exist. The restorer rejects links, existing outputs, path escapes, extra or omitted members and hash/mode/size mismatches. The complete member roundtrip passed with distinct restored inodes and all original bytes and modes unchanged.

This package preserves the original reference job 1a2618ce028-10ced-5698, original model job 1a261a276fe-10ced-572f and independent audit job 1a261b85753-10ced-57c8. The later expanded reference run is outside this package. No new reference, model or native numerical execution was performed by packaging, and no result is transferred to another candidate.
