# Fixed R53 typed-owner successor measurements

The successor is executable
`0ab903cf3efe08534ee336da88c91c6f8396fef063c1ae918224cde560d4ccb2`, built
fresh from the 110-file source index
`aed0d8bc1af023a3430fd26e67388806a6f5e1f9947d19b510020a3ace1f88a2`.
The source materializer and its complete source evidence are in
`tools/current_runtime/integrated_typed_owner_r53_v1`.

The unchanged R52 typed Weak/StrongHold population improves from 6/38 to 38/38
on both clients. The unchanged Parameter population improves from 1/33 to 29/33
on both. The remaining Half/BF16 strided and F32-to-F64 Parameter backward
failures are retained. The unchanged five ordinary R53 populations pass 328/328
on each client, totaling 656 cases and 38,217 native frame pairs.

`run.py` executes the original published typed38 or parameter33 controller,
then reads each complete case and raw native frame using the original published
wire reader. Its frozen input and plan files preserve the original case counts,
order and contents. Python is used for orchestration and independent exact
expected values; the measured tensor and ownership operations execute in HIA.

`ordinary.py` reuses the frozen integration controller's original command
construction, complete build-custody check and suite/frame readers. It executes
exactly sum76, requires160, adam40, truth26 and sgd26 on both clients. Its report
explicitly has `total=656`, `full680_qualified=false` and
`page12_executed=false`. The known complex page cases need the separate complex
integration. The final combined image must execute the unchanged full 680.

```sh
python3 -I -S -B tests/integrated_typed_owner_r53_v1/ordinary.py \
  --candidate /absolute/source/candidate \
  --source-index /absolute/source/SOURCE_INDEX.json \
  --source-index-sha256 ACTUAL_SOURCE_INDEX_SHA256 \
  --binary /absolute/cold/native/heptatorch \
  --expected-sha256 ACTUAL_EXECUTABLE_SHA256 \
  --build-report /absolute/cold/native/build.json \
  --output /absolute/fresh-ordinary-regressions
```

## Retained records

`evidence/BASELINES.tar.xz` and `BASELINES_INDEX.json` retain all 142 original
joint-image case processes, their raw requests/responses, aggregate and
individual reports, complete executed clients and original R52 readers. The
independent before readback accounts for all 2,981 frame pairs.
`BEFORE_READBACK_CONTROLLER.py` is the exact source identity used for that
readback. It is retained as evidence, not as a new native acceptance controller.

`evidence/historical-r52-parameter` retains the complete published nine-run
Parameter archive, its original manifest, complete original four-failure
reports and an actual full readback of 2,284 members, 297 native processes and
22,804 frame pairs. Development relink results in that archive remain labeled
as historical observations on other images.

The first successor typed wrapper failure is retained as well: it classified
the original client's fixed ComplexHalf compatibility warning as disallowed host
stderr. Both original 38-case runs had already passed with clean native stderr.
The corrected wrapper preserves that exact warning and still rejects other host
stderr; all original test and native-process expectations are unchanged.

`package.py` packages the full actual successor source, all original cold build
files, the complete initial and final typed runs, the complete Parameter runs,
all 656 ordinary case records, and the complete consumed controller sources.
Every member is read back before its compressed index is written. The packaging
gate requires typed38 and ordinary656 to pass and requires Parameter33 to be
complete without promoting its failed cases.

The complete successor archive is 14,750,168 bytes and is committed as two exact
byte parts to fit the upload transport's single-request limit.
`evidence/successor/ARCHIVE_PARTS.json` pins their contiguous positions and the
unchanged complete archive identity. Reassemble it into a fresh output file with:

```sh
python3 -I -S -B tests/integrated_typed_owner_r53_v1/restore_archive.py \
  --output /absolute/fresh-COMPLETE_SUCCESSOR.tar.xz
```

The restored archive must have SHA-256
`a972bc383a4a242270bb05d131f46a572c080844659c34e99fcdd6782c558514`.
Its 6,586 members and the original compressed member index are unchanged.
