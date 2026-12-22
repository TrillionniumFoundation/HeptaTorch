# Complete source basis and qualified Make entry

The exact 3935-function source basis is now a self-contained offline packet. All 42 restored source files (26319217 bytes: aggregate runtime, manifest and 40 units) were compared byte-for-byte with the independent original basis and the already published F32/F64 fill union source contract. Three rejection controls passed: a corrupted carrier, a symlink carrier, and a pre-existing output whose sentinel remained unchanged.

## Reproduce

Use this exact INPUTS digest:

aff601eed57efbb5f58dab3b44c78624fc0757b6d5dc82d78dece07f83ce2075

~~~sh
python3 -I -S -B tools/current_runtime/source_basis3935_r40_v1/restore.py \
  --inputs-sha256 aff601eed57efbb5f58dab3b44c78624fc0757b6d5dc82d78dece07f83ce2075 \
  --output /absolute/new-3935-basis
~~~

Once the qualified Makefile is integrated at repository root:

~~~sh
make native3941-sum-reproduce \
  HT3941_SUM_PYTHON=/usr/bin/python3 \
  HT3941_SUM_COMPILER=/absolute/stack-module-compiler \
  HT3941_SUM_LINKER=/absolute/stack-linker-session
~~~

The complete tested Makefile is preserved as [evidence/Makefile.qualified](evidence/Makefile.qualified). Both outputs must be absent. The source packet performs no network requests or Torch execution. The Sum entry receives explicit compiler and linker paths and builds all 41 native objects plus the final executable from source.

## Actual qualified execution

The actual make process was 1a29fc09d51-d253-d295; its original SDK request, successful durable terminal and complete stdout/stderr cursors are preserved in the archive. It restored the source and completed 13 phases, 42 compiler/linker processes, 45 exact product comparisons and all 97 decoder controls. The unchanged original12 suite passed 12/12 across 2184 compared fields, 912 native frames and 924 commands. The unchanged Sum32 suite passed 32/32 across 6536 compared fields, 2784 native frames and 2844 commands. Both suites passed lifetime checks and complete saved-wire replay. No prebuilt objects were reused.

The fresh executable was 14929920 bytes, SHA-256 695cfdacfecc845aa6abf46b0284ac89bc9efd48d6ff066d5de6c0aca13811c3. It has 3941 functions, 40494 blocks and 182149 instructions across 41 units. Its actual external-call count is 32768, leaving zero call-table headroom under the unchanged fixed limits.

Direct reports: [restore](evidence/restore-report.json), [three controls](evidence/controls-report.json), [actual Make entry](evidence/make-entry-report.json), [Make basis restoration](evidence/make-basis-restore-report.json), [exact native products](evidence/make-explicit-products.json), and [source packet](evidence/package-report.json).

## Evidence preservation

[EVIDENCE.json](EVIDENCE.json) lists every original archive member, byte count, SHA-256 and source path; the accepted-input records also bind the nine physical identity fields. Concatenate the listed evidence/archive/evidence.*.b64 parts in their indexed order, base64-decode, XZ-decompress and open the resulting USTAR archive. The archive preserves the 24 original root SDK records for the six preparation, restore, controls, staging and Make operations; all native12 and native32 files including binary request/response frames; all 13 phase requests, terminals and streams; cold-build receipts and compiler/linker stderr; all original refusal-control evidence; and source preparation/staging scripts and requests.

The earlier publication seal job 1a29fd1ec04-d253-d474 has no recovered terminal result. The new read-only recovery observations found its remote job directory, systemd unit, matching process and publication directories absent. Those original recovery SDK responses are retained. This independent publication seal reused the existing qualified evidence; it did not rerun qualification or mark the old unknown attempt successful.

## Scope

This closes the reproducible complete-source restoration and Make entry gap for the published Sum source-to-native route. The repository's default source and default all target remain as before. The qualification is exactly the recorded 12+32 native cases and 97 decoder controls. All 17 full PyTorch rewrite gates remain HOLD; a 3935- or 3941-function HIA count is not an upstream API parity percentage.
