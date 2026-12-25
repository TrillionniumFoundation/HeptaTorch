# Canonical frozen PyTorch CPU source build

This independent successor materializes a fresh CPU build checkout from the exact raw Git objects for commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. It retains the complete original checkout bytes whenever those bytes differ from the pinned Git object. The existing strict source comparison still applies to every final tracked file.

## Observed problem

The original run [51689602483](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51689602483), job `159784511507`, fetched the exact commit and completed recursive submodule checkout, then failed during the first complete source inventory with `every complete worktree blob matches Git`. All fourteen recorded subprocesses had stopped successfully. CPU compilation and Torch import had not started. The [whole observed report](../actual_collector_terminal_recovery_v1/actual-results-v638/frozen-source/root-observed-finding.json) and original terminal remain retained.

The original failed assertion did not save the mismatching pathname or actual file identity. Its precise byte difference is therefore unknown. The frozen upstream [.gitattributes](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/.gitattributes) contains an explicit CRLF rule for `.bat` files. Git documents that this attribute can make working-directory bytes differ from the canonical repository object even with `core.autocrlf=false`. That is a concrete source-materialization issue addressed by this successor; actual execution must establish which differences are observed.

## Source materialization

The original fetch and recursive Gitlink checkout run first. The complete source reader reconstructs the original commit and tree as before. On its pre-build pass only, a mismatching regular tracked file is processed as follows:

1. Read and retain the entire original worktree file and its identity before any write.
2. Read the exact tree entry through `git cat-file blob <object>`, using the original stopped-process supervisor and its existing time and stream limits.
3. Require the complete returned blob to match that exact Git object, then write those full bytes to the owned temporary checkout and preserve its executable mode.
4. Read the entire resulting file again and apply the unchanged strict comparison against the Git tree.

Symlink handling, exact commits, all direct and recursive Gitlinks, full tree reconstruction, fixed source fixtures, file and process limits, CPU build settings and reference identity checks remain unchanged. The post-build source inventory performs verification only; it never corrects source files. The whole before/after source comparison, complete source archive and stopped installed-wheel checks remain required.

Each changed file retains an immutable observed record, full original bytes, the exact canonical Git stdout and a completed materialization record. The stopped reader independently checks those records against the source tree, original process receipts and the final source bytes. Failure output prioritizes the original exception, first difference, complete summary and last materialization records. The console retains its existing 2 MiB bound; full files remain in the job artifact.

## Actual workflow

The workflow is [hia-pytorch-frozen-source-cpu-canonical.yml](../../.github/workflows/hia-pytorch-frozen-source-cpu-canonical.yml), job `frozen-pytorch-cpu-canonical`. It uses a separate fresh directory keyed to the real run and attempt. The original workflow and its failed evidence remain unchanged.

The input contains 22 complete fixed files, including six Python files and thirteen frozen upstream source fixtures. The extra upstream fixture is the complete `.gitattributes` file. The original parent, source, build, install and stopped-reader budgets are unchanged. Whole CPython compilation happens before project execution.

The successor is awaiting actual execution. Successful canonical source materialization alone does not qualify a CPU build, numerical equivalence, any HIA operator or the full PyTorch rewrite. The original official wheel from commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` remains a distinct reference and is not replaced by this build entry.

## References

- [Git attributes and checkout line endings](https://git-scm.com/docs/gitattributes#_eol)
- [Git object content reader](https://git-scm.com/docs/git-cat-file)
- [Complete reversible producer and driver changes](complete-derivation.json)
