# Actual common2671 cold build

The source composition described in `README.md` has now completed a fresh native
build. All 51 original portable partitions compiled and linked in 52 actual
native processes, with no reused object, nonzero exit, stderr bytes or missing
terminal stream. The source is
`86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8`;
the 10,235,904-byte executable is
`94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8`.

`build.py` derives the complete frozen standalone60026 build driver in memory.
Its complete inverse restores every original byte. The explicit common parent,
donor parent, output profile, report schema and additional derivation custody are
the changes; all original compiler, linker, partition, stack, ABI, process and
before/after composition checks execute. `cold-build-v1.json` records the actual
build and an additional full read of every native input, object, linker request,
process output and stderr file.

```bash
python3 -I -S -B tools/current_runtime/unified_isfinite_logical_not_v1/build.py \
  --parent /path/to/common2662/aggregate.hepta \
  --donor-parent /path/to/exact2547/aggregate.hepta \
  --compiler /path/to/stack-module-compiler \
  --linker-image16 /path/to/generator-session-linker-image16 \
  --output /fresh/common2671-build
```

The actual outer run took 42.091 seconds. It used an explicit workspace output
and workspace `TMPDIR`, with a 384 MiB free-output floor and 512 MiB available
memory floor. The separate shared `/tmp` filesystem was observed but was not an
admission guard for this workspace-only build. The recorded complete controller
inverse identifies this resource profile; it does not report a pass under the
earlier 700 MiB `/tmp` profile. Original native input, object, image and stack
limits are unchanged.

This result qualifies the cold build. Same-image numerical, graph, retained
gradient, lifetime, allocation and complete raw replay gates remain separate.
The frozen source-only proof keeps its original pre-build identity. No previous
standalone runtime result is transferred to this common image, and the default
runtime and full-contract registry are unchanged.
