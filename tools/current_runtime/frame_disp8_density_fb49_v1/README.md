# Complete fb49 machine density census

This package preserves one successful read-only census of all 64 already built fb49 objects, together with three failed preparatory executions, the exact original decoder and compiler authoring text, and the full reversible proof transport. It does not contain a new compiler, a rebuilt runtime, or new runtime qualification.

## Actual scope and result

The successful census is local session 52365: 16.309321 seconds total child CPU and 16.43834600199625 seconds wall time, under the original 60 CPU / 90 wall / 512 MiB / nice 19 limits. All 2,578,719 instructions in 4,657 local function instances were decoded. These instances are the 4,627 core functions plus 30 fixed support definitions. Whole text is 16,647,517 bytes, comprising 16,647,321 function bytes and 196 fixed helper bytes.

There are 137,508 actual REX.W MOV64 instructions using an RBP disp32 operand whose signed displacement is in [-128, 127]. A disp8 encoding could save three bytes at each site: 412,524 unrounded text bytes. This is a preparation measurement, not a new image measurement. The fixed fb49 image remains 16,654,336 bytes / 992e129465962384731726e0115fcdc585540f5a457e0f79ba4c7368717e77fb, with 122,880 bytes of headroom under the unchanged 16 MiB cap.

The complete proof records every instruction boundary, each original source/machine body identity, all candidate offsets and original instruction bytes, every unit census, and all duplicate groups. No duplicate HIA function body was found. Seven typed-identical leaf machine groups are recorded without authorizing any merge.

## Full proof custody

The four original gzip files are represented by two distinct byte streams. The successful and third failed runs produced the same complete gzip body, 2,115,017 bytes / b464262085c3e128e9071a47315a05672a118c96c21468aabc5224a628993d9c. Its complete decoded 25,571,676 bytes / 06b42128ab2c58dfcac67183d94867113f6ff0b2f9664bea147e2645049e85a0 contains 4,723 canonical JSON lines. The first two runs produced the same 508-byte complete gzip containing only the fixed authority row; they are not full census results.

The 12 part JSON files and INDEX restore all four original logical paths. Original nine physical fields and modes are retained as historical observations, while restored files receive explicitly separate physical identities. Capture session 15851 passed with 0.995790 CPU / 1.0033047169999918 wall seconds. Independent inverse session 6559 passed with 2.462536 CPU / 2.502467138998327 wall seconds under the same 60 / 90 / 512 MiB limits. The inverse verifies every encoded/decoded part, canonical base64, full gzip CRC and single-stream EOF, SHA256/Git SHA, original file equality and modes, and all 4,723 proof rows and aggregate counts. It does not execute an archived program or native image.

## Preserved failures

Session 53530 failed because the reader counted the 64-byte stack-record header twice. Session 44668 failed when an original typed ABI tuple of bytes reached JSON encoding. Session 71567 completed its proof stream but failed the final timing predicate after a function offset overwrote the timer variable. All three complete requests, streams, terminals, original control versions and exact forward/inverse corrections remain included. No earlier failure is reclassified as a successful execution; the third proof's complete contents were independently read later.

## Boundaries

The original 14 limits, native image, source package, and decoder are unchanged. No new compiler, toolchain build, native object, native image, model, or application was executed by this census or its custody tools. Full SOURCE admission is null and full PyTorch rewrite completion is false. The complete original native/machine archive is independently retained by delivery ec446fa6492b913c0719b3f36087039b3f3d2ec7. A future short-displacement compiler needs its own exact source derivation, semantic/control proof, self-build and full runtime machine validation.
