# Default-dtype Adam step state: common3692 -> common3695

This source-only component changes exactly three complete HIA functions and adds three helpers. It extends CPU dense Adam, AdamW and AMSGrad scalar step state to the current runtime default F32/F64 dtype while keeping all parameter update math and the existing positive integral updated-step exponent domain below 2^32 unchanged. It does not extend F64 parameter support or qualify unsupported optimizer modes.

The constructor is the complete existing RMSprop default scalar constructor with only its function name changed. The original F32 step-exponent function is preserved byte for byte under a new name. F64 count loads/stores use the existing exact RMSprop scalar helpers. A state created earlier continues to use its own dtype after ambient default changes. The original single version bump stays in owned_adam_apply.

The 12-file package binds the complete original 353-file common3692 source package from commit c08b1894deec136de868a8d631ffc7cd1bb82dfe at tools/current_runtime/combined_core3692_v6/source-package. The copied original source-lock is not a substitute for those files: compose.py rereads every actual file, checks exact population and 0644 modes, reruns the complete original composer, preserves the whole 691935-byte predecessor proof, reruns every inherited corruption control, and validates all 17 complete source inverses. No native or numerical qualification transfers from that proof.

Before generating any modified source, compose.py reads and pins the complete actual common3692 build source, parses all 3692 functions, and compares the three entire old bodies with the frozen original files. The reconstructed common3692 must then equal that complete actual source byte for byte. Removing the exact helper suffix and reversing all three complete replacements must recover the entire common3692 source. All 3689 other functions, including all MSE, Adagrad and RMSprop functions, remain identical.

Run with the original isolated Python and 1200-second source phase:

    python3 -I -S -B compose.py --parent /absolute/Saved3595/aggregate.hepta --basis-package /absolute/common3692/source-package --actual-parent /absolute/common3692/aggregate.hepta --output /absolute/fresh-output

The exact original strict dense parser, complete call ABI and DAG checker, all-function SSA checks, 16 block argument ceiling and 2047 SSA ceiling are retained. Four new source corruption controls reject missing predecessor, wrong call ABI, duplicate helper and removed default dtype initialization.

Status: SOURCE CANDIDATE. Actual source execution, paired native builds and independent original fixed-Torch public-wire comparison remain separate gates. The existing Adagrad 48-case matrix and original reference are unchanged. Global full rewrite acceptance and the original fourteen-field Owner contract remain open.
