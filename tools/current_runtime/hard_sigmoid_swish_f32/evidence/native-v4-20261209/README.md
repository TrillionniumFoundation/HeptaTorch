# Native F32 Hardsigmoid and Hardswish: source and two cold builds

The native implementation adds wire selectors 65543/65544 and graph operations 64/65 over the exact frozen972 runtime. The complete978 source changes five existing function bodies and retains the other967 byte for byte. All new operation logic is HIA; no Torch or Python numeric implementation is called by the native runtime.

Two actual independent21-object cold builds succeeded. The original generic complete-build reader was reused unchanged, and the additional reader checked44 complete source/object/ELF files for byte equality and independent file identity, both full22-process records, and the full978-to972-to800 source inverse. This publication grants source/build credit only; no Hardsigmoid/Hardswish numerical qualification has run yet.

The complete aggregate, all21 emitted source units, both full build reports, full physical two-cold admission report, actual process records, current source and preserved failed source/build histories are included. Compiled objects, ELF/tool executables and external unchanged original source snapshots are not embedded; their exact identities remain recorded. The first compiled candidate had known NaN payload gaps; the later SSA compiler refusal and all failed process records remain historical failures.

The fixed installed Torch build is d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; the declaration target is31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. Their complete upstream Activation.cpp bytes are identical, and the original license is retained.

Verify exact stored source/report bytes without native or Torch execution:

    python -I -S -B readback_artifacts.py --directory . --expected-manifest-sha256 aed9dada55724a6dbef0d80edd9301c368972a583bf5de256d6712464718e973 --output restored

This portable verification checks exact bytes and preserves original status words. It does not rerun numerical qualification.
