# Exact native-shape cold artifacts

shape.o is the complete 26,416-byte compiler output. link.input.bin is the complete 26,460-byte linker input. rankn-broadcast-shape is the complete 28,672-byte native ELF and linker output. All three were read in full, hashed independently, and uploaded as immutable Git objects with the original API responses retained.

The cold compiler/linker stage succeeded. The original candidate execution c72d is retired_unobserved: future original launch is fenced, historical execution is unknown, and current process quiescence was not verified. These artifacts do not establish a successful native numerical run. The new strict reader has passed source-only case encoding, complete result-schema and damaged-input controls.

The frozen compiler, linker, stack inspector and original support-source aggregate remain explicit external dependencies recorded by build.json. This increment is not a full installed toolchain or complete native-execution archive.
