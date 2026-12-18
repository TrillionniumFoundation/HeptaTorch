# Reproduced AMSGrad builder inputs

This directory contains all eight original builder inputs pinned by the component's `../builder-lock.json`. Their bytes reproduce the builder used by the recorded AMSGrad native images. Five inputs differ from the general repository paths: the partitioner, Owner support, original portable builder, input32 adapter and image16 adapter.

`make unified3424-amsgrad-runtime` supplies this directory as `--builder`. The original component builder then checks all eight complete inputs, copies them into its fresh output, composes the exact source again, and independently builds every native object twice. The original compiler, linker, per-object, ABI, stack, image-size, process and product checks remain active.

`provenance.json` records the complete input identities and their retrieval sources. The source package was independently read back, byte-hashed and parsed. The complete original image16 builder derivation executed successfully with its pinned input32 source. These source checks do not represent another native run or a completed fixed-reference numerical comparison.
