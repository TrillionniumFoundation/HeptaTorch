# Mixed48 complete replay successor v2

This source package is an explicit successor to the frozen v1 replay. The original native48 completed on exact unified3128 with 33 matched cases and 15 numerical/Version mismatch cases (456 differences). The first replay exited 1 because v1 required a redundant frames.jsonl that the native producer did not write. That original failure remains part of the complete archive.

The native producer did record every frame in each complete result.json and both complete binary transport streams. v2 reads that original frame array and checks every magic, length, payload, digest, ordering, and full EOF against those actual streams. It does not synthesize a missing original file. The original Replay and CasReadback implementations, all numerical, identity, Owner, lifecycle, complete CAS-population and unchanged-input assertions remain byte-for-byte intact. native.py and the full 48-case matrix are unchanged.

The complete predecessor pure.py is included as basis-pure-v1.py. pure-inverse.json contains the two unique literal edits and complete forward/reverse source hashes. No new execution or numerical qualification is asserted by this source package. A successful replay will preserve all original 15 failing cases and 456 differences; it cannot turn the underlying native run into a numerical PASS.

Run with actual Python -I -S -B, the complete observer/project sources, original full native evidence, all nine fully pinned actual reference inputs, and a new output directory. Use the existing complete CLI; do not rerun the native cohort or Torch reference to validate this reader change.
