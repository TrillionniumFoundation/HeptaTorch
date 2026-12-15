# Complete Live32 replay on the fixed 2154 image

This directory executes all 32 original Live32 trajectories against the fixed
2154-function native application. The completed local run passed every one of
the 2,132 original request/response frames and every complete relative-offset
Owner comparison. Native HIA performs the runtime work; Python supplies
transport, physical observation, parsers, and assertions.

The comparison population is the complete historical 2019 Live32 capture that
already passed its pinned Torch oracle. **This command does not execute Torch.**
It does not transfer the historical application's qualification to the new
image or claim the remainder of the original 2019 regression population.

## Actual result

`build/legacy-live32-successor2154-v2/report.json` reports
`PASS_FRESH_NATIVE2154_FULL_LIVE32_HISTORICAL_GOLDEN`.

| Observed quantity | Actual count |
| --- | ---: |
| Distinct native child processes, in original trajectory order | 32 |
| Complete, byte-identical request/response frames | 2,132 |
| Historical whole Owner observations decoded and checked again | 4,264 |
| Fresh whole Owner observations decoded and checked | 4,264 |
| Fresh relative-offset Owner bytes identical to historical bytes | 2,958,269,568 |
| Original partial backward prefixes retained | 4 |
| Original uniform-refusal frames retained | 1 |
| Current capture files read and rechecked | 21,448 |
| Current capture file bytes | 69,802,021 |
| Complete historical archive members read before and after execution | 21,806 |
| Historical archive member bytes | 122,205,155 |
| Current build, tool, source, and reader inputs read and rechecked | 207 |

The byte-identical golden responses reproduce the original population of
17,455 binary32 words, 1,137,600 serialized generator/state bytes, 238 absolute
version comparisons, and 166 gradient-presence comparisons. Those are the
denominators of the historical Torch-compared oracle; they are not new Torch
computations performed by this runner.

The four partial prefixes are `version-error-prefix` (frame 15),
`spent-saved-prefix` (frame 15), `ready-leaf-before-error` (frame 24), and
`two-generators-prefix` (frame 18). Each preserves the original two returned
records. `invalid-ordered-interval` preserves status 7 at frame 8.

## Exact application and build custody

| Item | Identity |
| --- | --- |
| Source | `96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9` |
| ELF | `82de1da5493849ae5393a536727619cd039268a60192a6746fb9388a29654b93` |
| ELF length | 8,245,248 bytes |
| Functions / native units | 2,154 / 39 |
| Complete build artifacts | 123 |
| Original application size ceiling | 8 MiB, unchanged |
| Build directory | `build/dual-autograd2154-v1/native` |

The frozen `tests/dual_autograd_v1/binding.py` binds all 123 artifacts, the
complete object/link streams, and the actual source and ELF. The successor also
reads every declared constructor, parent/donor input, compiler, linker, and
build input. Each actual child executable is read through that child's
`/proc/<pid>/exe` and must match the whole fixed ELF. The complete current input
population and build artifacts are rechecked after all 32 children exit.
This runner reuses the completed cold build and does not recompile it.

## Preserved checks

`readers.py` pins the original complete Live32 `read_frame` and
`owner_observation` functions. Their complete function bodies are unchanged. A
single explicit import selection supplies the historical identity and the
unchanged historical assertion/hash helpers, so the unrelated old-image build
entry point is not executed. The derived whole source inverses exactly to
`tests/current_runtime_live32_readback.py`, SHA
`5167d530c3cdc69b2a49401801dd85f959fc4ebebf32c4cb156bd345f7064a0b`.

The historical executed Owner checker is SHA
`67d0f09abbe06080a668b1c09454ead1a7fc01adb32a91f96af1cf80fe165d1f`.
Exactly two substitutions select 2154 instead of 2019: the function-count
admission and the initial `UNBOUND` label. Every complete function/class except
`bind_profile` remains byte-identical. A whole-file inverse recovers the
historical executed checker; the historical six-edit inverse then recovers the
original frozen checker, SHA
`c39600e7c37dea390f88cf9e74d86dfa924301456e0f32e127d82c98ad6778b0`.
All original 84Q and eight-table structural predicates remain present and are
executed for every old and new before/after observation.

Fresh raw Owner memory is saved before decoding. Its entire contents must equal
the corresponding historical raw bytes. The structural verification result
must also equal the historical verification result. Every decoded state field
must match; only the explicit `profile`, source/ELF identity, and actual process
pointer envelope fields carry the new execution's metadata. This envelope
selection does not exclude any raw memory bytes from comparison. The first
raw mismatch is captured with byte/word offsets and fails the run; no comparison
is relaxed.

The unchanged native transport writes original complete request frames without
translation and retains actual response headers and bodies. Each fresh response
must equal the corresponding whole historical response and pass the original
complete parser. Whole per-child continuous streams must match the original
stream digests. All children close normally with exit code 0, stdout EOF,
stderr EOF, and no extra output.

## Reproduction

Use the existing fixed 2154 build described in
`tools/current_runtime/dual_autograd_v1/README.md`. Restore the historical
archive into a new directory if it has not already been restored:

```sh
python -I -B tests/legacy_live32_successor_v1/archive.py \
  --output build/legacy-live32-historical-fresh
```

Then execute the complete successor into another new directory:

```sh
python -I -B tests/legacy_live32_successor_v1/run.py \
  --build build/dual-autograd2154-v1/native \
  --historical build/legacy-live32-historical-fresh \
  --output build/legacy-live32-successor2154-fresh
```

The fixed archive SHA is
`a3bf4c044d63646da5f882a3dd42fc16669f25a897c61dc1989623d555ce7b82`;
the separate complete manifest SHA is
`a6576536b9bb0175efdb676aa2021c1315c569f704c8eed9e2cc2b26eeefbc40`.
All manifest members and file modes are checked. No historical runtime binary
is executed, and the unavailable original external build/reference binaries are
not claimed to have been rechecked.

## Retained evidence and limits

`local-observation.json` records the scoped result and exact receipts.
`local-qualification.json.gz` is a lossless copy of the entire 11,621,506-byte
actual report, SHA
`db886df49eb61d196c49e5abaecdb514a89928d614001023383b34be56e2e64f`.
`local-capture-manifest.json.gz` is the complete 21,448-file actual capture
manifest, SHA
`7cb4bb0ffd1193a84458fed40bc71f9155793ea823c8dbd35774b01718a34016`.
`local-artifact-custody.json` retains all 123 build-artifact pins and all 207
current input identities and physical metadata. The complete raw captures
remain in the persistent execution directory. The published manifest provides
their complete identities; it is not a replacement for those bodies or for an
independent execution.

The earlier `v1` attempt stopped before its first request because the wrapper
looked for a build-length field at the wrong dictionary level. It remains a
failed harness attempt. The wrapper now uses the already pinned
`artifacts.heptatorch` identity. No HIA source, numerical predicate, golden
response, or Owner comparison changed for the successful `v2` execution.

This closes the complete original Live32 historical-golden native replay for
this exact 2154 image. Fresh Torch execution, a full private-allocation
transition ledger, other original 2019 suites, arbitrary cross-engine input
combinations, and the full PyTorch rewrite remain outside this result.
