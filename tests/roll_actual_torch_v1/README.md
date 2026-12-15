# Complete actual Torch roll reference

The original collector executed all 4,602 frozen recipes with CPU Torch
`2.15.0+cpu`, build `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
The collector, recipes and original observations remain unchanged. Archive and
restore helpers are separate from that original collection.

| Item | Original identity |
| --- | --- |
| Collection source commit | `84d98e03e57dc938c032dbac1d3ed57c9e85d48c` |
| Collection job | `1a279410527-10ced-1d173` |
| Archive/readback job | `1a279482967-10ced-1d1df` |
| Archive bytes | 4,140,962 |
| Archive SHA-256 | `2701dd861ec573f3f7fb1213774c0a2b32f039a31878a4bd4423a48bdc3a1d3e` |
| Manifest SHA-256 | `1fe26494c1f064ab365910b9015643b7848d131ffa99c412390b9bdf734588e3` |
| Original files / bytes | 48 / 28,257,004 |
| Tar members | 49, including the embedded complete manifest |
| Fixed collector source files | 19, plus the separately recorded collection driver |
| Actual observations SHA-256 | `b8e95d72d8108b7bd97e46413aee734c28c2719a3592c31dd40c7c94c348d5d1` |
| Population SHA-256 | `c254082feb64c23ca68264249eb4f7ab8caa490c9242244441f18d45d12288be` |

Both jobs reached authoritative terminal success with exit 0, complete durable
output and confirmed terminal publication. Their actual tool status and complete
stdout/stderr responses are retained in `evidence/roll-actual-torch4602-v1`.
`archive.py` requires that authority and the completed source/installation checks,
then reads every tar member back against the original complete bytes and mode.

The archive was transferred in 64 chunks, each at most 65,536 bytes, all requested
against the same immutable remote version:
`2067:19661168:4140962:1797331108198319771:1797331108198319771`.
Each complete chunk hash, offset, next offset, EOF and total size is retained
under the evidence directory's `transport` tree. `restore.py` checks every chunk,
the fixed whole archive and manifest, all regular normalized members and modes,
and the original external job authority. The local archive carrier also retains
its recorded mode.

Restore into a new directory:

```bash
python3 -I -S -B tests/roll_actual_torch_v1/restore.py \
  --transfer evidence/roll-actual-torch4602-v1 \
  --output build/roll-actual-torch4602-reproduced
```

The restored tree contains all original source files, raw observations,
installed-member manifests, before/after library maps, supervised process streams,
outer 17,482-file installation inventories and job authority. The original wheel
and private installation binaries are not copied. The collector checked all
12,567 immutable wheel members and the complete private installation before and
after execution.

Pass the restored `observations/roll` directory to the native runner's
`--reference`. The unchanged `reference_rows.py` validates the complete frozen
inputs, original sources, installation records, maps and observations. It does
not run Torch again.

## Actual observations and scope

| Population | Actual Torch successes | Actual Torch errors |
| --- | ---: | ---: |
| Accepted native comparison domain | 2,820 | 1,134 |
| Separate native profile refusals | 0 | 648 |
| Complete population | 2,820 | 1,782 |

The 648 native profile labels stay separate from the 3,954 accepted-domain
comparisons. Their original upstream error outcomes are retained.

All 2,820 successful outputs have public `is_view=False` and Version 0: 828
flatten calls and 1,992 explicit-dimension calls. Comparing the entire actual
population to the frozen analytic model found 828 view-metadata differences and
240 additional actual argument errors. In cases where both succeeded, all other
checked geometry, dtype, physical/logical bytes and Version fields agreed;
Bool payload differences were zero.

The pre-correction combined2174 ELF
`f2e5a0dc48f12be9f41aa613e4701060fa4726445d10f38b3c1d865ed1298bc6`
was actually run against these observations. It exited 1 on the first case with
`('is_view', True, False)`. The original failure remains in
`build/dual-roll2174-roll-actual-first-v1`; the full model/actual census is in
`build/roll-actual-torch4602-model-differences-v1.json`. Its earlier analytic pass
is not an actual differential pass.

These observations support a separately admitted correction layer. They do not
qualify the old image, a later image, the full original AD regression, or the
complete PyTorch rewrite.
