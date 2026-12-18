# Combined F32 and training cold build

This controller builds two fresh native images from the completely checked 3395 source, including the original training fixes and the integer Q60 F32 tanh component. It preserves all eight original dense-builder files, both native tools, the original supervisor, every complete product comparison, and the original compiler, linker, resource and timeout limits. The complete original 3368 controller is retained and reconstructed by the recorded inverse.

The current source proof and all 21 source-package inputs are frozen in actual-config.json. Source inputs referenced by that proof are also fully re-read. Native cold-build success alone does not grant numerical or full PyTorch qualification.
