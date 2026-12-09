# Native Hard activations: TensorIterator layout successor

The original978 HIA image actually failed the live1044 qualification at `kind-00000000-layout-22-grad-0`: shape `[2,1,3]` produced native strides `[3,1,1]` while the pinned real Torch returned `[3,3,1]`. The original process exited1 normally after33.207959 seconds; it was not a timeout. Its source, complete process report and stderr remain unchanged in history. The aborted observation did not produce a complete capture manifest or complete1044 report.

This independent979 source retains the original967 unaffected972 functions byte for byte. Relative to the original978 component it adds one HIA layout function and changes one forward call. Complete979-to978 and979-to972 source inverses are verified. No shared numerical helper changes. The source follows the pinned real TensorIterator allocation priority: contiguous, rank4 Channels Last, nonoverlapping dense input strides, then general signed wrapped F32 byte-stride ordering. The full official TensorIterator.cpp and Activation meta source are included with the original license.

Two independent21-object cold builds and the complete original generic physical build reader succeeded. All44 aggregate/source/object/ELF output files were read in full, compared byte for byte and checked for independent physical identity. This publication includes the full aggregate and21 source units, complete source projection and manifest, both full build reports and the full independent two-cold report. Objects, native/tool executables and the external393 predecessor input snapshots are not embedded.

The1044-case observer successor preserves all67 original assertion ASTs, all38 original controls and the exact matrix. It captures the original four real add_(1.0) mutations and one real fanout addition, and can retain an explicitly FAILED_CAPTURE_PREFIX after an exception. The actual979 live qualification was launched separately; no numerical PASS or complete predicate replay is claimed here. The existing serialized-record reader still states its narrower verification scope.

Restore every complete stored source/report entity without executing Torch, a compiler or native code:

    python -I -S -B readback_artifacts.py --directory . --expected-manifest-sha256 023d54a6a2f2d5f0baee17d970615804550094f747dd8a04abe762b02901ef7a --output restored

The portable reader checks one complete XZ stream per entity and restores exact original bytes. Full PyTorch closure remains HOLD.
