# Complete public build and diagnostic lifecycle originals

The content archive preserves every public Make output, the separate diagnostic
source/build, the unchanged original 22 lifecycle cases, all four reconstructed
F64 controls, and all their executed sources and raw frames. Its index preserves
each member's original mode, source path, physical metadata, length and SHA-256.
Only identical byte contents are deduplicated. Execution observations stay separate.

Run `python3 -I -S -B restore.py --output /absolute/new/output` to restore all
members. The destination needs original_bytes plus distinct contents in free
space while restoration runs. Every decoded member and mode is checked.
Restoration does not reproduce original filesystem identities.

The public build completed two cold builds, 64 tools, 34 identical products and
two complete reconstructed link requests. Its qualification covers the build.
The 22+4 numerical executions used the separate frozen diagnostic physical image
with the same 61ee hash; their qualification is not transferred to the public
physical image. Four controls have an explicit new reconstructed source identity.
Earlier historical missing originals remain missing. The first capture's gzip
container remains local; this packet preserves all of its original members in
an independently checked xz content archive.
