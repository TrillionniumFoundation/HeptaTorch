# Enter the original public192 reader before admission

This source-only increment fixes one callback in the complete original 33-stage
preflight runner. The old callback returned a context-manager object without
entering it. The successor uses `with`, completes exit/cleanup, and only then
returns its observation. The exact 16,124-byte predecessor, 16,271-byte
successor and full inverse are included. All other runner bytes and original
numeric assertions remain unchanged.

Original runner SHA256: 652231b2db3d9a602c4743045f535b1dcf1a1119846e0ff184d5e2314acb4511.
Successor: ae86d59839b3b55ba84ef24c2095c742fe36bb663ba1ff14556efb564f6e8b72.
Actual observer: 19,459 bytes / 7d2932e4c83e4f535af31e0ac30c4d55b71b82ccd9a860ba5d6e493d84692f3c.
The separate main observer is a comparison input; it was not substituted.

## Actual outcomes

The exact unchanged original stage and old/new callback were executed in 16
controlled calls: normal entry/yield/exit, enter error, exit error, cleanup
error, no yield, two yields, BaseException and a non-context return.
The old callback reports eight false admissions without entering the reader.
The successor admits only normal completion and records all seven required
rejections. Full raw controls and exception traces are included.

A separate real-input execution used the original pinned CPython 3.12.16,
unchanged NG repository and actual observer. The old callback reports PASS
with zero input-bind/reader/derivation events. The new callback enters the
real reader and fails on this missing historical input:

/var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1/native-first/heptatorch

That original path was not recreated. The authoritative actual attempt is
exit 1, both EOF, 213 stdout bytes and zero stderr bytes. All 1,538 observed
inputs (1,524 registered) retained their complete contents and physical
identities. The attempt did not reach derive736; no real derivation or native
qualification is claimed. The complete callback/observer bodies, raw stage
failure, controller request/terminal/streams and actual summary are here.

## Verification and custody boundary

Run `python3 -I -S -B verify.py --output NEW --replay-controls`.
It checks every public member, the complete source inverse and replays the
same frozen controls in a fresh directory. Relocated raw tracebacks and timing
records remain separate; the declared semantic projection is compared.

This small source package does not contain the 1,538 observed input payloads.
Those payloads and all original observations have already been sealed on H
into 920 files / 240,031,319 bytes, archive 29,737,056 bytes /
ced6774077cb70d41d942960f52f23bbc2f73ed645558676d3b6dfde42105494.
Its full public recovery packet is being transferred separately; it must not
be described as present in this source increment.

The source33 gate, original35, current public192 numerical qualification,
default promotion and complete PyTorch rewrite remain unqualified.
No compiler/GuardVM/numerical population or resource limit changed. The real
request kept 1,200 seconds, 2 GiB and 100% CPU; no native/Torch process ran.
