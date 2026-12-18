# Complete-checkout joint 3294 build

This profile reconstructs the joint 3294-function HIA runtime from repository sources, without historical aggregate files. It preserves the original 633 pinned source inputs and adds the complete gradient-assignment, shared-gradient, native backward, detach, and live-held-input producer chain. The staged checkout contains 672 files; the profile checks all 671 non-self lock entries before and after construction.

## Actual verification

The complete checkout was materialized and the source pipeline executed under the unchanged process supervisor. The complete source passed all 3294 function SSA checks and parent inverses. Two fresh cold builds each compiled 63 units. All 196 output files, including modes, matched between the builds. Source: 10815705 bytes, SHA256 `3b2556395ae1c4d8c032ad79805ade8920a5815e5d909fe5eac31af8444805a3`. Native: 12238848 bytes, SHA256 `a7ed4f19fc6de47c29b01635f1d54ee5e27248c4a2f681be0798f94520dbe584`.

Job `1a2866ab5df-774e-3865` ended successfully with exit 0. Its entire 18768-byte stdout and empty stderr were read back after authoritative durable completion. All child process terminals and source inputs were checked. The generated source and native bytes also equal the previously built joint 3294 image; this build report does not transfer numerical qualification to another image.

Four Makefile dry runs passed under job `1a2866dce92-774e-3895`: the two new explicit targets, the existing unified source target, and the existing rank-N source target. The Makefile change has a complete original-file inverse. The source composer and cold compiler were executed by the checkout job; the Makefile job itself performed dry runs only.

## Reproduction

```sh
make unified3294-source UNIFIED3294_OUTPUT=build/joint3294-source
make unified3294-runtime UNIFIED3294_OUTPUT=build/joint3294-native \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

The compiler and linker must match the profile's existing tool pins. The new targets select an explicit candidate profile. The canonical 800-function manifest, default integrated1409 target, original source locks, numerical observers, resource bounds, and full-contract completion counters are unchanged. This publication closes reproduction from a complete checkout for this candidate; promotion through all 35 canonical groups and complete PyTorch equivalence remains separately gated.

## Evidence

The adjacent files contain the source admission, complete paired cold product inventory, actual checkout controller result, Makefile derivation and dry runs, exact launch requests, controller sources, and complete process stream readback. Launch requests were stored as Git blobs and read back in full before execution. All published blobs were subsequently verified by complete Git GET. `Library_saved` is false; GitHub is the requested destination.
