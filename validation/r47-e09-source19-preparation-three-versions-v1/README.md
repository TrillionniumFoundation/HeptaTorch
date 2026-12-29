# Complete e09 SOURCE19 preparation records

Preparation V1 and V2 were each terminated by the original 90-second alarm (exit -14). Both failures, all existing output files, controls, full control inverses, and the V2 uncertain-launch observations are preserved. Neither failed preparation is treated as a pass.

Preparation V3 completed under the unchanged 60 CPU seconds / 90 wall seconds / 2 GiB limits: 65.642654110 seconds wall and 48.364147219 seconds CPU, 610772 KiB peak RSS. Its only implementation change was four-thread scheduling of the original final reads. All 1,802 original logical read invocations, including duplicate roles, were retained; the original stable-read implementation and all parsers/factories remained unchanged. Earlier phase timings also varied, so the total time change is not attributed solely to the final-read schedule.

All 408 controls, 124 Python ASTs, six input rejection controls, 64 imported/local call counts, the full Owner19/four-helper factory, all 110 identities, and all final reads passed. This is preparation only: it did not execute SOURCE, HIA models, compiler, or native programs. The subsequent independent SOURCE V1 timed out and is separately archived under validation/r47-e09-source19-original180-timeout-v1.

Run `python3 -I -S -B READ_PACKAGE.py` for offline record verification. It hashes every packaged file, decodes all three original complete compressed proofs, checks their complete 64 rows and factories, checks control inverses and full terminal bytes, and checks the entire successful final-read list. It does not rerun preparation, SOURCE, or any model. The reader has not yet been executed for this newly assembled package; its future run is separate evidence.

Original zlib artifacts are transported losslessly as `.zlib.b64` files. COMPLETE_BINARY_READBACK.json records their original binary identities, every stable-version host read chunk, and complete base64 transport identities. Referenced full SOURCE controls remain the independently published 408-file closure.
