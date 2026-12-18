# Independent replay of all 72 saved physical-division cases

The complete two-dtype population passed this independent saved-artifact replay: 72 cases, 72 original backward calls, 1,584 original request/response frames, and 4,032 ordered Owner observations. The reader exited 0 in 6.602 seconds with 292 bytes on stdout, empty stderr, and both streams at EOF. It did not run native code or import Torch or NumPy.

The replay reconstructs every one of the 22 commands per case, including the original leaf and holey-seed storage, exact nonempty view geometry, two clones, retained-gradient queries, backward request, all three gradient acquisitions, and every release. Each request body is compared byte for byte. Responses are decoded independently and joined with the entire event and transport ledgers.

All 1,381 unique Owner files are fully decompressed with CRC/EOF checks, totaling 964,653,120 original bytes. Complete typed descriptor, public-object, Storage, and Version records are decoded from those bytes. All 13,824 logical gradient words and 13,824 physical gradient words for the leaf and both retained clone gradients match the saved actual Torch observations, including exact layout and Version. Initial and final leaf, seed and view storage, including holes, is checked in full. Both retained queries leave every Owner byte unchanged. Cleanup checks every row of all eight object tables and every remaining descriptor-page ownership record.

The complete original native report is 4,856,262 bytes with SHA256 `2937d56ec3c40cc0d7bbb8a720938fbeb9b6bf784b2f970fa6f609d3c010fcb9`. The exact native image and the full before/after cold binding remain the original 2939 image and binding. All 1,758 original input files were fully reread at the end and retained their bytes, modes and physical identities.

## Original BF16 failure remains a failure

The Half 36-case reference report retains its original PASS verdict. The BF16 36-case manual-layout diagnostic retains its original `FAIL` verdict and complete error/equality fields. That diagnostic's actual observed leaf and retained-clone gradients are the numerical expectations here. Its unsuccessful manual-layout comparison is not converted into a success, and no counterfactual layout is substituted for an actual observation.

The public gradients checked by this replay are the leaf gradient and the two retained clone gradients exposed by the original native fixture. This report does not claim an additional observation of an internal native intermediate that the original fixture did not capture.

## Explicit shared basis and limited scope

The fixed original 6,156-byte Memory decoder is shared. Wire parsing, physical-input reading and cleanup utilities are reused from the separately published independent Half replay (`c1f426cf8d258b616baab896e5ad5f08590ea593`). `basis-replay.py` preserves its entire 37,409-byte source. The new reader applies exactly one complete-file-invertible dtype guard extension to decode types 5 and 6, then requires every observed tensor to have the independently fixed dtype for its case. All other complete definitions in that basis are unchanged. The exact source transformation is recorded in the complete report.

Numerical expectations come from the unchanged actual fixed-PyTorch reports. This is an independent physical/protocol replay, not a second numerical oracle, a new native run, or a transfer of original876/joint35 qualification. The original four Owner predicate bodies and complete eight-table cleanup body are compared with their fixed original source. An audit hook prevents subprocess execution and Torch/NumPy imports inside the replay.

## Complete evidence

`complete-report.json.gz` contains every field of the 5,899,789-byte report, whose SHA256 is `6effdc9ba04c7a3c99a1db8c8ee758a92ee1b7ae3d83cdc33930100c3e23089e`. The gzip is 586,546 bytes with SHA256 `0860f5ec5d1afbabb374e5f4aae19c824bfe145c31d92f50961e6fbd72268613`. The reader, unchanged shared basis, supervisor, exact request/start/terminal, and complete streams are preserved alongside it. The Library evidence ZIP stores the full uncompressed report under `actual-v1/report.json`.
