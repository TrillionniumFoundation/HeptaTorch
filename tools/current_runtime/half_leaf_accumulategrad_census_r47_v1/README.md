# Typed half leaf AccumulateGrad census correction

This is a source-only successor of the frozen capacity source index
51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d.
It changes only typedclone2711_leaf_census, its containing alpha unit, and the
aggregate/manifest records. It preserves all 28 client files and all other
native function bodies, units, import signatures and the 64-unit DAG.

## Failure and correction

The d41 image's original 318-case suites failed during case 397 cleanup on
command 41, handle 8606711811, the half as-strided view at descriptor 23.
Its parent leaf 22 also had a legitimate AccumulateGrad graph lease at
descriptor 27. The old census admitted copy kind 17 and view kind 44 but
rejected this kind 63325 lease.

The new branch accepts only the scalar F32 lease format actually created by
the existing graph lease constructor. It checks its unique parent edge,
parent half/bfloat16 leaf structure, scalar geometry, generation ordering,
public/private references, private four-byte hold, ordinary Storage and
Version ownership, and the complete incoming-edge census. It adds one edge;
root-retainer and copy counters are unchanged. The old copy/view blocks are
byte-identical. No new import or function is added.

Storage reference counts of one and Version counter zero are intentional for
this constructor's private scalar resources. Repeated public graph-handle
publication changes the Tensor row/public count rather than sharing its
Storage/Version. The accepted public encodings include private zero, internal
construction value two, and the existing public-count encoding. Ordinary
queued-GC fields retain their original bounds.

## Exact source reconstruction

Run the full entry with Python assertions enabled:

    python3 -I -S -B APPLY_SOURCE.py \
      --base-assembly /absolute/complete-capacity-assembly \
      --base-index /absolute/this-package/PARENT_SOURCE_INDEX.json \
      --output /absolute/fresh-output

The base assembly must contain source82, client14 and canonical-client14.
All 110 members are checked against the unchanged parent index. The index
contains historical logical input paths; the explicit base-assembly argument
selects physical files and their complete bytes must still match. The entry
requires the original 18,797-byte builder included in that parent source.

Output is candidate/source82, candidate/client14, candidate/canonical-client14,
STATIC_SOURCE_INDEX.json, HANDOFF.json, REPORT.json, the whole 82+28 inverse,
the complete 64-unit ABI/DAG proof, and the source-model proof. Every one of the
original 14 limits remains fixed. Alpha becomes 92 definitions, 128 signatures,
541 blocks and 8,012 instructions, below its original 8,192-instruction limit.

A new execution should retain the declared 180-second, 2-GiB source budget.
The included original operator supervisor and observer are retained as actual
execution evidence; their recorded request is a historical source execution,
not a request to restart it.

## Actual verification and its boundary

The independent operator source execution exited zero with complete 500-byte
stdout and empty stderr under observed 180 seconds / 2 GiB. It ran all original
64-unit gates, full 82+28 forward/reverse checks, and 191 bounded source-model
controls, including 174 rejecting controls. The original case397 exported
descriptor/resource state returns zero with the old census and one with the
candidate in that model.

The model uses exact Python integers, the complete original 84-word descriptor
rows and all eight resource tables. Its unexported state-clock value is an
explicit model parameter, never an observed historical field. dptr/getw/local
getw/so_uget are explicit read-only memory mappings; the retained helper-body
collection also contains their full original text. Other reached helper bodies
are interpreted instruction by instruction, including the original selfmul
u64 read loop. Only the two actual unsigned casts u64->usize and u8->u64 are
supported; other casts remain rejected. This is not native machine-code
qualification or a replacement for the original numerical suites.

The first source attempt failed because the model did not yet implement that
read helper's casts. The native HIA candidate was unchanged in the successful
sibling. A separate launcher preparation failed before Popen when it tried to
create an already-existing log filename; a new explicit launcher retained that
failure and used its own paths. Both histories remain in the records.

SPEC.json is the immutable pre-execution specification. Its initial draft
status is preserved. RECORDED_SOURCE_REPORT.json and ACTUAL_SOURCE_AUTHORITY.json
state the subsequently observed source result. No compiler or native program
ran in this source gate. Cold64, original318, original16, original3043 and full
SOURCE qualification remain unclaimed in this package.

## Retained material

The package includes the exact entry/model/specification, both complete HIA
function bodies, original case397 census, frozen parent and candidate indices,
source report, all64 ABI proof, model proof, full actual operator records and
the complete interpreter-control revision with the original source failure.

The original 10,967,520-byte zlib whole-source inverse is retained at its pinned
host path in LAYER_CONTRACT.json, with its 68,373,343-byte decoded identity.
It is not silently represented as an uploaded repository member. This entry
reconstructs all source/client bytes from the complete verified parent and
emits a full inverse in each fresh output. Historical record paths and the
new physical output paths are distinct.
