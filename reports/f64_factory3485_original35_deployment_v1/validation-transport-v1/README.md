# Actual first complete validation transport attempt: timeout

The durable desktop job `1a2898a71d9-774e-595c` reached the authoritative `timed_out` terminal with exit code 124 after its original 3600-second transport deadline. Its complete stdout and stderr were both empty, durable, synchronized and untruncated. This record does not claim complete validation deployment or any numerical qualification.

`request.json` preserves the exact request, including the complete executed producer, four bounded network readers, one-CPU quota, 4 GiB memory limit, nice 10 and original timeout. The separately published `validation_transport.py` is the same 11,844-byte source (SHA256 `69d99c5d0347bcb1d1590e370c26cb8856ae0abc9031b01284995c32297754a0`). Both original immutable basis files and all 2,829 original blob identities remain required; the target population is 603 directories and 708,963,896 file bytes.

The partial remote directory is retained at `/tmp/heptatorch-final3485-validation-transport-c10d-v1/data-v1`. It has no complete-input qualification. A subsequent independent read-only observation will use the unchanged original inventory reader to determine exactly which whole files remain available. This report does not infer a network failure cause from empty output. The producer can defer exception publication while its thread-pool context waits for pending requests; that source-level limitation is distinct from an observed cause of this timeout.

No compiler, native candidate, Torch numerical test or original35 case was executed by this transport. No original validator, source gate, population, Owner condition or native/reference test budget was changed.
