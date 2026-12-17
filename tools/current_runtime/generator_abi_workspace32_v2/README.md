# Workspace32 ABI producer v2

The published v1 source remains frozen. Both actual v1 cold runs failed after
their bootstrap compile and link succeeded, because the producer supplied two
duplicate keyword names when merging the whole-source proof dictionaries.
Their reports and complete process streams remain in the v1 paired output.

This revision requires the overlap to be exactly `original_source_sha256` and
`derived_source_sha256`, verifies that both independently calculated values
agree, then merges the dictionaries. The full v1 wrapper and generated producer
are recovered by the recorded inverse. Every native compile/link helper, all
ten native invocations, and the complete HIA transformation are unchanged.
The source still changes precisely nine constants across f0/f1/f5 relative to
the original linkers; the other 41 functions are byte-identical.

The two original ABI linkers must still reproduce their original complete ELF
bytes before the new tools can succeed. All original 403 Python inputs, source
pins, actual process images, complete stdout/stderr, and unchanged-input gates
remain mandatory. A tool build does not qualify the original 52-object request,
the 59 ABI cases, Generator131, or the full PyTorch rewrite.
