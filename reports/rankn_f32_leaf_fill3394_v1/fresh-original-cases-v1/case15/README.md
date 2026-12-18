# Original case15: remaining F32 graph blocker

The unchanged f32-third-matmul-layer-still-refused fixture failed on exact current3394: third public32 matmul returned9 while the original fixture expected7. This is distinct from earlier public201 nonleaf-fill refusal controls.

The complete failure has25 public commands,26 original entry attempts and13 complete states. Root independently reconstructed all state bytes and bound every whole request/response/entry. All699,024 committed Owner bytes are unchanged. Only three discarded-trial bytes differ:0 (0 to9),88 (0 to7),97 (0 to32); no unverified field interpretation is assigned.

Backward, Saved checks, releases and final empty Owner were not reached. This case remains a blocker. Complete typed F32 graph construction and reverse propagation are still required. Native/Torch application qualification and full rewrite remain HOLD.
