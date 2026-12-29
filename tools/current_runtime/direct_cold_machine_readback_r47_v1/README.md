# Direct-cold complete machine readback

This reader binds the complete 110-file source assembly, all 64 object files, all 65 original build process records, the exact reconstructed linker payload and the final native ELF. It retains the original builder, stack inspector, 14 limits, complete call matrices and per-function longest stack paths.

READBACK.py derives from integrated_machine_readback_posix_r47_v1. The only changed top-level function is verify_posix_cold. DERIVATION.json records exact full AST equality of every other node. The revised function checks the actual recorded direct Python cold launch, captured stdin program, observed POSIX limits, all stdout bytes, raw terminal and authoritative H status. It accepts only the reviewed 1365-byte cold program with SHA-256 cb27c2a51996ebb4deeddfde40bb64b97c28df8c8d55b626b903ca8485760f02; a different program requires a new review.

POSIX_EXECUTION.py and REVIEW_PROOF.py remain byte-identical to the prior published controls. The former enforces a 600-second reader timeout and 4 GiB address-space limit with an isolated interpreter and explicit PATH/LC_ALL. The latter independently recomputes every graph path from the full decoded proof. Neither reader executes the compiler, linker, runtime or a numerical fallback.

## Executed endpoint

The validation records are in validation/r47-complex-cast-joint-machine-39d4e389-v1. The source contains the complex32 high-rank, integer-cast and fill repairs together with low-rank complex64/128 integer conversion. Native SHA-256 is 9cc20272f62172dd6ab82998dc2fcb7b711bc39b78ae47726a1aecd70c5b60d3.

All 64 units pass full machine decoding. The independent proof review covers 8367 graph nodes and confirms every longest path. Physical totals are 4489 functions, 44436 blocks, 212388 instructions and 26485 imported call occurrences. Maximum path is 459952 bytes and total required stack with reserve is 464048 bytes. Image size is 16769024 bytes, 8192 bytes below the original 16 MiB limit.

The original cold run completed in 20.464076 seconds. Its captured parent observes 4 GiB address space and 600 CPU seconds; the fixed program sets a 600-second parent alarm and the operator supervisor had a 620-second timeout. The evidence records this successful execution within 600 seconds and does not substitute a hypothetical child watchdog claim. No cold cgroup observation or separate child cwd/environment observation is asserted. The reader itself completed in 3.820071 seconds with the exact observed reader limits.

## Reproduction

Prepare a fresh directory containing READBACK.py, POSIX_EXECUTION.py and a request with the complete file pins and direct cold evidence. Execute python3 -I -S -B POSIX_EXECUTION.py. Existing output directories are rejected. The published request binds this exact immutable endpoint.

To recompute the published proof without raw objects:

    python -B tools/current_runtime/direct_cold_machine_readback_r47_v1/REVIEW_PROOF.py validation/r47-complex-cast-joint-machine-39d4e389-v1

The public execution receipt omits only the parent's environment values. It retains their key names, the private original receipt identity, the complete command, stdin, stdout, stderr and the machine child's exact observed environment. These omitted parent values are not used by any graph or machine check.

Complete SOURCE and numerical population results retain their own image-bound gates.
