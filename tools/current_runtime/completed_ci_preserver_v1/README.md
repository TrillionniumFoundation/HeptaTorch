# Complete original CI preservation

This entry point reads the two completed runs named in `plan.json`: the complete 2293-file normal4 replay and the 2732 portable native cold build. It checks the official ZIP digest, every original member body and CRC, the complete source/report/product joins, and the complete original job log. It does not rerun either original job.

Each content packet contains a manifest, every distinct original member body, a standalone restore program, and the original metadata. It is fully restored and every materialized body is compared to the original ZIP before publication. Original ZIP permission metadata is retained explicitly; it is not treated as the original source runner's filesystem mode or inode identity.

The workflow may create immutable Git blob objects and verify each with a complete GET. It never changes a branch, tag, tree, or commit. Its final log gives the immutable publication-map blob. The root publisher reads that map and attaches the complete packet to a fresh main commit with a compare-and-swap update.

`restore.py --package PACKET --output NEW_DIRECTORY` restores all complete artifact member bytes. The existing native capsule restore entry point remains responsible for reproducing executable tool modes. Capturing a completed build or source replay does not add numerical qualification or full PyTorch acceptance.
