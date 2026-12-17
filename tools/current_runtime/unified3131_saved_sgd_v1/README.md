# Complete Saved3125 and quiet-NaN SGD join

This independent source package reproduces the complete original 3124-v2 and
3125 producers before combining their whole function bodies. It does not change
the default runtime profile or transfer either predecessor's numerical qualification.

The actual Primary source run completed in 40.402304985997034 seconds with exit
code 0, empty stderr, and all 159 complete inputs unchanged. It produced 3,131
functions and 10,248,806 source bytes with SHA-256
`bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d`.

The complete source-admission file was created and hashed by the actual reader
(1,889,960 bytes, SHA-256
`ca2a39770f3b11429d7e546a393ac7e32a0e3b2069cdda81389fd08bd59c03bb`).
Its full contents were not retrieved: the tool truncated the large response and
the next request encountered an environment recovery timeout. The exact returned
partial output, its omission marker, and the observed successful terminal are
preserved under `evidence/source-v1/`. No reconstructed JSON is presented
as that original full proof. A fresh source run recreates the complete proof.

## Exact composition

| Complete input | Bytes | SHA-256 |
| --- | ---: | --- |
| Current Saved3125 parent | 10,237,090 | 16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5 |
| Original elementary-chain3118 | 10,198,862 | 2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d |
| Original base3112 | 10,173,445 | 2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17 |
| Original Saved3061 donor | 10,020,515 | c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393 |
| Original seed2812 donor | 9,219,023 | 768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b |

The unchanged 3124-v2 producer regenerates its whole quiet-NaN source
(10,210,578 bytes, e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b).
The unchanged 3125 producer regenerates every byte of the provided parent.
Only the three original SGD entries `command_argument`, `f64ad_step`, and `sgd`
and their six original helper bodies are taken from the corrected SGD source.
All 3,122 other parent bodies, including the changed backward and all seven
Saved/seed helpers, remain byte-identical. Relative to base3112, the joined
image changes seven functions and adds nineteen; none are removed.

Validation recovers every byte of the original3125 and original3118, and
explicitly reconstructs original3124-v2 using its original function ordering.
It checks all 3,131 function bodies, the entire internal call arity and acyclic
graph, the same nine external callback names and arities, all twenty original
readonly admission closures, and five actual corrupt-source rejections.
The nine baseline external callbacks remain external; no new missing function
is silently accepted.

The SGD value and route bodies do not call the public backward entry directly.
The original clone step still calls the unchanged public seed. Nevertheless,
new backward output followed by SGD, and Saved graph reuse after SGD mutates a
parameter Version, require actual same-image regression. Source compatibility
does not establish those numerical results.

## Source API

```python
compose(parent3125_path, chain3118_path, saved3061_path, seed2812_path, base3112_path)
```

Run the full producer with assertions and isolated imports:

```bash
python3 -I -S -B tools/current_runtime/unified3131_saved_sgd_v1/compose.py \
  --parent /absolute/3125.hepta \
  --chain-parent /absolute/3118.hepta \
  --saved-donor /absolute/3061.hepta \
  --seed-parent /absolute/2812.hepta \
  --base3112 /absolute/3112.hepta \
  --output /absolute/new-source-output
```

`inputs-lock.json` fixes all 153 complete repository inputs, including the
composer. The lock itself plus all five full aggregate inputs account for the
159 before/after inputs in the completed original source run.

## Paired cold-build entry

The new paired driver is a complete 15-edit reversible specialization of the
frozen 3125 driver. Its entire predecessor is then reversed through the original
12 edits to the complete 2806 driver. The launcher has a separate four-edit
whole-source inverse and actually verifies both original driver layers before
executing. The complete native compiler, image16 linker, fresh-object, process,
timeout, input-stability and artifact-inventory predicates remain unchanged.

```bash
python3 -I -S -B tools/current_runtime/unified3131_saved_sgd_v1/build.py \
  --project /absolute/repository \
  --parent /absolute/3125.hepta \
  --chain-parent /absolute/3118.hepta \
  --saved-donor /absolute/3061.hepta \
  --seed-parent /absolute/2812.hepta \
  --base3112 /absolute/3112.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/stack-linker-session \
  --output /absolute/new-paired-output \
  --timeout 1800
```

The two complete native inventories must be identical, including every source,
object, tool, linker request, diagnostic stream and ELF. Unit and artifact
counts are observed from the actual new builds using the original predicates;
the previous 184-artifact observation is not fabricated as a new result.
The builder's full text forward/inverses were replayed in JavaScript after the
Primary environment became offline. Actual Python compilation/help and cold
execution of this new builder remain pending. No new ELF hash is assumed.

The original resource supervisor remains an external execution requirement;
this source package does not lower a native or reference budget. All historical
source-only results and retrieval failures retain their original scope.
