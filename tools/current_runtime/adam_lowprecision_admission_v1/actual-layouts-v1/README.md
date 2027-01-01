# Low-precision Adam public execution and retained layout failure

The new v5 image 7cd49583f4cfec8948b18d659eea494c69a67173effc0b740b40287f3ca4b3da executed the inline8 cohort successfully: 8 cases, 72 stages, 24 Adam updates, 72 public Owner audits and 5776 frames. This includes state checkpoint/restore. Session31768 used 12.074896 child CPU seconds and 12.265380375 wall seconds.

The separately predeclared layout32 reference completed all 32 cases and 288 stages with fixed Torch, session90470. Complete 15400-file installed-site audits before and after were equal.

The actual native layout32 session93247 is FAIL. All 32 cases ran; 18 completed nine stages and 14 Half cases failed their first-update snapshot. There are 190 recorded stages; 98 expected later stages were not executed. All 580 recorded mismatches are Half NaN sign/payload bit differences. All 16 BFloat16 cases and two empty Half cases passed. NaN mismatches remain failures; the next repair addresses the private Adam arithmetic path. The original round_f16 converter already preserves sign/payload.

All actual cohorts retained 90 CPU /120 worker wall /150 supervisor wall /2 GiB. Their complete original pipe EOF, exit, process identity and cleanup records are preserved. No damaged Owner or malformed wire execution occurred. No whole SOURCE, aggregate cgroup or universal Owner qualification is granted.

Lossless carriers preserve every file in the three completed original directories: reference32 (41 files /6660057 bytes), native inline8 (62 /4972120) and native layout32 (230 /14738436). Complete ZIP CRC, raw-DEFLATE EOF, SHA/Git identities and unchanged original readback passed. Full original reports and indexes remain byte-exact, including 64-bit timestamps; this delivery summary never re-encodes those physical observations.

The old failed reference23068 is unchanged. The complete reference12 used for inline8 has separate report fc43f727acb51dfdfc728793b6aadf2ac5bdf0b7 and corrected delivery a9d3ae8af4ca882c2961aabdfbb198d9297a260e. Rank5 low-precision cases remain explicitly unsupported and are not counted as compatible.

Controls are full inverse derivations of the original public Adam reader/worker/supervisor. Python constructs ordinary Tensor APIs and compares observations; numeric updates execute in HIA. Saved requests retain actual local paths and original identities, not portable execution claims. The binding reader rereads the full113 source package, 64 objects, 65 original tool terminals, exact complete link request, tools and image without rerunning compilation.
