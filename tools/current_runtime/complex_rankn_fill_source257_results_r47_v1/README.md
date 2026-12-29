# R47 complete original 257-case complex population: both clients

Both complete original 257-case runs passed on source INDEX `bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452` (39023 bytes), with native `76a989b5337070f7aca02d527b4eddd25e3b6980626fc61973643e1898701b8a` (16769024 bytes). The unchanged 16 MiB native image limit has 8192 bytes of headroom.

| Client | Original job | Observed / matched / mismatched | Elapsed seconds | Wire frames |
|---|---|---:|---:|---:|
| canonical | `1a2bfedccf6-49c7-10d3f` | 257 / 257 / 0 | 567.5737938570092 | 204946 |
| matching | `1a2bff9304b-49c7-10fa6` | 257 / 257 / 0 | 708.9090359350084 | 256173 |

Each original run used five batches and ten completed native capture/replay children, the original 1200-second and 4-GiB limits, 2580 complete Owner reads, all eight Owner tables, and 1799 autograd checkpoint records. Each client's own capture and replay wire streams are equal. Canonical and matching wire frame counts differ, so this result does not assert cross-client wire equality.

The two complete OBSERVATIONS.json files are byte-identical: 8414203 bytes, SHA256 `6e5e7c9460c86dabbcb7621b6ab37192975d5aa7c69c637dd457d18fb2d3560a`. The independent readback job `1a2c007e966-49c7-112c3` read all twelve original report/observation/evidence/checkpoint/difference/custody JSON files and produced `PASS_BOTH_COMPLETE_ORIGINAL257_CLIENTS` in 0.14093832502840087 seconds. The pinned binary Owner and wire files were covered by the original native controllers; this lightweight reader does not claim to download those binary files separately.

All twelve `.json.zlib_base64.json` files carry exact original JSON bytes, including any full-width integers and floating-point tokens. Decode base64, decompress zlib, and check the stated uncompressed byte count and SHA256. The transport controller compared complete decompressed bytes against the original file and reread unchanged source files; no original numerical JSON was parsed and reserialized for transport. All twelve envelopes were independently read in full from H and their envelope SHA256, compressed payload SHA256 and decoded-source metadata were checked before this handoff.

Raw process START/STATUS/STREAMS responses are preserved as received. A job shown as succeeded here has exit code zero, no timeout and complete durable logs. No original native run was restarted and no resource budget was expanded during recovery.

Qualification remains scoped to the complete original 257-case complex population on this exact source/native pair. `complete_SOURCE_admission` is null and `full3043_qualification` is false. This is not qualification of the full SOURCE population, full 3043 cases, a different combined47 native, or a full PyTorch replacement.
