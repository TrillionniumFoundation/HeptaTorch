# Native CPU F32 RReLU source

The component implements forward, backward, saved-noise state, Generator updates and physical layout dispatch using HIA. Command 3 / selector 65560 carries the public input handle, raw F64 lower and upper bounds, training word, public Generator handle and a reserved zero word. The graph code is 81.

The complete component contains 1,102 HIA functions on the unchanged 1,083-function basis. Source admission and 23 physical compiler-unit preflights passed. These are source and compilation results; full two-cold native qualification remains required.

The frozen qualifier is in ../rrelu_f32_qualification_v1/. Complete source, reference, prior ABI failure and Generator-only evidence are in ../../../evidence/rrelu-native-qualification-source-20261210/. No full PyTorch API closure or native RReLU PASS is claimed.
