# Native ExponentialLR: compatible object, HIA computation

The final isolated client adds `heptatorch.optim.lr_scheduler.ExponentialLR`.
All rate multiplication, integer/float power, epoch advancement and step-count
advancement use the existing HIA 61131 version2 implementation. No new Python
learning-rate formula, compiler run, HIA source change or image change is used.

## Exact implementation

`client-source-v2/client/heptatorch` is the final 15-file client. Its scheduler
module adds one export and one class. The complete old `StepLR`, `LRScheduler`
and helper bodies are unchanged. The fixed upstream class was read from the
complete PyTorch 2.15.0+cpu `lr_scheduler.py`, Git
`b3fde1c5f362c43936cb46a764e7179fa63b2c04`.

This upstream ExponentialLR uses `_is_initial`, not `last_epoch == 0`, for its
initial preservation branch. The new class selects HIA periodic mode0 with
period1 and operation epoch0 during initialization, and operation epoch1 for
ordinary multiplication. The real scheduler epoch and count continue through
the original HIA modes2/3/4; the closed form uses mode1 with the real epoch.
Consequently resumed construction preserves the current rate, a later direct
`get_lr()` multiplies it, and a normal step from epoch−1 to epoch0 multiplies it.
The object and its state dictionary have no extra `step_size` attribute.

The first new native run exposed one existing SGD metadata issue: when a user
supplied `initial_lr` before the defaults, `_prepare` appended it at the end.
The final client preserves the original input-key order only in the branch
where `initial_lr` is present, then appends missing normalized defaults. The
three-line repair changes neither validation values nor any parameter-update
algorithm. The four other optimizer classes remain byte-identical. The full
module forward/inverse relationships are included for both edits.

## Actual fixed reference and native observations

| Identity | Actual outcome |
| --- | --- |
| Reference65961 | Fixed Torch completed all 12 cases / 105 stages; 35.071971 child CPU seconds, 41.735604417 wall seconds, exit0 and real dual EOF. |
| Native70492 | Original client-v1 run: 10 cases passed and 2 resume cases failed their initial ordered metadata comparison; 91 stages recorded. Original exit1 and complete raw evidence remain unchanged. |
| Native4824 | Final client-v2: all 12 cases / 105 stages match the same frozen reference; 3,025 complete frames, 184 HIA scheduler commands, 38 SGD updates, 105 public53 successes. 8.306833 child CPU seconds, 8.647050774 wall seconds, exit0, real dual EOF and complete cleanup. |

All runs retain 90 CPU / 120 worker wall / 150 outer wall / 2 GiB / nice19.
The complete source package, 64 objects, link request, image, machine report,
client files and their physical bindings are reread by the original input
gates. The native image is the unchanged v6 image, 16,310,272 bytes / SHA256
`62902a6941d1d12feccc06e1c9b6d856a425f956eef6ff00c1253b9aba4e41d5`.
Its HIA runtime is `6ced6faa98b2aaf71129ecaf67e1fb6a8e19bd25b287506ceb98d1422de4d1a0`.

The 12 fixed scenarios cover ordinary chaining, direct `get_lr`, integer rates
and integer gamma, negative gamma consumed by real SGD, zero gamma and negative
exponent errors, positive/negative resume epochs, missing resume metadata,
three parameter groups, external current-rate changes, explicit negative
epochs, warnings promoted to errors, finite-power overflow, checkpoint restore,
and two scheduler objects sharing one optimizer. Snapshots compare scalar types
and bits, parameters, gradients, versions, optimizer/scheduler state dictionaries,
warnings and exceptions. Expected public API errors are matched as errors.

## Complete custody

`complete-custody-v1/INDEX.json` pins all **267 original files / 15,918,204 bytes**.
The full ZIP is **1,200,490 bytes** / SHA256
`e7271843dbb95db361a4dd99d0c1a5e10a290b13d94fbc36b0aa55009d4eb6d9`,
transported in 10 complete base64 pages. It contains both client generations,
all controls and whole inverses, all three original run directories, every
request/response frame, JSONL trace, stdout/stderr, terminal, per-case result,
the exact fixed upstream source files and license. Actual capture22923 passed
every original byte/nine-field identity, ZIP CRC, raw-DEFLATE EOF and full
transport inverse in 0.875446780 CPU / 0.999117435 wall seconds. The generated
transport resides in `/tmp/heptatorch-exponential-lr-complete-custody-v1`.

The v6 complete source/native body carrier remains separately pinned by
`dd3bf03088ad73fda27cbbb5886fba915fca838c`; it is not duplicated here.

## Scope

This is a finite public API result on the unchanged v6 image. It is not a new
formal cgroup or whole-Owner qualification and does not qualify a later combined
image/client without a new execution identity. Tensor learning rates,
unbounded integer results, nonintegral epochs and universal binary64 power
equivalence remain outside the current protocol. This cohort exercises real
SGD consumption; it does not claim new numeric coverage of the other optimizers.
The original native70492 failure, all prior StepLR failures and all old runs are
preserved. No damaged Owner or malformed wire experiments were used.
