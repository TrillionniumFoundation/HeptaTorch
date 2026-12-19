# Complete-function partition repair for floating cumprod3844

The original immutable 11,467,620-byte projected source (`985e92519d736ec0b3519a9c7e3e26178583fbfafa6753c7f4b5594309c3378a`) produced 32 units under the original capacity planner. This adapter first runs the complete unchanged refinement program, including reproduction of the original capacity report and all original unit bytes, then invokes the complete unchanged original dynamic-programming planner on the checked refined topological order. The aggregate and every function body remain unchanged.

```
python -I -S -B source-package/repair.py \
  --capacity-basis /absolute/original/capacity-package \
  --original-partition /absolute/original/preflight/partition \
  --runtime /absolute/original/preflight/projection/aggregate.hepta \
  --output /absolute/new/repair-output
```

`--capacity-basis` must contain the original `partition.py` (9,154 bytes, a630e077...) and its original `frozen-builder` directory. `--original-partition` must contain the complete original 32-unit report, manifest, and units, with every original input still available at its recorded physical path. Both stages reread their original inputs and preserve complete whole-unit inverses. The final build manifest is `repair-output/partition/manifest.json`; use `repair-output/partition` as the source root for the unchanged original image16 portable builder. The other actual files and reports remain alongside it.

The fixed expected result is 31 units, 3,640 functions, and 30,931 external call sites, under unchanged 32,768 total call capacity, 7,000 assignments per unit, 256 total signatures, and all original source limits. The repair wrapper rejects any other result. Native object, image, stack, and process limits must still be executed by the original full paired builder; this source adapter does not grant numerical or original35 qualification.

The earlier repack v1 source and complete inverse are retained. Its informational `complete_original_algorithm_source` value accidentally named the builder SHA; v2 explicitly records separate complete planner and builder pins. That report-label defect did not change the pinned planner actually invoked. The original 32-unit failure is preserved. No original source, root-owned build, native executable, or reference is overwritten.
