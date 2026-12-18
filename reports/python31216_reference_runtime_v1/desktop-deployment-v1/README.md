# Actual desktop Python 3.12.16 runtime

The unique durable deployment job `1a2898a33ad-774e-5955` completed with authoritative exit code zero, complete durable stdout (700 bytes), complete stderr (zero bytes), and both EOF markers. No timeout, cancellation, or automatic retry occurred. The bootstrap used the existing system interpreter only to transport the fixed inputs and execute the unchanged deployer; the deployed interpreter itself returned version 3.12.16 from its new prefix.

The transport consumed all 44 complete files pinned at `4fdac28b4b202065212d2343efb2032c70b648c7`, totaling 33,679,368 bytes, reconstructed the entire 33,196,128-byte XZ runtime archive, and checked all input bytes, hashes, Git blob identities and physical identities. The deployer checked all 4,272 runtime entries before and after the actual isolated interpreter probe, including every file, directory mode, and declared internal symlink. Eleven standard-library extension imports passed.

The complete 1,757,686-byte deployment report is retained without projection in `desktop-complete-deployment-report.json.gz` (240,465 bytes). Retrieval pinned the file version across all four chunks and reached EOF. The complete gzip stream was verified through CRC and EOF, then every one of its 4,272 entries was compared with the original complete member manifest. All 44 original transport inputs were independently compared again with their fixed complete local bytes and Git identities. The complete original requests, terminal records, bootstrap source, transport report, probe output, and stream bytes are present beside it.

Runtime prefix: `/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime`.
Executable: `/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12`.

This result closes the exact interpreter prerequisite. It does not qualify a Torch installation, HIA native execution, the original 35 numerical suites, or the full PyTorch rewrite. Reference packages must use separate installation directories so this fixed runtime prefix and its recorded physical identities remain unchanged. Source reports that bind a different interpreter identity require their original execution path or a newly prepared, explicitly bound source report.

