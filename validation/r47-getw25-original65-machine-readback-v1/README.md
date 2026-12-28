# Getw25 complete machine readback

The read-only verifier completed in 13.182814325 seconds under the original 180-second / 2-GiB address-space limit. It used the unchanged complete 3,503-byte verifier, reread 362 pinned original files, inspected every existing ELF object in the original 64-unit population, and recomputed the original stack bounds. It executed no compiler, linked program, semantic model, or SOURCE gate.

Each of the 25 selected getter bodies now has 162 bytes of machine code and a 640-byte frame; each original had 942 code bytes and a 992-byte frame. Selected totals are 23,550 to 4,050 code bytes (19,500 removed) and 24,800 to 16,000 frame bytes (8,800 removed). The complete linked image decreases by 20,480 bytes, including layout effects. Maximum path remains 459,408 bytes; required stack is 463,504 bytes; sum of all frames is 9,050,160 bytes. A sum of frames is not a maximum execution path.

The complete 25-record file includes every old/new HIA function, each old machine record, all new machine-code bytes as canonical hex, and each exact import/call target. Original process records and JSON bytes are preserved. The 3,744,460-byte all-unit stack record remains pinned on the original host pending the separate lossless archive; this packet does not claim to contain that large file or to qualify native behavior.
