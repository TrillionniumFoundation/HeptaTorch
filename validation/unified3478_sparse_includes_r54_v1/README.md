# Restore the original 3478 SOURCE workflow's Make dependencies

The hosted workflow run 52489282040, job 162383047745, failed while Make parsed an unconditional Makefile.inc. It never reached the original SOURCE entry. The original sparse checkout excluded all ten unconditional include files, including the two nested portable directories.

The workflow changes exactly two lines: it checks out /tools/current_runtime/**/Makefile.inc and reruns when those include files change. The top-level Makefile, original SOURCE command, all six original 1200-second child budgets, job timeout, action pins and complete evidence preservation remain byte-identical.

The exact 4c3f84494d3ddbbd0d0e3839a1c3a46907a91945 Makefile, workflow, source entry and all ten complete includes were fetched through GitHub and individually checked against their Git blob IDs. In a fresh isolated Git repository, actual non-cone sparse checkout reproduced exit 2 with the old patterns. The amended patterns restore all ten exact includes and make -n expands the unchanged SOURCE arguments successfully. Removing each include separately still produces exit 2. An unrelated evidence sentinel stays excluded. Full stdout/stderr and version records are in REPORT.json.

This is static checkout/dependency qualification. It does not execute SOURCE, native programs, or a hosted workflow rerun, and grants no SOURCE or PyTorch rewrite qualification.

For a fresh independent replay, extract COMPLETE_STATIC_ORIGINALS.tar.xz into a new directory, then run:
python3 -I -S -B verify.py --snapshot /absolute/extracted/SNAPSHOT.json --output /absolute/fresh-output

The archive preserves complete inputs, controller, before/after workflow, diff and every actual verification process record. ARCHIVE_READBACK.json binds every whole archive member. A preceding cloud execution reached the same static result, but its archive was unavailable after that executor went offline; this archive is the separately rerun ai395 evidence and is not presented as a recovery of those cloud bytes.
