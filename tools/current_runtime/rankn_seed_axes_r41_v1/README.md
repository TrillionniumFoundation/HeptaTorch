# Cumulative high-axis external seed runtime

This package adds physical-stride-aware external gradient seed admission to the cumulative HIA CPU runtime. The actual public entry has passed all **29 supervised phases**. Its final native image is `62068229238768f420f3b1187e7a609fab9a8810a7ce68f836852375d9b93a53`.

## Reproduce

Use Linux x86_64 with Python 3.12 and GNU Make:

```sh
make native-seed-axes-reproduce
python3 build/rankn-seed-axes-r41/python.py build/rankn-seed-axes-r41/example.py
```

The output directory must be absent. Set `HT_SEED_AXES_OUTPUT` to select another path. `HT_SEED_AXES_PYTHON`, `HT_SEED_AXES_COMPILER`, `HT_SEED_AXES_LINKER`, `HT_SEED_AXES_TIMEOUT` and `HT_SEED_AXES_SUPERVISOR_CHILDREN` select the documented build inputs; the qualified run used the original native process supervisor. The default entry restores the exact compiler and linker from the pinned repository archive, restores the source chain, checks four complete 46-file inverses, applies and reverses the thirteen-module public frontend, cold-compiles all 42 units and links once. It then runs every population listed below on the resulting image, including the public Python example and the original six launcher controls. Native tensor operations execute in HIA machine code; the reproduction does not import or execute PyTorch.

[QUALIFICATION.json](QUALIFICATION.json) binds the products and results. [The complete entry report](evidence/complete-entry.json), [actual Make request](evidence/complete-entry-make-request.json), [terminal state](evidence/complete-entry-make-terminal.json) and [complete stdout](evidence/complete-entry-make-stdout.bin) retain the execution record. Make exited 0; the entry took 492.4635503012687 seconds. Separate postchecks re-read all 2,609 accepted inputs with their complete bytes and nine physical identity fields, all 43 cold-build process streams, and 194,354 historical raw protocol frames.

## Source change and numerical behavior

Two complete HIA functions change from v21; all other 3,962 function bodies remain unchanged. The patch adds 14 instructions and no functions or calls. It coalesces neighboring dimensions only when their physical strides permit it, retaining noncontiguous gaps, offsets, the fastest non-reduced group and scalar/vector dispatch. The source retains all fourteen original compiler/linker limits.

The frozen fourteen-case reference was captured by real PyTorch 2.15.0+cpu, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, on the recorded AVX512 CPU with one thread. Native v21 passed 0/14 numerical cases; native v22 passes 14/14, with lifecycle and saved-wire replay passing in both runs. Exact binary64 checks include repeated backward calls, `grad = None`, held gradient aliases and physical-stride-sensitive rounding. [ALGORITHM.md](ALGORITHM.md) explains the dispatch and coalescing decisions; [REFERENCE.json](REFERENCE.json) pins the original oracle bytes.

| Same-image population | Actual result |
| --- | --- |
| Original tracked F64 / multiview | 32/32 and 8/8 |
| Independent F64 regression | 16/16 |
| Original reduction references | 6/6 |
| Original self-multiply controls | 16/16 |
| Tracked leaf seeds | 6/6 |
| New high-axis external seeds | 14/14 |
| Complex construction/refusal, alias, fill, capacity | 32/32, 64/64, 16/16, 72/72 |
| Original historical numerical cases | 2,130/2,130; 358,756 compared fields |
| Original protocol controls | 14/14 |
| Public client example | PASS |
| Original launcher controls | Four positive native sessions and two startup refusal cases |
| Unchanged old seed-domain observer | **4 PASS, 2 FAIL, preserved** |
| Independent actual-PyTorch checks for the two newly admitted geometries | 2/2 |

The old seed-domain observer expected rejection of two valid noncontiguous three-axis geometries. V22 admits them, so that observer still exits with its original two failures. Its expectations, raw responses and failure reports remain unchanged. The other four NaN-safety rejection cases still pass. A separate versioned transition qualifier compares the two newly admitted geometries with real PyTorch through three backward rounds and checks gap safety, retained gradients, released parents, lifecycle cleanup and saved-wire replay. The public summary therefore reports **4/6 original controls plus 2/2 independent positive cases**. It never relabels the old observer as 6/6. See [domain transition](evidence/domain-transition.json), [original failures](evidence/original-seed6-v22.json), [TRANSITION_REFERENCE.json](TRANSITION_REFERENCE.json) and [FINISH_BINDING.json](FINISH_BINDING.json).

The complete entry is derived from the published v21 entry by 28 exact replacements with a whole-file byte inverse. The original v18 execution engine is unchanged; a single separately bound summary replacement records the explicit domain transition. Launcher and complex qualifiers likewise retain their original case bodies and checks.

## Exact products and evidence

| Product | Bytes | SHA256 |
| --- | ---: | --- |
| HIA aggregate source | 13,105,801 | `edc94e4bca19b576e765427a0ab001d0c2c08cdf21893779c9336b3273d19424` |
| Source manifest | 7,983 | `2d83187954a061746ce1672283d491fcf704cfa57b1e63b0359f62f9d451d534` |
| Native image | 15,028,224 | `62068229238768f420f3b1187e7a609fab9a8810a7ce68f836852375d9b93a53` |

The image has 3,964 functions and 32,068 external calls, leaving 700 under the original 32,768 limit. No object files are reused by the public entry.

[Independent numerical raw evidence](evidence/numerical-v22.tar.gz) preserves 1,490 original files, including the fourteen-case baseline/candidate, original F64 streams and the domain transition with the old failures. [Independent cold and historical evidence](evidence/cold-legacy-v22.tar.xz) preserves 13,185 original files; its [receipt](evidence/cold-legacy-v22-receipt.json) indexes 220 rebuildable exclusions. Both archives were read back byte for byte. The complete fresh Make directory remains retained on the recorded host for separate archival publication; the published entry report and Make process logs come from that fresh run.

The [CI workflow](../../../.github/workflows/hia-rankn-seed-axes-r41.yml) runs this Make entry and archives the full output with executable permissions. Its [input closure check](evidence/ci-input-closure.json) covers all 506 recorded repository inputs with 37 sparse-checkout patterns. Remote Actions status is reported separately from the local qualification.

## Whole-project acceptance

This closes the qualified high-axis seed work on the bounded CPU runtime. Full PyTorch replacement remains **HOLD** across the original seventeen subsystem gates, including accelerator, distributed, serialization, compiler/export, data pipeline and complete operator/derivative coverage. The default runtime binding is unchanged.

