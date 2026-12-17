# Independent complete normal4 archive replay

This CI entry point restores every physical file in the pinned 2732 normal4 archive into a fresh Ubuntu runner directory, then executes the unchanged archive reader. The reader replays all four captured normal Half/BFloat16 cases, all 56 protocol frames, 64 complete Owner observations (44,737,536 logical bytes), and the complete HIA source inverse without native execution or a Torch import.

The runner first verifies all 34 Git files by full byte count, SHA256 and Git blob SHA1. It also reads all 21 files in the original local readback supplement and joins the complete original terminal to its stdout/stderr. That historical supplement is not treated as the new CI result.

The actual new restoration must exit zero with both EOFs and empty stderr. Its full report must match every original-file, permission, source, native-image, failure-preservation, frame, Owner, and no-child/no-Torch invariant. The runner then rereads every Git input. Any mismatch keeps the CI result failed.

Run from a fresh checkout with Python 3.12 on Linux x86_64:

    python3 -I -S -B tools/current_runtime/typed_clone2732_normal4_ci_v1/run.py \
      --package reports/native_typed_clone2732_normal4_cloud_complete_v1 \
      --output /an/empty/output/path

The workflow saves the entire restored physical tree, all fresh pure replay records, the original-file map, the wrapper request, stdout/stderr, and actual process terminal. The original 2,293 files total 505,889,723 bytes. The root has independently read all Git objects and the complete XZ body; its earlier execution host went offline before an additional local root restoration. This workflow provides a separate, explicit execution path.

This is a replay of already captured normal4 execution on source 42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea and ELF db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df. It does not execute a new numerical matrix, transfer qualification from another image, close retained48, or qualify the full PyTorch rewrite.
