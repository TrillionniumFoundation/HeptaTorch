# Fixed high-rank half release execution controls

This package preserves the complete controls for the original 64-unit cold build plus link and the original 196 high-rank float16/bfloat16 autograd cases on source index `0aac865e408dde80301878c9be97fefab128288d3b78c9fc2514208161855d3b`.

The 39 files below `frozen/` retain their exact recorded bytes and historical absolute locators. They are execution evidence and fixed controller inputs; use the locators on the recorded host, or create an explicit byte-checked binding before execution elsewhere. This package does not substitute a portable path mapping for the recorded provenance.

The root review reads every file, reconstructs both directions of the control edits, checks the 14 original native-worker functions byte for byte, and checks all 196 original case objects. The original cold verifier and COLD controller remain byte-identical. The original native batches remain 128 + 68 with 30-second native and 10-second replay request limits under the original 1,200-second, 4 GiB job limit. The cold job retains 600 seconds and 4 GiB.

`review/VERIFY_CONTROLS_V2.py` completed successfully against `review/INPUTS_V2.json` on the recorded host. `REPORT_V2.json` is its complete raw output. Version 1 and its failure are retained in `READER_CORRECTION.json`: the reader initially assumed one replacement for every edit, while the original resource-table edit explicitly requires two. Version 2 checks that exact declared multiplicity in both directions. No execution control or native observation was changed by this reader correction.

Native behavior, cold product records and Owner/wire replay records are separate evidence. Passing this control review does not promote a candidate to the production registry or close whole-PyTorch acceptance.
