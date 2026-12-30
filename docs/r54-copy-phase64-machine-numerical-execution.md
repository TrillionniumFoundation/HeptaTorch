# Copy and phase64: complete machine verification and original numerical execution

The compiled endpoint is the complete copy-plus-phase64 source index `7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f`. Its physical runtime is 15,711,275 bytes, SHA256 `1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755`. The fresh 65-process build produced a 16,773,120-byte native image, SHA256 `a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b`, with 4,096 bytes remaining under the unchanged 16 MiB cap.

## Complete actual machine and stack verification

The installation job `1a2c6f6563b-49c7-22338` and machine verification job `1a2c6f87974-49c7-223a5` are represented by their complete original process responses.

The machine job succeeded with exit 0, no timeout, durable terminal publication, and complete stdout/stderr. Its full 252,468-byte report has SHA256 `95430ac2b61bb083123ac14688cc16dccd06ac6115a6bf7b8a1b8c6e040ebb10`. It decodes all 64 units, recomputes the full call matrices and longest stack path, and verifies all 65 original compiler/linker process records and products. All fourteen original limits remain unchanged.

| Actual stack quantity | Bytes |
| --- | ---: |
| Maximum call-path frames | 464,224 |
| Helper and startup reserve | 4,096 |
| Required stack | 468,320 |
| Original stack limit | 8,388,608 |

The sum of all frames is 9,072,160 bytes; this is not the simultaneous stack requirement. The longest-path calculation determines the required stack above.

The complete 396,605-byte compressed proof has SHA256 `3314bec4efeb81a209ea0f8470653c13e10bfeab9005ba6050a49e1b716dc21c`. Its exact decoded 3,912,206 bytes have SHA256 `742480d5a9f68024bee287adacf0eba611d3d34bfd57bcd0249e4019215faf8d`. Root independently verified all twelve report/handoff/proof pages, before/after file versions, exact chunk hashes, full EOF, complete byte reconstruction, single zlib stream, Adler32, decoded length and SHA256, strict UTF-8, and JSON key uniqueness. This custody check reads the actual proof; it does not rerun the machine computation.

The saved agent MCP page files retain every original numeric token and one LF appended by the agent's persistence step. The original root process response strings are stored separately without reserialization. The complete executed custody checker is included; its filesystem representation differs from the initially generated text by one terminal LF only.

## Full original numerical package and actual first attempt

The complete original 92-file comparison package was restored against the current source, actual fresh build, machine proof, and both genuine Torch reference collections. Exactly two data files changed: `EXPECTED_SOURCE.json` and `COMPLETE_SOURCE_INPUTS.json`. The other 90 files, all 73 Python programs, 66 original source inputs, full comparison populations, and per-frame 120-second deadline remain unchanged.

Materialization job `1a2c70c7167-49c7-227d6` succeeded under the original 15-second CPU / 30-second alarm / 35-second outer / 256 MiB bound. Its actual 226,297-byte report has SHA256 `c9503e4a41cc012f8072f6c1bf2ca280c1d6c15f034c71299823d062df8089f7`. Root read the complete report and exact handoff, request, and launch before starting the numerical job. All 92 files, both reference identities, the 110 current source members, and the actual native image were checked by the materializer.

Numerical job `1a2c70dc63b-49c7-2281c` then executed with the original 1,200-second aggregate / 4 GiB / Nice 19 limits. It failed before numerical cases with `actual isolated collector invocation and interpreter`. The original reference reader computes its expected collector path from its module directory; relocating the identical comparison files changed that directory while the genuine reference artifacts retained the original collector location. The complete original failure START/STATUS/STREAMS are preserved. No numerical pass is inferred from this attempt.

The queued provenance repair must explicitly bind the unchanged reference reader to its actual original producer, preserve the captured argv, interpreter, source, installation and all comparison predicates, and retain the current `7fc1…` / `a124…` physical endpoint. It must execute a new actual attempt covering all 731 original cases / 2,193 calls, 1,068 additional cases / 3,204 calls, and every original rejection control.

## Included files

- `r54_copy_phase64_machine_v1/`: all 36 machine preparation files and 23 complete actual custody artifacts.
- `r54_copy_phase64_original_numerical_v1/`: all 33 original numerical preparation artifacts, including the entire current 92-file payload.
- `r54_copy_phase64_numeric_execution_v1/`: complete materialization and machine process responses, actual numerical preparation report and its pages, readiness checks, and failed first numerical process responses.

All three directories are under `tools/current_runtime/`. Full SOURCE, numerical, Owner qualification for this endpoint, and full PyTorch replacement remain separate acceptance requirements.
