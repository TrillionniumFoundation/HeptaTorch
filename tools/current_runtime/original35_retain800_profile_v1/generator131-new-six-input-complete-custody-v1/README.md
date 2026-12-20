# Complete custody of the new Generator131 six-input execution

This packet completes the archive transfer that was still pending in
generator131-new-six-input-actual-v1 (source/results commit
929f856ae2c5961d2d9ddb5893a58f3f5350fab0, merged on main as 8ae812e).

The complete original archive is 6,997,208 bytes with SHA256
49b9769c2e4b9adf0a9341c09e8242961e8561c935ff687702dad309361d5a56.
It restores all 341 members and all 98,978,702 original bytes: the 31-unit cold
build inputs, fixed compiler/linker/builders, all 101 build artifacts, the whole
13,352,960-byte b689 native image, actual ABI headers, both trace preparation
versions, all three new native process observations, and the three corresponding
durable process directories. Original POSIX modes and physical identities remain
in the complete archive manifest; newly restored copies have separate identities.

Every transferred Git object was fetched again and compared over its entire body.
The archive is carried by complete original H transfer responses in archive-sdk
and transfer-sdk. Both encoded and decoded original part checksums are verified.
The binary prefix and whole-file part tail overlap by 294,400 bytes; every
overlapping byte agrees. Their joined archive has the exact whole original hash.
Failed transport responses remain recorded and provide no successful coverage.

Run:
    python3 -I -S -B verify.py --output /an/unused/directory

The verifier checks every publication file and Git object identity, reconstructs
every original compressed byte without a gap, checks all overlap, checks the
whole XZ and expanded tar identities, restores every member and original mode,
and reruns the complete source-and-observation verification. It launches neither
the native application nor Torch. It rederives the owner/Core object bindings,
audits kernel allocation events and hardware execution stops, and reevaluates
the six expected entry decisions from the original request/Owner-before pairs
plus their new actual allocation observations. The other three original prefix
frames are independent negative controls: their pure source decisions exclude
Core and their actual observation contains no Core event.

All six new target inputs reached Core. Their three new native processes exited
0, with nine complete prefix frames and nine Core entry events in total.
The initial independent restore at H also passed all six source decisions and
three negative prefix controls. The complete 292,029-byte actual report and the
9,411-byte independent verification report are retained here. The prior source
capacity proof is bound in full to the identical native image; its execution is
not repeated by this verifier.

The initial trace preparation's pre-native header basename collision remains
a real exit 1. The first independent verifier's strict tuple-parameter rejection
also remains a real exit 1. Both failures, both corrected versions, all deployed
observer/model sources, original process metadata and full readback streams are
retained. No completed or unknown historical native job was replayed.

This closes custody for this newly identified six-input execution. It does not
change the six historical allocation-unknown HOLD records, complete the larger
original Generator131 CAS transfer, qualify whole35, establish a general entry
classifier, or complete the PyTorch rewrite.
