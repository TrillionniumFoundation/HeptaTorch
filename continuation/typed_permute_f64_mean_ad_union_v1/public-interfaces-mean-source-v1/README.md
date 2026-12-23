# Public11 and corrected mean on the typed-permute/F64-mean native union

This is a complete source-first candidate. It combines the eleven original Tensor interfaces with the corrected public mean runtime, while using the complete typed-permute/F64-mean HIA union as the only eligible executable source. This batch does not activate a package, instantiate a Runtime, compile HIA, execute native tensor operations, or execute Torch.

## Complete implementation and provenance

The candidate retains every corrected mean declaration except Runtime._load. It inserts the two complete original public11 blocks, covering Tensor.dim, ndimension, ndim, element_size, itemsize, nbytes, storage_offset, transpose, swapaxes, swapdims and t. The original Runtime._permute body is byte-identical across the base, public11, corrected mean, native-union and new candidate runtimes. Tensor.sum, Tensor.mean, the functional mean export, and the complete F32/F64 dispatch implementations remain the corrected mean bodies.

runtime-loading-component.json contains the complete seven runtime/initializer endpoint sources, five complete edit steps, and four full forward/inverse routes. It can reconstruct and restore the public11 parent, corrected mean parent, native-union runtime parent and original initializer. It also contains the entire old and new qualifier sources and all seven exact qualifier edits. Each physical artifact in this batch is smaller than 1 MiB; the complete source component is 872415 bytes.

The initializer is the unchanged corrected mean initializer at continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py, blob 5dc389d0a4fe82f0b5e8fd1a557107aa4d293215. It performs the actual relative imports and original absolute optimizer bridge imports. No manual public export aliases are substituted.

## Strict native union admission

The only active runtime profile accepted by this candidate is profiles/typed-permute-mean-union-runtime.json, with schema heptatorch.typed-permute-f64-mean-ad-union.public-isolated-runtime-profile.v1. Its source must be the exact 13,364,372-byte union aggregate fb04edb4b5f06e2dd263458b5378da51ca63c7c1, SHA256 412441fae984de865fa50ff3dfa1c28e440b6211ffc46730d5ab88a540fdcda8.

Runtime._load differs from the current union loader by exactly four explicit literal substitutions: the complete qualifier identity, its installed filename, its module name, and the public-surface proof flags. There is one _load method and no alternate old-image loading method. The old training source specification remains a fixed source of helper and ancestor identities; the candidate never loads an old training runtime profile as an execution fallback.

package_verifier.py reconstructs the whole qualifier from the unchanged ca2a951ddf5b6465d13d01e08f07c229f5054bb4 parent and seven explicitly allowed source changes. It then verifies the complete composition of all runtime parents and every retained method using actual Python AST source spans. The new qualifier retains the entire 9546-byte original union SOURCE/build/object/ELF/stack/process/Owner admission body. It still re-reads both complete64-object cold builds, all130 compiler/linker terminals, original Owner probe preparation, exact 31,837 main relocations and 45,408 source calls, and the unchanged separate common build fixture. Both original core-suite fixture/plan/adapter parents remain bound.

The new qualifier additionally admits the complete public source composition and the unchanged corrected initializer. Its proof explicitly says Tensor_operations_unchanged=False and public_surface_exactly_composed=True. It does not transfer an old image's numerical qualification.

## SOURCE execution

fixture-input.json pins 307 unique physical source inputs (37423190 bytes), including the complete three parent input populations, all23 original Tensor package roles, unchanged values/nn/optimizer sources and bridge, and all new programs. The actual SOURCE runner compiles all 138 distinct declared Python files. Fourteen declared program roles are also passed through the unchanged public mean import-control helper, with their complete code compiled before package imports.

The new source_controls.py imports the complete original mean driver and source helper. It directly invokes the original five package import/identity/refusal/cleanup controls, without rewriting their function bodies. In the two successful real package imports it checks all eleven actual public descriptors, signatures, qualified names, globals and physical source bodies: 22 additional interface checks. Four additional rejection controls cover a changed complete mean parent identity, changed qualifier identity, changed caller fixture hash and an actually malformed complete qualifier string. No Tensor or Runtime instance is constructed.

The new verifier also binds the already captured original union pipeline SOURCE result 17c28b5f97c18ef3b1b4373b897541fe810c9bab. That immutable parent result records actual CPython success for seven complete Python compiles, six actual module imports and eight controls. Its scope is source-only; it does not qualify this new source candidate.

The dedicated workflow is .github/workflows/hia-public11-mean-native-union-source.yml. It checks out the exact triggering commit and all 308 required physical paths, pins the fixture and runner before execution, and runs CPython3.12 with -I -S -B under a 900-second timeout plus30-second termination cleanup. The job is bounded to30 minutes. Its run step derives PUBLIC_UNION_SOURCE_SCOPE from RUNNER_TEMP and writes GITHUB_ENV; runner.temp is not used in jobs.source.env.

Complete report and stderr bytes are emitted only after the source process has stopped, with complete identities and 24,576-byte base64 parts under a512 KiB total raw cap. The full stdout stream is retained in the artifact and has a separate whole-file identity; the report is not duplicated into console through stdout. Artifact upload always runs and includes hidden files. All complete/partial result directories and the declared fixture remain available in the artifact.

## Qualification boundaries

The new candidate has not yet run under CPython or native execution during authoring. Hosted JavaScript reconstructed the complete source routes and inverses; CI performs the actual Python compilation, imports and source controls. A successful SOURCE report must not be reclassified as compiler, native, Torch or full PyTorch acceptance.

Both original public numerical suites remain unchanged as separate future qualification dependencies. The public11 parent declares76 paired cases and2 controls per cold. The corrected mean parent declares75 paired cases and24 controls per execution, with Tensor and functional call forms:300 planned comparisons and96 planned controls across both forms and both cold images. This batch executes neither suite and changes no tolerance, Owner predicate or comparator.

The finite mean scope remains the corrected parent's scope: admitted global F64 mean only with dim=None and keepdim=False; the complete inherited F32 dimensioned methods remain present. Public11 transpose calls continue through the unchanged original public _permute restrictions. This does not claim broader dtype, rank, derivative or PyTorch compatibility.

## Reproducible source command

Use a complete checkout containing all fixture pins:

```sh
python3.12 -I -S -B continuation/typed_permute_f64_mean_ad_union_v1/public-interfaces-mean-source-v1/source_controls.py \
  --repository "$PWD" \
  --fixture "$PWD/continuation/typed_permute_f64_mean_ad_union_v1/public-interfaces-mean-source-v1/fixture-input.json" \
  --fixture-sha256 4806f12c937cace23ae508c99c32a4bc9b7233b846811f70f7f61af98e8d59fa \
  --output /a/fresh/canonical/source-result
```

The parent or publisher owns all commit/ref mutations and actual CI evidence capture. This batch supplies complete immutable blobs and before:null publication preconditions only.
