# Complete dependency recovery for original regression CI

The first base CI run, 49486449244 (job 152342226366), completed all cold-build
steps and the private installation copy, then failed in the original35 stage:
the original reference launcher reported NOT_RUN with "No module named
'typing_extensions'". The support requirements contained only the fixed NumPy
wheel, while Torch had deliberately been installed with --no-deps.

The original270 stage was skipped. The failed job retained its full stdout,
stderr and reports. Its evidence upload finalized artifact 16858660763
(1,162,260,414 bytes, SHA256
1a9a13b830b9f063215a045f3cddc031bf6af95a2fb9b4de467e3fb48b241b7e).
The job reports a complete member readback of its inner archive. This checkpoint
preserves the complete decoded job log; it does not claim that the root
downloaded the entire hosted artifact.

## Recovery

The corrected base and live32 workflows keep their entire cold-build prefixes
and original regression commands byte-identical. Only two explicit installation
blocks change. A fresh pip resolution includes the exact official Torch URL and
the unchanged NumPy requirement. The full resolver output is preserved, and
each selected dependency is converted to a direct wheel URL with its SHA256.
The resulting lock is installed using --no-deps and --require-hashes. Torch
retains its separate original fixed-URL installation report.

pip check verifies the complete installed dependency graph. The new verifier
then checks every selected distribution's actual version, dependency metadata
and direct-wheel URL/hash, imports the real Torch, NumPy and typing_extensions,
and executes a small Torch/NumPy interoperability preflight. This is performed
in both the installed environment and the copied private interpreter before
running the original regressions. The existing complete private-tree custody
reader still checks all copied bytes before and after execution.

Dependency versions are resolved once per fresh CI run and frozen in that
run's retained resolver report and generated lock before installation. This
change does not claim a repository-wide predetermined version lock for all
future PyPI dependency releases. The original Torch and NumPy wheel pins are
unchanged.

## Evidence and remaining gate

Source validation checks the exact whole-workflow inverse, every Bash run
block, all CLI entries, and acceptance/rejection of explicitly synthetic
resolution inputs. It performs no reference import or native qualification.
The fresh corrected CI must actually finish before its gate can be closed.
The failed run remains a failed run; desktop qualification of the unchanged
image is recorded independently.
