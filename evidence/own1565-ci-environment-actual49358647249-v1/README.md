# Original own1565 CI environment failure: complete evidence

The original product run 49344264769 at cb661b85b272759dbcaa3fcb9b25cdaf10d0ee8b remains failed. Its SOURCE and cold child records report exit 0; the enclosing stage rejects the final environment compatibility hash. This package adds no product, native or Torch execution and no qualification.

The separate read-only transport run 49358647249, job 151899316943, at 6378e623153508f626067861039406c1d557af33 succeeded. It verified the fixed original 42,445,567-byte ZIP, SHA256 43cfd641221c9189db40c76423b500a7d1e975924555de6fa856e904f7915268, and sent all 46 requested original files totaling 2,251,059 bytes. We received 49 complete roles including the original run, artifact metadata and complete 1,049-member directory. The whole ZIP body itself was not received.

## Exact failure trigger

Reviewed and first runtime compatibility dictionaries are identical: fbed6019f024f06eabbc901cf70fd3da4a5898acd40c54fc43d1b9ea446d2dca. The final dictionary hashes 541d8a653398df5586e18a2551ebf6a88a7b1ad68e56afb010eb1702bbd912c9. Exactly two map keys differ: the recorded final prefix lacks /usr/lib/python3.12/lib-dynload/_bz2.cpython-312-x86_64-linux-gnu.so and includes /usr/lib/x86_64-linux-gnu/libc.so.6. Every other compatibility field is equal, including Python and host-tool content identities. All four complete original stdlib bodies, including the first bootstrap preflight, are byte-identical. Compiler and linker content identities are identical across reviewed, first and final environments.

The recorded reviewed/first/final maps have 3,981 / 4,030 / 4,071 bytes. The original proc_text calls FileIO.read(maximum+1) once with buffering=0 and never observes EOF. Its map prefixes produce exactly the recorded key sets. These original records establish the comparator failure; they do not establish actual library removal or reconstruct the complete historical process maps.

## All fields and original bytes

All original environment JSON texts, stdout, stderr, initial manifests, proc maps, stdlib inventories, embedded tool receipts and execution result remain byte-preserved in complete-original-environment-text.json. The full original stdout reports equal their result.json bodies. The difference table retains 41 bootstrap-before-to-after differences, 128 reviewed-to-first differences and 43 first-to-final differences, including metadata, live resources and paths. Integers outside JavaScript's exact range use an explicitly documented marker only in the derived table; the original JSON tokens remain unchanged.

The 14,847-byte V8 checker fully replays the original 4,441,711-byte log, verifies all five original API replies, reconstructs all 49 roles, validates embedded tool receipts and all content relationships, and produces the complete result and difference table. It adds no physical mode or inode claim derived from ZIP headers.

## Retained reader corrections

The environment receiver initially retained the previous job-name literal. Its one-literal repair and original error are preserved; the same unchanged log was then replayed. The semantic checker initially rejected trailing whitespace in anonymous maps records. Its sole trimEnd correction reproduces Python split semantics and has a complete before/after inverse. The prior BOM receiver failure and inverse remain in the already closed original diagnostic history. No producer or product was rerun for these reader corrections.

The separate proposed proc_text repair continues raw reads until actual EOF, checks the original bound before retaining each chunk, and leaves the full environment equality predicate unchanged. Its complete source inverse and real Linux pipe/proc regression proposal are frozen separately. This evidence package does not claim an OS regression result; ROOT independently manages that new job.
