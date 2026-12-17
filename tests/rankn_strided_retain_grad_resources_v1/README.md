# Retained nonleaf gradient allocation recovery

This gate runs the exact 2478 HIA image against four declared resource cases. Its Tensor and gradient expectations come from the fixed, actually executed retained1908 Torch reference. It performs no host Tensor arithmetic.

The four cases cover transaction entry, the first retained backward, replacement of existing leaf and intermediate gradients on the second backward, and a first backward after a shared Version changes through an ordinary detached alias. Each uses its own native child. The original resource helper applies and restores a soft `RLIMIT_AS` to that child, with complete `/proc` status, maps, limits and process incarnation observations.

All four actual operations returned allocation status 3, preserved every committed Owner byte and mapping, and succeeded after restoring the limit and replaying the identical request. The three backward cases also compare all physical and logical gradient bytes, geometry, Version and ownership observations with the original actual reference. The replacement case has all three gradient bindings present before the refusal. The changed-Version case retains the original zero-stride geometry.

The native run produced 158 frames, 155 complete Owner observations and 13 rollback observations, including four actual allocation refusals and four recoveries. Complete independent readback consumed all 582 original files, 108,348,720 logical Owner bytes and 80 complete kernel process files. These controls do not identify a particular internal gather, multiplicity or allocation instruction as the point of failure.

## Execution

Use an isolated, unoptimized host Python for transport and literal comparison. The runtime argument must be the exact image admitted by the retained2478 reader.

```sh
python3 -I -S -B run.py \
  --native-producer ../rankn_strided_retain_grad_v1/native.py \
  --originals /absolute/path/to/frozen/resource-helpers \
  --runtime /absolute/path/to/native-first/heptatorch \
  --build-report /absolute/path/to/paired/report.json \
  --reference /absolute/path/to/actual1908/reference \
  --output /absolute/path/to/fresh-native-directory
```

Use `read_v2.py` with those same arguments, plus `--native` naming the original native directory. Its `--output` is a fresh JSON filename. It never launches HIA or Torch and never changes resource limits.

## Original predicates and preserved reader failure

`basis-run.py` and `basis-read.py` are complete immutable copies of the qualified 2436 resource producer and reader. `run.py` and `read.py` verify complete forward and inverse adaptations. The original pressure, kernel limit, request framing, Owner reconstruction, actual-state comparison and mapping predicates remain intact.

The first reader reached a gradient getter and reported that its historical resource Replay class lacked `attempt`. That failure is retained. `read_v2.py` appends the entire unchanged attempted-frame class from the retained1908 complete reader, using the resource driver's existing protocol objects. It proves the whole previous resource reader inverse and preserves every actual resource and numerical comparison. The original native run and its frozen source were not rerun or edited for this reader correction.

This resource qualification applies to its four declared cases on exact2478. It does not transfer the separate retained1908 numerical qualification, inherited4984 qualification, or any result to the later combined image.
