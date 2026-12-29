# Adjoint complete source-relation strict payload readback

This isolated control verifies the existing 7,447,116-byte compressed payload against its original actual diagnostic report and 15 immutable transport envelopes. It reconstructs all 114 original binary-read chunks, checks the original file version, every receipt and text pin, every part, one final EOF, and the complete compressed SHA256. It then runs the unchanged strict zlib inflater with the exact 32,857,353-byte decoded bound, verifies the stream extent and Adler32, checks decoded SHA256, and scans every decoded UTF-8 byte.

The control, helpers, fixed request, and this preparation record are frozen before the actual invocation. The decoded buffer is released before return. The complete payload is never parsed into a JSON object tree or reserialized. This readback does not re-execute any model, compiler, native executable, or SOURCE. Original report and transport files are not rewritten; their original decoded-not-yet-verified statements remain intact.

The existing diagnostic report records the original 1,115 controls, 745 legacy trace matches, five mutants, and 17 relation negatives. These are provenance from the previously executed diagnostic, not fresh executions by this decoder. SOURCE admission remains null.
