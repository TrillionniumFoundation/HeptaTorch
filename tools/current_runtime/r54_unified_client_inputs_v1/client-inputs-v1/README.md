# Unified Client input materializer

This package derives the complete canonical and matching Client inputs for the actual unified 110-file source endpoint. It first reruns the entire immutable prior Client derivation and checks its actual 248-input / 860-read report, then reruns the unified source producer and checks all 115 inputs / 345 actual reads. It reads every current source payload and every prior Client payload. Both complete Tensor modules differ from the prior matching endpoint only by the 33-byte requires_grad protocol-version selector. All 26 sibling modules and all original model observations remain unchanged.

The executable launch uses the original ai395 interpreter, cwd, isolated flags, environment, nice value, 35-second outer timeout, and 256 MiB limit. The production main retains the original 15-second CPU and 30-second alarm configuration. Only the complete controller, stdin, and create-only idempotency key change; the full original/new launch inverse is included.

The actual local filesystem fixture exercised the complete production main in five separate processes: successful 20-file publication, unchanged rejection of an existing target, rejection of a changed complete input before creation, rejection of an extra historical directory member before creation, and retained 17-file staging plus FAILURE.json after a final-input-read failure. It observed all 2,038 reads, 505 stable input versions, and all 17 exact payloads. The only fixture adapters map fixed logical paths and attach those filesystem aliases to the original loaded modules. No model, native program, or H process ran.

The local resource record is preserved verbatim. It reports CPU usage above 15 seconds despite reporting RLIMIT_CPU=(15,15). This record proves the configured limits and filesystem behavior, not host enforcement of the CPU limit. The H launch does not increase the limit; actual host execution and its outcome remain required.

The complete request has 505 fixed input paths. Five source and historical Client trees must match their exact full inventories before creation and again before atomic publication. Original no-follow, single-link, fsync, create-only atomic publication, and failure-retention helpers remain intact. Every declared input is read and checked again before publication.

All SOURCE, cold, original32, and original3043 qualifications remain null. Prepared outputs cannot be substituted for an actual materialization report. The CURRENT_ASSETS client layer has separately been supplied to the independent Owner/Core producer.
