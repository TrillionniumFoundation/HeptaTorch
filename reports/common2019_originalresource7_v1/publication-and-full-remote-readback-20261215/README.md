# Complete resource7 archive publication and remote readback

The original seven-case qualification passed independently (7 native sessions, 3 workers, 378 frames, 1060 assertions and 3 actual allocation-limit recoveries). The exact original result is in the sibling desktop-actual-20261215 report. The first pre-native NOT_RUN attempt remains preserved.

The complete archive includes all selected source/producer fixtures, both attempts, source-proof failures and unknown-launch receipts, the selected full common2019 build and all 280 individually bound qualification inputs. The preflight counted 1609 regular files and 109805805 payload bytes. Independent physical-source/tar-member readback and full XZ decode passed.

- Uncompressed tar: 112855040 bytes, SHA256 03e0357f88e3759e03a5a480d411e926ff0cc90ec6d7cf08e5ae3f8421d2203c.
- Compressed archive: 9046220 bytes, SHA256 ef1841cf9e6fa4e3f746659f9c7399dd6e8c3473fd0a189b52c8e64a51ff56b7.
- Raw publication: f2e0427ccc97353fc01f347b1737bb70b9e55e34, reports/common2019_originalresource7_v1/desktop-complete-raw-20261215.
- Every one of the 13 staged files was actually requested from the fixed public commit and fully downloaded (9848762 total bytes), including the one empty stderr file. Every complete SHA256 and Git blob ID matched. All archive fragments were assembled and the full tar digest was recomputed after XZ decoding.

Archive H1a2795efc11-10ced-1d2fd, publisher H1a279616e51-10ced-1d314 and remote-readback H1a27962e2c1-10ced-1d324 all have authoritative exit0, complete durable stdout/stderr and no timeout. Complete structured reports, real HTTP chunk receipts and H stream envelopes are retained here. The publisher used a separate Git index/object directory and preserved shared941 HEAD/index byte identity.

These are transport and preservation results. They do not execute native tests again, transfer old numeric PASS results, or claim the entire PyTorch rewrite is complete.
