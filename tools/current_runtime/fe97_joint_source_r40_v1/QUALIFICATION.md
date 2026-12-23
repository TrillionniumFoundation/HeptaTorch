# Complete public FE99 source qualification

The original public runner actually restored and qualified all 97 aggregate functions plus both linked support functions. The 171 unchanged original component files, all original source predicates, all 18 original corruption controls, and all 8 additional controls remain present. This is a source gate only; it does not transfer native numerical qualification or claim a complete PyTorch rewrite.

`PUBLIC_INPUTS.json` SHA-256: `e5548a22984dc2594c6b3d7f6be976fcb73ca32fd1288abf20dd42898fc4e31d`.

Run `python3 -I -S -B run.py --inputs-sha256 e5548a22984dc2594c6b3d7f6be976fcb73ca32fd1288abf20dd42898fc4e31d --output /absolute/fresh/output --timeout 600` to restore and actually rerun the full gate. `restore.py` accepts the same manifest pin for restoration only.

The recorded actual qualification, original stdout and stderr, process receipt, source summary and complete compressed 100 MB report are archived without omission. Run `restore_qualification.py --inputs-sha256 <caller-verified SHA-256 of GIT_INPUTS.json> --output /absolute/fresh/output` to restore that record and decompress the complete report. The archive is verified member by member and read back in full. All earlier linkage failures and the public wrapper syntax failure remain available; the unknown SSH launch has a recorded immutable fence and is not reported as a completed run.
