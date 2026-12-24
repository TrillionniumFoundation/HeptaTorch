# F64 high-rank Saved and retained-gradient correction

This release contains the two native function corrections over the frozen 4,148-function cumulative source. The corrected native image is `ac781dca98dc53640d99775878fd9a553ef22b0a657d438a47c50f79efcf8123` (15,798,272 bytes).

Original F64 338/338, F32 221/221 + 112/112, Saved 204/204, and inline Saved messages 42/42 passed on that image. The 72-control regression is included in the 338 total. All original baseline failures remain preserved.

See [the complete package instructions](package/README.md) and [the exact release scope](DELIVERY.json). The self-contained entry points are [reconstruct.py](package/reconstruct.py), [build.py](package/build.py), [run.py](package/run.py), and [verify_evidence.py](package/verify_evidence.py).

The source-only input index is `package/SOURCE_INPUTS.json`, SHA-256 `b87e18dbfe674f78579ae74fce4e0ce25d59fe9d4ec894199d350e72076fb0a3`. The complete package index is `package/INPUTS.json`, SHA-256 `c73da69617dcc9ac0e78f13f3109c6f5f8387ac80b29a890f1a9e745a052d1a5`.

The package directory has exact membership of 162 files. Keep verification receipts outside that directory. [verification/REPORT.json](verification/REPORT.json) records the actual public evidence verifier execution; all 17,577 members of the five evidence archives were fully read and checked. The source and original72 packets contain another 90 and 99 pinned members respectively. No numerical cases were rerun during archive verification.

The public reconstruction and 45-process cold build were actually executed and reproduced all 45 ELF products plus the complete link request. Complete before/after function bodies, all 62 source inverses, both 14-file clients, original controls, Owner states, replay frames, and full process authorities are preserved. See [package/QUALIFICATION.json](package/QUALIFICATION.json), [package/AUTHORITIES.json](package/AUTHORITIES.json), and [package/ARCHIVES.json](package/ARCHIVES.json).

This release qualifies only the listed groups on this image. It does not promote the default profile or complete the full PyTorch rewrite. The production registry remains 0/2590 native entries, 0/688 derivatives, and 0/17 subsystems.
