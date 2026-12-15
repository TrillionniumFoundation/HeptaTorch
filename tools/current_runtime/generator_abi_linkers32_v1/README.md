# Generator131 ABI probe linkers with a 32 MiB input envelope

This tool prepares the two original ABI probe linkers for all 37 objects of the qualified current2019 image. It does not qualify Generator131 or run the application.

The original runtime and legacy session linkers are reconstructed from complete fixed source inputs and really compiled and linked. Their full ELF bytes must equal the original pinned tools. The only application-facing HIA change in each new tool is the `f0.v29` input limit, from 8388608 to 33554432 bytes. The output image capacity and every other instruction remain unchanged. The original sources are preserved as complete inputs and checked by whole-source inverse derivation.

Two independent cold runs completed successfully. Each executed all ten required compiler and linker processes, with complete raw requests, stdout, stderr, executable observations and actual exit status. The two new runtime ELF hashes are `5d57806d400c6d961a0db6233c6b778958c58c4cbe5401cad835c8bbd211ae88`; the two new legacy session ELF hashes are `ab88b780892a329d0ebca8b8e43302196018c8362db83a1caec08f80fdbbd24a`. A separate complete artifact pair reader and the original 131-case runtime gate are still required.

Fixed inputs are archived at `evidence/generator131-abi-inputs-v1/fixed-stack-inputs.tar.xz`. Both cold authority records are under `reports/common2019_generator131_v1/toolchain/`. The production entropy session linker and current2019 application image are unchanged.
