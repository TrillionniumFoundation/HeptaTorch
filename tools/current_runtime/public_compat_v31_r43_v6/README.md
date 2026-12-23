# V6 current public API and Mul5 ABI qualification

The public10 qualifier and original test bodies run against native image 272ce54e345e89822bc65c7c3ce32d105e2325376cffaf3f02ca54adc4beef1f. The frozen 34-file source snapshot is bound to commit 89c8c07e2972fabc0ae3d6023eac066c44efcf5a. Relative to the earlier V30 public snapshot, only the already-published _tensor.py Node-query change differs; the other 33 files are identical.

## Results

All ten public groups passed. They cover 100 low-rank numerical cases, independent replay of 100 cases and 7,010 frames, twelve negative controls and 365 frames, the original query16 and no-grad20 groups, client38, mode34, diagnostic3, live32 and reference-lifetime14. The client/mode/diagnostic groups include local mocks and are not all native numerical cases. The qualifier retained all 41 input pins and 38 staged files without byte or physical-identity changes. The current-public10 report is b837827ac6a1c9dd558b70773625ef3a84e6573d0162d71231ae27025c6dbeb3 (18,758 bytes).

The unchanged Mul5 ABI r2 runner passes all 16 cases on both V5 and V6, with 16 lifecycle checks, 16 wire replays and 880 frames on each image. Eight new-client and eight old-client cases cover F32 rank 2 and F64 ranks 2, 5 and 64, with self and distinct multiplication. The new client checks the complete 48-byte response, immutable Node identity and repeated weak-cache reads; the old client explicitly refuses the new type. All 152 decoder mutation controls are local controls and are not additional native cases.

V5 report: 462773273dbef92e93483d88fb008e53673ba4805f1f62dda32fc1545d44c16c (6,800 bytes).
V6 report: b9965f6ee26a1353c5aff94386bffad35dd08b5280dd5050788be7c6ebac4fde (6,800 bytes).

The original r1 ABI outcome remains 12/16: its four rank-N F64 clone paths returned status 7 before the intended collision observation. The r2 collision fixture uses an independent low-rank class-4 Node, preserving all sixteen multiplication shapes and all native expectations. Full original r1 evidence remains published in ef8e464c712552b8b55f9c8a050b02710414bbc6; this archive also retains its unchanged original report.

## Reproduction

qualify_public.py is the original public10 controller with six exact provenance/product binding edits. Complete-source inverse and each changed literal are recorded in PRODUCT_BINDING.json. The test/comparison bodies are unchanged.

The complete archive includes the qualifier package, frozen 34-file source, before/after public clients, all original runner inputs, full public10 and V5/V6 ABI outputs, bindings and the root's process-terminal readbacks. ARCHIVE.py and RESTORE.py verify exact selected membership, complete file bytes, modes and source physical identities. The archive is actually restored into a fresh directory and every selected file and directory is compared.

The V6 HIA source, actual executable and cold products are in commit 73e8e8f10a6aea73c04d0a95207cd70022783885. The archive pins V5/V6 native products as explicit external dependencies rather than copying them again. This delivery does not promote the default runtime or infer closure of the original1175/source33/full-PyTorch gates.
