# E48 original acceptance input deployment

This package deploys fixed original source and fixture inputs for the later E48 original acceptance path. Its first executable stage is `foundation.py`. It does not run a HIA compiler, a candidate native executable, Torch, the 33 original source gates, the F64 numerical controls, or any original35 group.

## Fixed original source scope

The exact immutable source is `0eed51343a919fdf15775ef25a3b4135dfda0519`. The manifest contains 2,130 files and 52,242,980 bytes. These files cover 52 complete enclosing source packages, 190 original shared/flat files and two original reviewed-intent fixture files. The manifest retains all 524 original SHA256 source contracts: 221 execution inputs, 206 observers, 23 frozen inputs, 90 frozen observer inputs, the 34 original source members of the earlier 40-file preparation basis, and the unchanged controller reader. Those overlapping sets are counted independently. The six remaining preparation-basis inputs are the original Generator archive/manifest pairs in the separately deployed validation tree.

The transport binds the original Git modes and blob identities for every file and each complete package tree identity. It requests 1,889 distinct whole objects, 51,232,122 bytes, in 60 bounded requests. Each request contains at most 32 objects and at most 8 MiB, except that an individually larger fixed object is requested alone. The actual current largest batch is 3,715,784 bytes. There is no automatic retry and no remote ref write. Standard Git uses the existing `gh auth git-credential` helper; the program never reads or prints credential values.

The program verifies the full selected Git tree before fetching payloads, validates every `cat-file --batch` frame and EOF, applies each original mode to a new ordinary file, and rereads every complete file. All materialized file inodes are distinct and link counts are one. A fresh local Git index tracks the exact 2,130 files so the unchanged original materializer can use `git ls-files`. This is a declared source projection, not a claim to have checked out the entire repository. The file projection includes historical evidence solely as required input data; it transfers no historical qualification.

## Invocation

Use the actual frozen Python runtime, with its prefix left unchanged:

```text
/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12 -I -S -B foundation.py --manifest foundation-manifest.json --output /tmp/heptatorch-noalias-original35-deployment-c10d-v1/foundation-v1
```

The output parent must already be a physical directory; the output itself must be absent. The program requires exact CPython 3.12.16 and active assertions, explicitly sets umask 0022 and records the previous mask, uses one available CPU, and retains the original initial 21 GiB/final 20 GiB free-space floors. Git request budgets are 600 seconds for fixed fetches, 300 seconds for complete payload/index operations and 120 seconds for small local metadata commands. Every subprocess request, full stdout/stderr and actual terminal receipt is retained under `processes/`. A failure remains a failure and its partial output remains available. A successful source-input deployment is reported only after complete postreads; it does not make the later original acceptance commands pass.

## Existing independently deployed inputs

- Complete validation: fixed `a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a`, 2,829 files plus 603 directories, 708,963,896 file bytes. Its actual deployment is published at `57a13bda68d94fab9fc1a7f91d03e6731b5356cf`; the live tree is `/tmp/heptatorch-final3485-validation-git-c10d-v4/data-v1/validation`.
- Two independent exact Python3.12.16 references: actual successful original seven-process installations, all private members and both independent 12,567-member/751,277,549-byte immutable wheel snapshots, published at `5caf9332f6b6482948b6225c75b355604625db1c`. Their root is `/tmp/heptatorch-reference31216-desktop-c10d-v2/prepared-v1`, with `reference-a/bin/python3.12`, `reference-b/bin/python3.12`, `repository-a` and `repository-b`. A new candidate directory still requires the unchanged original reference materializer and all original live reference checks. Existing success is not transplanted to a different path.
- E48 source/profile components: 209 files/6,170,795 bytes, actual deployment published at `c4ce87097d5bed2eb294ba6d940f1ef7532d2508`. The live repository is `/tmp/heptatorch-noalias-original35-components-c10d-v1/repository` and its sibling `components-manifest.json` binds all 209 source files.

The complete E48 materializer is a separately owned, independently checked input. This foundation stage does not substitute the old 8c/c755 materializer for it and does not manufacture a positive cold profile. Later assembly must bind its final immutable version and the two actual independent E48 cold outputs before generating exact source-gate/F64/original35 commands. All original 33 source gates, 35 groups/16,365 cases, F64 1,124 cases/1,175 sessions, six Generator input files and seven fixed reference source roles remain mandatory.

## Actual finite controls

`controls.py` ran under exact local CPython3.12.16 with `-I -S -B`: 7 positive and 40 refusal controls passed. They cover the entire fixed manifest and batching census, original populations/modes/roles, unsafe paths, full binary and empty payload frames, changed/truncated/extra payloads, the original strong hash contract, tree kinds, single-link physical files, symlinks, hardlinks, extra files, and actual local Git full-package selection and forced tracking of ignored original files. The complete report and terminal output are published under `reports/f64_factory3485_noalias_acceptance_deployment_v1/foundation-controls-v1/`. These controls establish their stated finite input-handling scope; the complete desktop foundation deployment remains a separate actual run.
