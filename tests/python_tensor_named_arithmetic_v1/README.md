# Named Tensor arithmetic methods

This increment adds `Tensor.add`, `Tensor.sub`, `Tensor.mul`, `Tensor.div`, and `Tensor.matmul` to the eleven-module client at commit `adbf607e568c3051e503cbb72862327ef95ca0e6`. It preserves the conjugation entries already present in that client.

Each method delegates to its existing public functional entry, preserving argument checks and the unchanged operator/native route. Tensor arithmetic, broadcasting, differentiation and allocation continue to execute through existing HIA paths. No numerical algorithm is added in Python.

## Exact source increment

The change inserts the same 25 lines / 856 bytes used in the earlier ten-module candidate, immediately before `Tensor.__add__`.

| Complete production file | Bytes | SHA256 |
| --- | ---: | --- |
| Previous conjugation client | 39,184 | `3b7e931dace4ddf47351fbb2fe73c476d58b0de546fe30643332fc9f492ca361` |
| Final five-method client | 40,040 | `e533b08dd3acede18071e1b1f3f13a8ac293d76eb6c6a1fb22662fed80cfa611` |

Removing the exact insertion restores the previous whole file. All previous Tensor method ASTs, including conjugation, remain identical. The other ten module files and all 53 existing module exports remain unchanged. `materialize.py` independently reconstructs and checks the complete eleven-file result.

Every added signature is `(self, other)`. Both positional `tensor.add(other)` and keyword `tensor.add(other=other)` forms are supported, with the corresponding forms for the other four methods.

| Method | Existing delegate |
| --- | --- |
| `add` | `_functional_binary.add(self, other)` |
| `sub` | `_functional_binary.sub(self, other)` |
| `mul` | `_functional_binary.mul(self, other)` |
| `div` | `_functional_binary.div(self, other)` |
| `matmul` | `_functional_ops.matmul(self, other)` |

The delegates validate operands before the unchanged operators, so the named methods do not expose the private dispatcher's bare `NotImplemented` result. Existing dtype, scalar, shape, session and image limits remain in force.

This increment implements the default two-argument forms. It does not implement `alpha`, `out`, `rounding_mode` or dtype overrides; explicit `alpha=1` and `rounding_mode=None` also remain outside these signatures. Tuple-dimension reduction remains separate work. No combination of other operations substitutes for those missing overloads.

## Actual final execution

The final eleven-module client ran on the exact 13,983,744-byte image `4de6e917abca1e8b339dd472034342b2e2d6c18e12ebad04943dea745430057c`. Its complete existing build receipt is preserved in `source-evidence/reference-build.json`, including source SHA256 `cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764`. This frontend increment does not repeat or inherit qualification from that cold build.

| Check | Final observed result |
| --- | ---: |
| Selected original F32/F64 binary cases | 8 / 8 |
| Selected original F64 matmul cases | 2 / 2 |
| Default-signature and operand controls | 36 / 36 |
| Native sessions / complete frames | 11 / 397 |
| Selected existing Torch tensor observations | 30 |
| Value / metadata comparisons with those records | 166 / 180 |
| Whole tensor byte strings equal to those records | 30 / 30 |

The binary selection spans scalar, equal-shape, transpose and broadcast inputs. It preserves the original value, input-gradient, other-gradient and retained-output-gradient assertions. The entire original binary32 fixture remains unchanged; selection and named-method invocation are explicit in the runner adaptation.

The two matmul cases, `dot_11` and `mm_11`, reuse the existing frozen 48-case fixture and unchanged exact-integer coordinate contraction/Jacobian helpers. The focused execution checks forward values and one backward's input, other and retained-output gradients. It does not rerun the original full lifecycle population or claim a new Torch matmul observation.

The 36 API controls require exact `TypeError`, no attempted native frame during the rejected call, unchanged input observations and clean termination. They verify the stated default-signature contract, not complete PyTorch overload parity.

The final controller completed in 1.389569375 seconds. All three children exited zero with complete stdout/stderr and zero stderr. All bound source, fixture, reference, binding and image inputs remained physically unchanged. There was no new Torch execution.

## Rebuild source and replay all records

```sh
python3 -I -S -B tests/python_tensor_named_arithmetic_v1/replay.py \
  --output /absolute/path/to/new-named-method-review
```

This public entry reconstructs the final eleven-file client, restores all records and re-executes both versions' exact focused case bodies through recorded transport. Every outgoing request must equal the complete original frame; every response is parsed by the unchanged parser; all asserted observations must be recreated. It starts no native Tensor process and imports no Torch.

The twelve archive parts preserve a 528,587-byte gzip container with SHA256 `73070b241d35d8ccf145095770b582e49fbc040811eb30f72099baf40d5ff4a6`. The outer archive contains 236 files / 1,622,582 bytes. Its preserved original ten-module archive contains another 205 files / 1,540,728 bytes, including the earlier `d1c53495…` client on the `0468134f…` image. Original traces, complete process terminals, source/interface checks, reference data and the retained transfer refusal are included. Restored files receive new physical identities; historical identities remain historical.

The actual public entry completed in 1.269274690 seconds with four zero-exit, zero-stderr children. It reconstructed both record populations: 22 recorded sessions / 794 complete frames. Both old and final finite outcomes remain separate observations.

## Run the small final native population

Supply the exact image and a new output directory:

```sh
python3 -I -S -B tests/python_tensor_named_arithmetic_v1/run.py \
  --binary /absolute/path/to/4de6/heptatorch \
  --bindings tests/python_tensor_named_arithmetic_v1/bindings/python \
  --output /absolute/path/to/new-named-method-run
```

`profile.json` pins the external image and all eleven frozen client files. The image is not duplicated in this small frontend package. Both runners explicitly changed their complete-module count from ten to eleven; their entire v1-to-v2 inverse is preserved, and all original fixtures, policies and expected values are byte-identical.

The eight reused real-case observations come from the published [binary32 package](../../tools/current_runtime/functional_binary_v1/merged07fa_v1/), originally read at commit `d0256238ad1bfcdb74e3a1b572975f4e2e4bc780`. They record Torch `2.15.0+cpu`, git version `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. Its four historical complex-scalar rejection mismatches remain unchanged in the original reference report. This increment neither reruns Torch nor claims the original twelve-control population passed on the new frontend.

## Remaining scope

The methods expose already implemented numerical paths. This package adds no HIA algorithm, changes no default image or acceptance flag, and transfers no source33/original35 or complete installed-distribution qualification. Full PyTorch API and numerical compatibility remain open.
