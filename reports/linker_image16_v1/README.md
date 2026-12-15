# Image16 native linker: reproduced tool and actual capacity

The source-built linker uses a16 MiB application image bound,32 MiB work mapping and32 MiB input limit while preserving the8 MiB application stack budget. Its expanded bitmap moves from3 MiB to16 MiB, so the interval[16 MiB,32 MiB) remains disjoint from inherited low-address metadata. Nine exact SSA constants change,41 other functions remain byte-identical, and the whole original source inverse is retained. The old bootstrap prefix still reproduces its original16 MiB work mapping.

Two independent builds reproduce the450560-byte linker with SHA-25663ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68. Complete comparison covers440 actual artifacts,415 original inputs per build, and all stdout/stderr streams from eight build processes.

The same2154 link request produces the identical8,245,248-byte application with both old and new tools. A separate capacity application preserves all2154 source bytes and appends64 valid HIA functions, each with768 constant instructions. All55 units are actually compiled. Its9,084,928-byte executable is refused by the old8 MiB tool and accepted by the new tool; its SHA-256 is18b70550f810f0dfa8029f788e8a3ca52c8a8164df1d24ba9133afc2001a42e1. Object or ELF metadata are not modified to simulate this positive case.

The larger executable actually passes36 numerical/layout integration cases,325 frames and180 Owner observations. The38-process linker matrix contains three successful links and35 clean refusals, covering inherited protocol controls,32 MiB input boundaries and three relocation-bitmap negative classes. Complete raw requests and both process streams were independently replayed; original inputs and physical identities remain unchanged.

Use tools/current_runtime/linker_image16_v1/portable.py and its README for the exact new-tool builder. The capacity record does not claim the exact16 MiB positive boundary, the entire2154 regression on the padded executable, fresh Torch execution, or complete nested Owner capture-reference closure. Default runtime selection and whole-PyTorch acceptance remain unchanged.
