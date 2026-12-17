# New complete source validation after temporary-host loss

This is a new source-only execution. The earlier `source-only-observed-progress.json` still records that its full temporary reports were not recovered; no lost report was reconstructed as an old observation.

The fixed 145,856-byte transport was read through its complete XZ EOF, every one of its 74 TAR members was matched to the original manifest with full SHA and mode checks, and the complete original62 source package was checked independently. The entire original 21,247-byte `run.py` retains SHA-256 `52a0271958d814dde6e1e3105a64605c7efde5c184acdca688fa03eeb019524c`.

The published six implementation files and seven whole original reader sources were restored byte for byte. The actual new preparation and control processes both exited 0 with complete stdout/stderr and empty stderr. Full reports are preserved here: 73,558 bytes for the source admission and 78,675 bytes for the original three positive and 25 refusal controls. All five CLI help entrypoints also exited 0; their complete streams and terminal records are included.

The newly prepared full source still preserves all original oracle24/native11 numerical, Owner, C++, seccomp, resource, and failure predicates. These source processes did not execute a native Tensor or Torch. The separate desktop attempt is recorded in the sibling directory and has its own physical environment and execution identity.
