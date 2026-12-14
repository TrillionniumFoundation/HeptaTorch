# Half/BF16 AD-view common-runtime integration

This is a source checkpoint of work to port the original rank-N differentiable-view implementation into the exact 1952-function unified runtime. It does not claim runtime qualification or a complete PyTorch replacement.

The unchanged HIA originals are retained under `tools/current_runtime/rankn_adview_common_v1/original1542`. They come from closure commit `2da292ac2fd80706cd7cdf8889141cf3e19b7738`, except the original rank-N query writer imported from unified commit `01b3059ece52b585e7019fda9ac7087bdf027504`. Their Git identities are recorded in `source-provenance.json`.

The unchanged original test gate, physical Owner observers, transport, raw-session replay, and full 48-case Torch reference inputs are retained under `original`. The complete original manifest is pinned and checks all 17 whole files, including the unchanged four AD-view cases 36–39 and the full 48-line historical observation file. No original acceptance predicate has been weakened.

`support.py` maps only command/response opcode words: 163 to 201, 164 to 202, and 165 to 211. It preserves command payloads and the original gate semantics. Actual retained native frame streams must use the new opcode values.

`reference.py` invokes the unchanged original semantic observer for all 48 frozen recipes. It requires the fixed official Torch 2.15.0+cpu reference and compares every complete fresh observation against the original historical output. The original historical launch/custody main is not executed; a fresh complete private-reference custody coordinator must supply current custody.

The integration source was locally composed to 1972 functions and cold-built twice before the transient execution environment was reset. The local build and raw evidence directories were lost during that reset. This checkpoint does not substitute recalled build results for retained evidence. The complete composer and fresh build bindings are being restored separately, followed by fresh native four-case execution and complete raw replay. Numerical backward for these Half/BF16 views and native allocator-failure qualification are outside this bounded port.

Current status: **source checkpoint; native qualification pending fresh execution and retained evidence**.
