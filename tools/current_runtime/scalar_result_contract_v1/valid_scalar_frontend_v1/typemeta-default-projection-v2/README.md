# TypeMeta default failure-state projection v2

## Implemented source behavior

The fixed C++ `set_default_dtype` assigns the incoming TypeMeta before converting it to ScalarType. For a valid registered non-scalar TypeMeta, conversion throws after that first assignment; the previous scalar cache and complex-default cache remain unchanged. This candidate implements that ordered failure state in an isolated, private 24-byte representation.

The candidate has four complete HIA functions. Its pure state helper returns exactly three u64 state fields; conversion status comes from the existing two-result conversion helper. The buffer setter writes the incoming index first, preserves the old cache words on the unsupported branch, and updates both cache words only for a successful scalar index. It preflights the 24-byte buffer extent and rejects indices outside the uint16 projection without a write. Its private status values are not an implementation of C10 exception objects or messages.

The old pure helper returned four values and therefore exceeded the original cap. V2 preserves that whole source, its actual model evidence and the actual original-builder refusal. The repair has five explicit source edits with a complete forward/inverse reconstruction. The other three complete function bodies are unchanged. The full model-controller inverse is also included.

## Actual validation

The exact original builder, declaration checker, CFG checker and SSA-slot counter accepted the isolated four-function source envelope, with all fourteen limits unchanged and a maximum of three results. They also rejected the historical four-result source using the original result-cap predicate. This is a source admission of the isolated candidate; no native object or whole-runtime source package was built.

The original HIA VM then completed 65,536 index rows, all 216 short-buffer/input-boundary rows and six actual HIA source mutants. Its 7,480,176 concrete VM steps passed. The pure symbolic execution uses seven disjoint closed incoming intervals and three independent unconstrained old words, proving the private state projection over 2^256 inputs. The incoming uint16 domain has 48 scalar successes and 65,488 unsupported projections; the latter count does not assert that all those TypeMeta indices are registered C++ objects.

Every concrete row preserves full input/output bytes, every ordered store with prior/new bytes and address, all VM return/trap data, call counts and step count. Full gzip CRC/EOF and all 65,536 ordered JSON rows were read back. The 54,458,708 raw proof bytes compress to 2,851,768 bytes (SHA256 `32fffee525e0b90122e17d67b0791cc54758c5a00b4d7c0b5d3741df30589ca0`). All thirty complete transport parts were decoded, checked and fully read back from Git. A failed intermediate Git readback is recorded; that part was later completely reconciled from the same unchanged local proof.

Actual execution: exit 0, 19.034079793 seconds outer / 18.851983120 seconds model, both EOFs, empty stderr, child reaped, process group gone, unchanged executable. The original diagnostic limits remain CPU 90 seconds, alarm 120 seconds, outer 150 seconds, address-space 256 MiB and nice 19. This is not a 4 GiB aggregate runtime admission.

## Reproducing the isolated diagnostic

`MATERIALIZE_DIAGNOSTIC_INPUTS.py` is prepared source, not claimed executed. It reads all exact candidate/control bytes from the repository and reconstructs the complete C++ branch-source proof from its twenty existing text parts. Run it with `--repository <checkout> --output <new-directory>`. It only materializes files; it does not execute the model.

The actual model entry is `CHECK_COMPLETE_PROJECTION_MODEL.py --root <new-directory> --output <new-output-directory>`, under the recorded diagnostic resource supervisor. The complete actual request and launcher are preserved in the delivery. The source-branch proof dependency is the complete `source-branches-v1` delivery ledger `e12d982ac1a8e5234452b1d134cb5a7d38b30d84`; it interprets thirteen full, dual-commit-bound C++ sources and is not a native C++ observation.

## Boundaries and next binding

No actual C++ observer, Torch, HIA native compiler, native image or production Owner transaction was run for this diagnostic. No production source, old commands, original successful defaults or registry profile was changed. C++ object lifetime, TypeMeta registration, exception payloads, global concurrency and integration with the existing 64-byte wire/default Owner representation remain separate obligations. The private state buffer is not claimed to match C++ object layout. The new fixed-wheel C++ observation of a registered non-scalar TypeMeta is being prepared as a distinct population; the previous 7,398 reference rows are not rerun or substituted.
