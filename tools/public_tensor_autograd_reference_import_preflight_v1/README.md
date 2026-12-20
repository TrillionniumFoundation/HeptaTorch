# Autograd reference importer preflight

The fixed Autograd run 50547036279 stopped before its Torch child because run.py still required the earlier common.py SHA256. The complete current reference.py and read.py carried the same stale helper identity. This package keeps the seven corrected production files under a separate candidate tree until the short CPython job has produced and preserved its complete result.

The job uses CPython 3.12 with -I -S -B. It executes the original whole common.module loader and the actual run.helper, read.helper, and reference.C import paths. Each old importer must still raise its exact original ValueError against the current complete helper; each corrected importer must load that exact helper successfully. The modules have non-main names. The Torch/native entrypoints and pure numerical reader are not called.

The nine candidate files and four before-tree files are checked before and after the imports, including complete bytes, SHA256 and seven stat fields. The unchanged 32-case fixture remains byte-identical. All seven repaired production files retain their complete forward and reverse source record in the repair evidence.

Publication is deliberately two-stage. First publish this independent short workflow, check.py, source-lock.json and the candidate/before trees. None of those paths matches the existing long Autograd workflow push filter. After receiving the complete actual preflight PASS with the exact candidate identities, publish the same seven candidate byte strings to their original production paths. That separate publication runs the existing long gate; it does not reuse any old numerical or native qualification.

The original failing run/log and all its numerical fixtures remain intact. Actual preflight run/head/job/result are unknown in this source package. The candidate long workflow is an ordinary file below reports/, not an active .github workflow.
