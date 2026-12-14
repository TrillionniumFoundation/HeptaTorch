# Index views: source admission checkpoint

This checkpoint publishes the standalone 1488-function HIA source, protocol,
pinned cold builder, actual-reference collector, strict reference reader and
native/independent replay code. It does not publish a complete native matrix
qualification or close the full PyTorch rewrite target.

`source-admission.json` records the complete inverse to the frozen 1477 parent:
one dispatcher body changes, eleven explicit HIA functions are added and all
1,476 other parent bodies remain byte-identical. `source-manifest.json` binds
all 28 complete compilation units. `source-build.json` is explicitly
`SOURCE_CHECKED_NATIVE_NOT_RUN`; it is source admission, not an execution receipt.

`frozen-inputs-v2.tar.gz` retains the exact 28 input files used for the current
durable cold build/native run. Its embedded manifest binds every file's full
bytes and SHA-256. Archive SHA-256 is
`ffdc61db9e313bc93ff713e569f636986fc65a99fc6d91811bf46eac1688a956`.
Protocol/README and the separately completed interoperability sources were
added after that main input freeze and are not mislabeled as original inputs.

The frozen reference contains 180,510 real select/narrow/slice calls and 48
upstream results outside the admitted nonnegative tensor geometry domain.
Their original records and all native/pure execution evidence are being
retained for a separate complete qualification publication. No exact full
PyTorch compatibility claim follows from this source checkpoint.

The default runtime is unchanged. CPU noAD, finite geometry and six-dtype scope
apply. Autograd, other devices, the Python API and complete subsystem replacement
remain open. The earlier development candidate's smoke results do not qualify
the changed source or image in this checkpoint.
