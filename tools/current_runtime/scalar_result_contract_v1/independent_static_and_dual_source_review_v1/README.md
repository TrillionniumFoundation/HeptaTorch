# Independent Scalar source review

The [complete delivery](COMPLETE_DELIVERY.json) contains seven whole direct C++ source files, fourteen complete structured fetch results at the two fixed commits, the bounded actual reader, its complete process streams and the independent review of the HIA proof rules.

All seven files are byte-identical between target `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` and oracle-source `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The actual reader passed under 10-second CPU, 15-second alarm, 20-second outer and 256 MiB address-space limits. Root verified every delivered byte, all fourteen source/ref/path bindings and the complete actual process/report relation in [ROOT_REVIEW.json](ROOT_REVIEW.json).

The independent [static review](INDEPENDENT_STATIC_REVIEW.json) found no counterexample in the reviewed interval rules, exact closed-domain partitions, byte decoder and fixed-source block semantics. Its preconditions remain explicit: 64-bit unsigned/address semantics, an accessible immutable record, valid current-default binding and source-bound parsing.

The C++ frontend still requires valid object construction and ownership, symbolic payload validity, TypeMeta/macro/helper dependencies and complete exception propagation. Seven equal direct source files establish their own byte identities; they do not equate the two commits, their full dependency closures or built binaries. Complete frame and Owner behavior and formal runtime qualification remain separate.

The preserved C++ snapshots retain the [upstream PyTorch license](UPSTREAM_LICENSE) from the fixed target commit.
