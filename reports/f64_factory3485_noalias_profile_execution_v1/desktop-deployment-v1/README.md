# Actual desktop deployment of the original E48 profile executor

The four complete source files from commit
`64803cc86a8dca1f608c4bf80bfa6bb31ffb21ce` were deployed to the independent
repository `/tmp/heptatorch-noalias-profile-execution-desktop-c10d-v1/repository`.
The consumer package is `tools/current_runtime/f64_factory3485_noalias_profile_execution_v1`.
Its full 446-byte lock remains
`9dc457941ff2d2dc32d8dd8591cad7807efe889799d94676dc03895ea51d6e78`.

The original fixed deployment program was reused byte for byte. Actual task
`1a28a3bb8df-774e-5faf` exited zero with 632 stdout bytes, zero stderr bytes,
both EOFs, no truncation and no timeout. Every deployed source file was read
in full twice with its Git blob, SHA256, mode and actual physical identity.
The complete original deployment report is 9,241 bytes, SHA256
`ff3114a01795bc70737daa419e76c69e2064333b6247bfbc5623b98e47770698`.
The original report bytes and 64-bit physical fields are retained unchanged.

An initial direct file write refused the missing destination directory.
That error is preserved. The actual deployment then created a new independent
directory through the original complete-package deployment program.

This operation only installed the fixed executor and archive writer. It ran
no cold-pair admission, compiler, native HIA image, Torch workload or numerical
test. Actual two-cold admission still requires both completed original builds
and their exact four outer/inner receipt hashes.
