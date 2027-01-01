# Standard Python restoration of the original108-part prefix

Status: prepared code and fixed-input checks. Python syntax compilation, Python/zlib execution, filesystem materialization, and all consumer/native execution have not started. The actual earlier V8 recovery remains separately recorded; this package does not rewrite that history.

RESTORE_ORIGINAL108_COMPLETE_PREFIX_MEMBERS.v1.py uses only Python standard libraries. It reads the exact73,715-byte original transport ledger and its closed000.json–107.json part directory. Every part is checked for complete byte count, SHA256, Git blob identity, schema, canonical base64, inner chunk hash, index, offsets and false EOF. All170 expected part metadata entries are retained and checked. The complete10,616,832-byte compressed prefix must match its fixed hash.

The standard gzip decoder is bounded by92,702,720 decoded bytes. It must remain at incomplete-stream state, with no unused or unconsumed input; full gzip CRC32/ISIZE/EOF qualification remains false. Its entire60,345,707 decoded prefix bytes must match the independently frozen V8 hash. The reader then checks every complete USTAR header/checksum/path/type/body/padding boundary. The first complete116,250-byte original manifest must match SHA256341d28ba0a6b91af2ff18d164704c2140230866cedc96717bebc08bb108c0d32.

Only the113 full objects /59,671,587 bytes that match the manifest are materialized. They map to168 original paths /86,551,602 logical bytes. Every object is a newly created copy; original-path and export aliases are create-only hardlinks to those new copies. All aliases are established before new nine-field entities are observed. The code then rereads every input, object, original-path alias, and export. Historical manifest identities are preserved as history and are never substituted for new entity observations.

The final a0da5155… member remains explicitly partial: its487,715-byte body has only468,843 bytes in this prefix. Those bytes remain preserved by the immutable input parts; they are not emitted under the original object or path. The75 unrecovered contents /32,767,336 bytes remain missing in this prefix-only restoration. Separate donor recovery, such as the already frozen full build.json, does not change this script's113-object result.

The default fresh output root is /tmp/heptatorch-original65-prefix-restoration-v1. Its planned consumer paths are:

- exports/runtime.hepta:15,674,964 bytes /917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2.
- exports/link.request.bin:20,700,500 bytes /9f0969e952e8e3f5f0b762359149eb5b3c304ed28122decc0979ff8b7b722e5f.
- exports/stack-linker-session:450,560 bytes /9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322.

These are planned paths, not observed existing files. The output root must be new. Supply --ledger and --parts as absolute paths to the two repository locations in FIXED_INPUTS_AND_NEW_PATH_PLAN.json; supply --output when selecting another fresh root. No binary or model is executed by this restorer.

The byte-restoration process has its own60 CPU-second/90 wall-second/1GiB AS bounds. The finite Owner model remains90/120/2GiB AS, and original SOURCE remains180/420/2GiB with its original independent gates. No aggregate-cgroup, model, SOURCE, native, or runtime qualification is transferred.

The portable V8 input/formula checker actually ran in354 ms: it whole-hashed the fixed Python source, original ledger, original manifest and complete prior audit; joined all108 input rows; and verified every consumer body/hash/offset, padded end and113/168 population formula. This is an input/source relation check only. It did not execute the Python restoration or allocate new original files. The original108 large Git parts are reused; no60MB duplicate decoded payload is uploaded.
