# Independent F32 sum and mean SOURCE checks

This workflow directly runs the existing, fixed Sum23 and Mean49 checker programs with CPython 3.12 and `-I -S -B`. Their explicit call recorders execute the candidate Python methods and inspect protocol requests and cleanup. They perform no tensor arithmetic, HIA compilation, Torch execution or native qualification.

`complete-inputs.json` fixes eight source files: the canonical runtime, both candidates, their complete components and delta, and both original checkers. The workflow verifies complete byte length, SHA256 and Git blob identity for these files and the declaration before compiling all five Python sources.

The two checkers run independently. Each saves complete stdout, stderr and exit code. The second is still attempted when the first fails after input verification. Their original source-report.json files are preserved without rewriting their verdicts.

The readback step attempts all nine expected output files before validation. It reuses the original SOURCE14 whole-file reader and 12,288-byte base64 transport unchanged, including whole and part identities, ordered offsets, begin/end markers and complete post-read equality. The complete aggregate readback is emitted on failure too. Success requires both original report predicates, exactly 23 and 49 distinct passing controls, zero exits and success of all three actual GitHub input/control steps.

The always artifact contains full source inputs and process outputs. These new source-qualification-v1 files and the new workflow do not match either existing heavy sum/mean native workflow's exact triggers. The candidate, canonical installation, actual numerical suite and collector are unchanged.

Actual CPython results remain pending until GitHub Actions finishes. The finite author review and complete workflow forward/inverse are stored in complete-forward-inverse.json.
