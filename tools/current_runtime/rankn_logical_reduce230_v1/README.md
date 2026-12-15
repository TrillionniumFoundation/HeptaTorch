# Native rank-N logical reductions, opcode 230

This candidate adds native HIA `any`, `all` and `count_nonzero` for the six
public CPU dtypes at ranks 0–64. It traverses checked input geometry directly and
returns an independent scalar. Empty identities, signed floating zeros,
nonfinite values and noncanonical Bool bytes use the unchanged `logical_truth`
helper. Bool results normalize every nonzero byte to 1, including singleton
inputs: the pinned upstream scalar copy uses the unsigned-byte Bool loader. Valid requires-grad inputs are accepted; Bool/I64 outputs have no
autograd edge. Input admission remains the inherited complete descriptor
validator. No host numerical implementation is part of the runtime.

## Exact source profiles

| Profile | Parent functions | Parent bytes | Parent SHA-256 | New functions |
| --- | ---: | ---: | --- | ---: |
| options2317 (default) | 2317 | 7205603 | `1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820` | 2322 |
| captured2299 (explicit older input) | 2299 | 7169806 | `ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3` | 2304 |

Only the outer dispatcher changes. Its complete old body is retained under an
explicit alias; every other parent function retains its original bytes. Four
new native functions implement allocation, checked traversal, response framing
and the opcode handler. The composer verifies the complete parent inverse,
source-file identities, inherited helper identities, function/call/branch
population and a vacant opcode230 dispatch namespace. Any other parent fails.

The independent [profile](profile.json) leaves the existing extension registry
and historic evidence unchanged. The [wire contract](PROTOCOL.md) describes
validation order, result ownership and exact admitted operations.

```sh
python3.12 -I -S -B tools/current_runtime/typed_owned_sgd_options_v1/compose.py \
  --parent /absolute/captured2299/native/runtime.hepta \
  --output /new/options2317

python3.12 -I -S -B tools/current_runtime/rankn_logical_reduce230_v1/build.py \
  --parent-source /new/options2317/aggregate.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16 \
  --output /new/logical2322
```

The complete captured parent is reconstructed with
`tools/current_runtime/typed_owned_captured_training_v1/build.py`.
The new build entrypoint compiles every source unit, uses the pinned 16 MiB
linker, preserves compiler/linker process streams and rechecks all inputs. It
does not reuse application object files.

## Qualification entrypoint

[The logical230 workflow](../../../.github/workflows/hia-rankn-logical230.yml)
parses all nine candidate Python files with ast.parse before compiling,
reconstructs the two exact parents and cold-builds the new2322 image. It installs
the pinned official CPU Torch wheel in a private CPython3.12 environment,
verifies all immutable installed members and runs:

- 489 physical recipes covering all six dtypes, selected ranks through 64,
  dense/gapped/permuted/zero-stride/singleton/empty geometry, raw numeric edges
  and aggregate vectors containing every Bool/F16/BF16 word.
- Five requires-grad leaf/view pairs: an independently exercised F32 rank2
  legacy leaf/view and Half/BFloat16 rank5/rank64 typed leaves/views. Both leaf
  and view results are compared with actual Torch; complete input-owned bytes
  and all result ownership/gradient flags are checked.
- Independent scalar Storage/Version ownership, retained aliases, input-first
  release, same-frame public references, malformed wires, invalid/private/stale
  handles, and full-Owner rollback after earlier allocating or mutating records.
- Complete retained transport replay, selected full numerical Owner witnesses,
  every refused/read-only Owner snapshot, and all grad-input Owner witnesses.
- Fresh original options320 reference collection, the unchanged original
  native options runner on the new2322 binary, and every complete recorded
  Owner through the original lossless replay reader.

The [test README](../../../tests/rankn_logical_reduce230_v1/README.md) provides
individual commands. The final gate requires the same source/image, all logical
inputs, all five grad pairs, all original 320 cases, zero options mismatches and
complete options Owner readback. It does not invoke the old2317-only verifier. A tar.gz evidence archive retains
native executable modes, complete builds, observed frames/Owners and partial
failures. A single sequential archive readback compares every archived native
binary byte, SHA-256, length and mode with its original file. The upload contains
that archive and its complete mode/identity receipt.

## Publication status and remaining scope

This initial source publication is unexecuted. Source admission, native build,
finite differential and retained-evidence replay have separate reports. A source
check does not qualify a runtime. CI must supply fresh execution evidence before
claiming that these finite gates pass.

The all-word vectors exercise aggregate outputs; they are not per-word truth
table qualification. The finite grad pairs do not certify every graph state or
all floating dtypes/ranks. Dimension-selective reductions, keepdim, out/dtype
variants, devices and Python/C++ frontend contracts remain separate work.
No original35 or full-PyTorch qualification transfers from a parent image.
Full contract counters remain unchanged.

## Scoped typed-grad admission correction

The retained run [49578723593](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49578723593) built the complete2322 image and completed all489 detached recipes, then returned status9 on the Half rank5 grad pair. The source correction keeps ordinary descriptor admission and adds the existing read-only opcode211 lookup as a scoped fallback inside opcode230. Its full helper bodies are pinned; global parent validators remain byte-identical. Saved view versions and graph bytes are preserved.

The grad harness uses the existing opcode211/action4 release for typed leaves and views. Its three cleanup substitutions are inverted during preflight and checked against the complete original native producer hash. Every numerical request and assertion, every Owner witness and all489+5 recipes remain. Both standalone2322 and combined2332 workflows must execute the full populations anew before qualification.
