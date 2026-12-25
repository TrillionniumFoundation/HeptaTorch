# Fixed main4397 actual-capture reader preparation

This package prepares a read-only interface for run 51814278381, attempt 1,
job 160186191516, head 7310b061c7d54863921e58df382788ae25a1d206.
The root agent has not supplied this job's completed capture to this package.
No actual terminal is present, no receipt is invented, and read() has not been invoked.

## Fixed inputs and use

The fixed input is input-pending-capture.json. Its capture field remains null.
The read API requires a separate immutable capture pin supplied by root after
the sole authorized terminal capture. Missing or wrong run/job/head/attempt pins
are rejected before actual report inspection. There is no Actions, logs or artifact
network fallback and no writer API.

```js
const raw = await IO.read(READER_PIN);
const reader =
  Function(raw + ";return createFixedMain4397Readback;")()(H);
const evidence = await reader.read(IO, INPUT_PIN, ROOT_SUPPLIED_ACTUAL_CAPTURE_PIN);
const finding = evidence.finding;
```

READER_PIN and INPUT_PIN are the complete three-identity descriptors in READY.json.
ROOT_SUPPLIED_ACTUAL_CAPTURE_PIN is deliberately absent until the new completed
capture exists. This example is an interface description, not a runnable success fixture.

The serializable finding contains a complete 536-role availability and identity
table, the 25 original required-whole roles, the original packet-byte budget,
fixed job context, sixteen phase receipts, nine SOURCE-stage REPORT/FAILURE domains,
Batch run/read return domains, cold A and B report/process summaries, original
census and limits, report sizes and exact immutable input/terminal-part locators.

Additional complete raw bodies stay available in memory through:

- evidence.getWhole(role): the original decoded UTF8 or binary-base64 role.
- evidence.getJSON(role): strict parsed JSON plus every unsafe-integer lexeme.
- evidence.getCompleteColdReport(): original complete raw JSON, identity and strict
  parsed value if both complete gzip carrier and encoding record are available.

These accessors do not perform live network requests. Original JSON is never
reserialized to manufacture a file identity. A recovered Git blob hash describes
content; it does not assert that the original decoded file was published as a Git
object. Complete current files and complete Git input files have separate inventories.

## Exact current execution contract

The current YAML is c1114b663592793fd6b596e7770918c63578f0a6 and the current
workflow input is 43cdc813b94808ee45d4aec1744e57b92b5976a1.
Their exact paths and complete identities are in the input.

The actual Q is 25a9ab500ebd42d4849d3444216ff6e927dc503d; outer is
8b5847623ce1954e63357e58c54bdf4816787e8f. The Batch is
cb9ab1adb76a2c315ab4596ff8c679c7254434ee and M is
74d7ba30fc232d1a12cab215df4044c2db5c6c7f. These are the parse-reuse execution
bindings, not the previous failing 4396 Batch bindings.

Expected SOURCE census is 4397 functions, 44504 blocks, 207471 instructions,
64 units and 24068 external calls. The 23 unchanged / 29 changed-original /
12 new original-object partition remains a reported authority domain; this reader
does not reread physical SOURCE files or infer object-body completeness from headers.

Sixteen phase caps sum to 10500 seconds. Batch run and independent read each
retain 600 seconds; each cold build retains 330 seconds. Run/read/controller caps
remain 11524 / 600 / 12424 seconds, shell 12514 plus 30-second cleanup, execution
step 211 minutes, step sum 247 minutes, job 249 minutes. All fourteen original
limits, including the 16 MiB image limit, are unchanged.

## Evidence and failure boundaries

The existing complete-console decoder 530240, gzip reader 004596 and strict
integer codec d71afe are reused by their fixed full identities. The reader first
checks every terminal part and the complete terminal three identities. It
accounts for original OWNED_LEAF packet bytes after the log timestamp prefix,
against the unchanged shared 2097152-byte budget.

WHOLE_UTF8, WHOLE_BINARY, INDEX_ONLY, MISSING, NOT_EMITTED and incomplete
transport are different states. Only complete payloads are decoded as bodies.
An unfinished last transport frame cannot become a complete file. A missing file
alone is not evidence that its phase never ran. A later phase can be identified as
later than a whole recorded failure in the known serial run order; that remains
distinct from direct execution evidence.

A saved per-stage REPORT does not independently prove its caller's later read
completed. Batch run returns SAVED with independent_batch_report_recomputed=false.
Only the separate Batch read returns STOPPED with that flag true. The exact new
Batch argv, original 600-second receipt, stdout identity and normal saved stop
fields are reported separately. Parse reuse records policy and helper identity;
there are no hit/miss counters and no speedup is inferred from time.

A complete build.json can show all reported compiler/linker process records,
their exits/EOFs, stack and sizes. It is not all 64 object bodies. The standalone
native image role remains whole or indexed on its own evidence. Link exit 2 alone
does not identify the specific original linker rejection condition. No new numeric
qualification is granted, even if both cold reports and the workflow report pass.

Complete common-report gzip is expanded only after both encoded and original
identities are fixed by a whole encoding record. The direct common-report role
retains its original INDEX_ONLY state if applicable; the restored original has its
own explicit COMPLETE_GZIP_ORIGINAL_RECOVERED provenance.

Effective report-size contracts remain separate: M's original P.put first write/readback
is 32 MiB; Q and outer put_report are 64 MiB; compressed common-report P.put is
32 MiB; complete common expansion is 64 MiB; output tree is 1 GiB; each emitted
original file and the shared console remain 2 MiB. No final report size is fabricated.

## Completed preparation

35 static preparation assertions passed on the new reader/input and fixed
small interfaces. JavaScript syntax and the three-argument API were inspected;
read() was not invoked, no synthetic terminal or success fixture was used,
and no original closed entry was replayed. The complete 900 dependency bodies
and large SOURCE/common/ELF material were not read.

The author previously wrote the shared-UA local component, the 4397 Q/outer
successor and earlier M/O bindings. This package does not represent an independent
source audit of those authored pieces. It prepares the finite actual-evidence
readback requested by root.

No refs, commits, Actions, log GETs, artifact GETs, Python, SOURCE, compiler,
linker or numerical runs were performed by this preparation.
