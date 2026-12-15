# Typed Saved219: original 36 native cases and complete replay

The exact Saved219 ELF completed the frozen 36-case native plan with natural exit 0. These are finite no-gradient CPU Saved lifecycle cases. The original results include 1,332 request/response frames, 4,032 Owner records, 540 rejection/rollback checks, 756 seventeen-field snapshots and 396 alias relations.

[master.json](master.json) binds the exact image, fourteen native source files and three pure-reader files. The native sources are published under [tests/typed_saved219_v1/native36](../../tests/typed_saved219_v1/native36); the offline reader is under [pure36](../../tests/typed_saved219_v1/pure36).

## Original bytes and independent checks

[actual-native.json](actual-native.json) retains the complete original first/terminal SDK, supervisor streams, reports and physical metadata. [complete.tar.xz.base64](complete.tar.xz.base64) preserves the entire 516,088-byte archive, SHA-256 1174ed96257462b59353955203a94d387fef5bd2acfc08264421004d0cc277e4. All 789 members and 15,348,318 payload bytes are accounted for.

[actual-pure.json](actual-pure.json) records the original complete offline replay: 504 unique Owner files and 327,143,232 decoded Owner bytes, all original case predicates retained. It also preserves the original single-case diagnostic archive.

[peer-review.json](peer-review.json) and [peer-checker.py](peer-checker.py) independently verify all complete request bytes, framed responses, Owner CAS objects, eight tables, physical checkpoints, release/refusal/rollback behavior and seventeen-field timelines. ROOT actually reran that exact reader on the original immutable inputs. Its complete 14,748-byte [root-peer-report.json](root-peer-report.json) is byte-identical to the original independent report. Successful readonly operations may replace an Owner pointer while preserving all bytes; refusals preserve both pointer and bytes. The original reader development failures and exact corrections remain in the peer review.

The preexecution capsule with two extra auxiliary terminal-LF differences is preserved in [original-preexecution.json](original-preexecution.json). [frozen-native-sources.json](frozen-native-sources.json) binds the actual corrected physical source copies used in execution. No candidate ran against the earlier packaging receipt.

## Remaining scope

No official Torch SavedVariable observation or strict native-versus-reference comparison has run in this 36-case package. [remaining-boundary-review.json](remaining-boundary-review.json) independently shows that the original 36 cases keep at least one Tensor alive while a Saved exists, contain only old-format rejection checks for opcodes 47/48/49/56, and use requires_grad=0. Separate sole-Saved/last-owner, old46–56 positive-isolation and AD-refusal controls are being developed without changing these original 36 cases.

This finite success does not close autograd restoration/hooks, forward AD, inference, historical 283 SGD differences or untested ranks/layouts. The full-contract counters and default 800/15 profile remain unchanged.
