# Getw25 original 65-process cold build

The frozen 25-getter forwarding candidate completed the original 64 compiler processes and one linker process in 216.774856292 seconds with the original 600-second / 4-GiB cgroup limits. All 65 records exited successfully, both streams reached EOF, and every product was reread by the original controller. All 14 native limits remain unchanged.

The new image is 16,736,256 bytes (SHA-256 `c48386e15835fbb9121f2782ccbb3c2a6a044df16c1c50e91fd4e4f834ac9bd9`): 20,480 bytes smaller than the afcab image, leaving 40,960 bytes under the original 16-MiB bound. Maximum stack path is 459,408 bytes; required stack is 463,504 bytes; sum of all frames is 9,050,160 bytes. The latter is not the runtime maximum path.

This package preserves 49 original raw files: frozen controls, exact inverse records, read-only preflight, observed cgroup/PID/invocation, and complete build/controller/operator records. Three original Git ledgers bind every original member. JSON containing nanosecond timestamps is copied verbatim. ROOT_STATIC_REVIEW.json is the earlier pre-execution review and intentionally retains its pending status; ROOT_ACTUAL_REVIEW.json records the completed build review.

Source: 4,459 functions, 44,249 blocks, 210,876 instructions, 25,193 external call instructions, and the original 64 units. The published component and original native-structure checks are the binding basis. This is a machine-build result: the new image has not been executed here; no semantic model or full SOURCE qualification is inherited. The original ELF objects, link payload, and executable remain at the pinned host paths in the original records and are not embedded in this metadata package. PyTorch parity and the 7-getter composition remain separate work.
