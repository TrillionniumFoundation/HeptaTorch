# F16/BF16 comparison qualification

The frozen `rankn_half_compare_v1` HIA image passes the declared finite CPU
comparison population. The profile remains a build identity; the runtime
qualification and original small reports are in `reports/`.

## Accepted population

| Group | Recipes or transactions | Native comparison calls | Additional checks |
| --- | ---: | ---: | --- |
| Full numerical matrix | 1,894 | 11,364 | 22,849,896 literal Bool values and all eleven snapshot fields |
| Refusal controls | 172 | Refused atomically | Entire Owner, pointer and length restored |
| Retained views | 10 view lifetimes | 60 | Private roots survive release; fresh independent outputs |
| Real allocation failures | 12 | Refused with status 3 | Actual 24 MiB address-space limit |
| Recovery after OOM | 12 | 12 | Same native processes recover and reclaim all owners |
| Limited-scope report regression | 1 | 6 | Exactly six values; no exhaustive-coverage claim |

The full numerical matrix includes 916 rank/layout/IEEE-pair cases, 50 huge
empty or extreme-stride cases, and 928 exhaustive word-sweep vectors. Every
16-bit encoding is presented on both sides for all six comparison actions.
The sweeps include identity, sign reflection, adjacent raw words, adjacent
values in independently decoded numerical order, a bijective permutation,
and twelve scalar anchors on both sides. This covers all 2,046 F16 NaN
encodings and all 254 BF16 NaN encodings, including both signs. It does not
claim the entire 2**32 Cartesian pair product.

The exact Torch fields are dtype, shape, strides, offset, numel, width,
storage bytes, complete physical bytes, logical bytes, version, and view
state. Every native numerical case also checks fresh Storage and Version
identities, unchanged complete inputs and earlier outputs, output survival
after releasing the inputs, and complete reclamation after final release.

## Independent reference and physical replay

The reference is actual CPU Torch 2.15.0+cpu at the fixed git revision
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. A separate decoder interprets
F16 with CPython `struct` and BF16 through exact binary32 word expansion,
then computes six ordinary Python comparisons.

Before and after the actual reference calls, the original custody predicates
check all 12,567 fixed wheel members and their installed modes, plus 8,399
copied Python/support files. The installation uses ordinary independent
inodes and one exclusive private lock. `reference-manifest.json` pins the
entire report and compressed observations.

The full native run used 119 completed child processes, 19,059 frames, and
18,940 complete Owner observations. The independent wire decoder replays
every original frame and consumes every retained Owner/CAS block. The
semantic checker is shared with the native controller; replay is not counted
as a second independent numerical oracle. Controls add four completed native
children, 346 frames, and 474 Owner observations, also replayed completely.

## Reproduction and scope

Run the scripts with Python `-I -S -B`; run `reference.py` with the fixed
Torch interpreter and `-I -B`. The reference requires explicit `--prefix`,
`--wheel`, `--copied-manifest`, `--lock`, and `--output` arguments.
Its reader checks the complete original producer and reference identities.

Native execution takes `--binary`, `--build-report`, `--reference`, and
`--output`. Replay takes `--execution`, `--build-report`, `--reference`,
and a new JSON `--output`. Controls use the same complete build reader and
offer actual execution or retained replay through their explicit CLI modes.

The final controller revision was run again for the entire numerical and
control population. A small separate run confirms that `--limit 1`
reports one case, six calls, six values, and absent exhaustive coverage.
Earlier complete successful records are retained separately; they do not
supply qualification to a changed controller revision.

Raw evidence remains outside Git under
`/home/qq/heptatorch-work/20261213-b0926bb42477/acceptance/half-compare1613-r2`.
The fixed reference is under `references/half-compare-private-r2` in that
same work directory. Two independent native cold builds are under
`builds/half-compare1613-cold1` and `builds/half-compare1613-cold2`.

This qualifies same-dtype, noAD CPU F16/BF16 comparisons in the declared
rank/shape/storage domain. It does not qualify mixed-dtype promotion,
autograd, mutation, GPU execution, or a complete PyTorch rewrite.
