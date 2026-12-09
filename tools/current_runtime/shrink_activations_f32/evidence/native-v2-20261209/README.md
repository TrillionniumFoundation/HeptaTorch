# Native F32 Hardshrink and Softshrink: source and two cold builds

The HIA implementation adds public command-3 selectors 65546/65547 and graph operations 67/68 over the exact frozen972 runtime. The parameter is the original binary64 lambda word in `(3, selector, input_handle, lambda_word)`. The complete978 source changes five existing functions and retains all other967 byte for byte. New runtime arithmetic, dispatch, parameter admission and backward paths execute native HIA; they do not call Python or Torch.

Hardshrink keeps the checked original binary64-to-F32 parameter conversion. Softshrink checks the original binary64 lambda against [0,F32max], accepts negative zero, and rejects negative nonzero values even when conversion would underflow to zero. The kernels explicitly preserve fixed upstream scalar/vector distinctions for negative zero, raw NaN forward selection and masked backward NaNs. The reference CPU and meta Activation sources are complete, byte-identical at the distinct target/oracle commits, and accompanied by their license. Numerical equivalence still requires actual execution; this publication does not grant it.

Two actual independent21-object cold builds succeeded. The original generic complete-build reader is unchanged. Its explicit successor checked all44 complete source/object/ELF files for equality and independent physical identity, both full22-process records, all original inputs, and the complete978-to972-to800 source inverse. The full physical reader also completed under its own authoritative durable job.

This portion includes the complete aggregate, all21 source units, full projection, full manifest, two full build reports, complete physical two-cold report, source/reader derivations and process records. Compiled objects, native ELF/tool executables and external unchanged original393 snapshots are not embedded. The initial unexecuted boolean-source revision remains in history and receives no build or numerical credit.

Verify exact stored source/report bytes without native or Torch execution:

    python -I -S -B readback_artifacts.py --directory . --expected-manifest-sha256 8f700e33191450157c46ce14b9b2e5d8cd18715716d92d307f9767ffb11903f6 --output restored

This portable reader verifies one complete XZ stream per entity and restores exact original bytes and status fields. It is source/report integrity verification, with no numerical qualification or full PyTorch completion claim.
