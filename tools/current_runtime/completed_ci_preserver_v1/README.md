# Complete original CI preservation

`plan.json` names exact completed runs, artifact ZIP digests, complete member counts, job logs, and semantic report checks. The current plan preserves the successful typed view / retained clone 2743 paired cold build. Previous normal4 and portable2732 runs are already preserved under `evidence/github-ci-complete/`.

The preserver reads every original ZIP member and CRC, checks the complete source/report/product joins, and verifies the whole original job log. It does not rerun an original job. Each packet includes a manifest, every distinct original member body, a standalone restore program, and original metadata. Before publication, the packet is restored and every materialized body is compared with the original ZIP.

The workflow only creates immutable Git blobs and verifies every object with a complete GET. It never changes branches, tags, trees, or commits. Its final log identifies the publication map for the root publisher to attach to a fresh main commit through compare-and-swap.

`restore.py --package PACKET --output NEW_DIRECTORY` restores all artifact member bytes. ZIP permissions remain explicit metadata; they are not treated as the original source runner's filesystem mode or inode identity. The native capsule restore entry point restores executable tool modes. Recording completed build evidence does not establish numerical runtime qualification or full PyTorch acceptance.
