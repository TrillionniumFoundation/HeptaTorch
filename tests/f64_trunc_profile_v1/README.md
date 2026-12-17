# Actual Torch F64 trunc profile gate

The explicit `compatible-preserve` profile passed the complete unchanged
rounding, legacy F64 and join suites on one freshly compiled 2,433-function
HIA executable. Every numerical expectation comes from a fresh call to the
unchanged, SHA-pinned actual Torch collector under `MKL_CBWR=COMPATIBLE`.

| Complete suite | Actual population | Native frames | Owner observations | Native sessions |
| --- | --- | ---: | ---: | ---: |
| Rank-N rounding | 322 recipes + 12 retained views; 2,004 calls | 3,843 | 4,194 | 23 |
| Legacy F64 trunc/floor/ceil/frac | 92 recipes; 368 calls | 849 | 1,131 | 7 |
| Join promotion | 658 cases; 591 successes and 67 actual errors | 2,084 | 2,256 | 23 |

The original gates also passed 78 rounding protocol refusals, 12 legacy
protocol refusals, 37 join controls, 428 stale-input rollbacks in the two
rounding suites, six join lifetime cases, and twelve real allocation failures
with the original smaller-request recovery checks. The rounding suite compares
134,256 elements and legacy F64 compares 68,960 elements exactly. No tolerance,
NaN normalization or weakened numerical predicate is introduced.

## Reference collection

```sh
python3 -B tests/f64_trunc_profile_v1/collect_reference.py \
  --python /path/to/pinned-torch-python \
  --suite rounding \
  --profile compatible-preserve \
  --output build/compatible-rounding-reference
```

Run the same command with `--suite legacy` and `--suite join`, using separate
fresh output directories. The wrapper sets `MKL_CBWR=COMPATIBLE`, selects ATen
AVX2, sets the original three thread limits to one, and clears
`MKL_ENABLE_INSTRUCTIONS` before importing Torch. It calls the frozen collector
without replacing its functions or rewriting any result bytes.

The original observations, report and other collector outputs remain intact.
`profile.json` separately records the selected environment, final environment,
complete CPU info and mapped-library identities, Torch configuration, every
old collector/wrapper source hash, and every original output hash. The parent
capture process retains full stdout, stderr, EOF and exit status.

The qualified local host was an Intel Xeon Platinum 8573C with glibc 2.41.
The actual Torch build reports oneMKL 2024.2, build 20240605. Neither public
`mkl_cbwr_get` nor `MKL_CBWR_Get` is exported by its pinned CPU library, so the
sidecar records the actual MKL mode as unavailable. It does not present the
environment variable as a measured internal mode.

The exact reference remains Torch 2.15.0+cpu, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with all three original loaded
member hashes checked before and after collection.

## Native execution and strict admission

```sh
python3 -B tests/f64_trunc_profile_v1/run.py \
  --suite rounding \
  --profile compatible-preserve \
  --binary build/compatible2433/native/heptatorch \
  --build-report build/compatible2433/native/build.json \
  --expected-source-sha256 81cecfcff474d965a04c7bd8e7d464f16e09cceaedec4c3d536c4c28ccd1c608 \
  --expected-parent-sha256 dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d \
  --reference build/compatible-rounding-reference \
  --output build/compatible-rounding-native
```

Repeat for legacy and join with their respective references and destinations.
The adapter imports the unchanged native gate and changes only its binder
reference. Numerical, geometry, ownership, release, refusal, rollback and
allocation predicates execute unchanged. Join's original kernel admission is
also executed unchanged.

`cold_build.py` is a checked mechanical derivative of the frozen rounding
binder. Only its source-admission region and callback parameter differ;
every compile/link/process/object/stream predicate is byte-identical. The
profile admission additionally proves the complete source inverse to the
explicit parent SHA, checks both retained scalar bodies, and checks every
unchanged inherited function. Every native object is fresh, all inputs and
outputs are checked, and the executed ELF equals the actual linker output.

## Observed bit differences and host comparison

Against the prior local quieting reference, exactly 65 rank-N trunc results
(225 words) and 19 legacy trunc results (49 words) differ. Each difference is
the signaling-NaN quiet bit; sign, payload, geometry, source bytes and every
other operation's complete result snapshot remain identical.

All 334 input/source snapshots and all 2,004 output snapshots also match the
recorded hosted common2035 reference from workflow run 49769909382, job
153329390711. This is a comparison to that retained reference, not a claim of
fresh hosted execution of the profile image. Intel's
[CNR documentation](https://www.intel.com/content/www/us/en/docs/onemkl/developer-reference-c/2025-0/reproducibility-conditions.html)
does not guarantee identical NaN bits generally. Each host/profile is therefore
qualified by actual reference collection and exact native comparison.

The initial wrapper metadata listed incorrect unused join success/error
counts. Correcting those counts triggered the source-stability guard in an
in-flight collector. The original lock and failed attempt are retained; all
three reference populations were then collected in fresh processes and fresh
directories with the final sources. No frozen collector, input or numerical
expectation was altered.

`qualification.json` records compact source, native, reference and report
identities. Complete raw frames, Owner observations, references and build
streams remain in the development run directories. Independent pure replay,
full installation archival custody, global default promotion and full PyTorch
rewrite completion are outside this qualification.
