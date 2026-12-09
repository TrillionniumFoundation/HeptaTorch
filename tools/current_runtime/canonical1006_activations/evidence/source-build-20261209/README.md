# Canonical1006 source and two actual cold builds

This package contains all six frozen component source files, the complete actual 1006-function HIA aggregate, the full projection and source-control reports, both complete build.json files, the original two-cold execution report and stage logs, and the complete independent physical readback report. Reports are lossless XZ/base64 capsules, not summaries.

Both real cold builds contain 21 objects and together executed 44 compiler/linker processes. The independent reader rechecked all complete source/object/ELF bytes, actual tool records, the full source inverse, and 678 bound physical inputs. The reports preserve all such records; the complete original raw directories and input byte archive are separate.

This is build-only evidence. The original Hard978 layout failure remains a failure, and no Hard, ELU or Shrinks numerical qualification transfers to this 1006 executable. A later independently observed ELU overlap-view backward operand-order failure is also not repaired by this immutable aggregate.

Verify without executing native or Torch code:

    python3 -I -S -B verify_publication.py --directory . --expected-manifest-sha256 8988477cc0450073a56772dfd4b59c4e65f5a2bb2086965662cd5da939c59659

Optionally supply --repository /path/to/checkout to compare the six published source files, or --restore /fresh/path to restore complete original reports and the HIA aggregate. The trusted manifest SHA256 is 8988477cc0450073a56772dfd4b59c4e65f5a2bb2086965662cd5da939c59659.
