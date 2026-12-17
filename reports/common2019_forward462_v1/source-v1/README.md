# Current2019: complete original forward/backward 462 source admission

This checkpoint preserves the complete original `forward_nograd` group from
`3bc597535a2ae28accddfaa514e4490d0933196a`. Its actual scope includes matmul,
softmax and log-softmax forward **and backward**: 462 original cases, 465 native
sessions, 243 autograd cases, 37 protocol controls, three successful and twelve
failed FE transactions, three real allocation recoveries, and thirty mapping
captures. The original group explicitly includes two native capacity refusals;
these remain visible as unsupported resource cases.

## Executing source and exact adaptations

The executable remains current2019 (2019 functions / 37 units):
source SHA256 `0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6`,
ELF `babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c`,
build manifest `1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae`.

The runner's two admission edits restore the complete executing source to the
exact original 800-function ancestor before reapplying every historical profile
predicate. The original main, qualify, reference, cases and Observer bodies are
unchanged. Two negative packet operands use reserved opcode 65535 in place of
125, which is now assigned. Expected error 4, every original check/require AST,
and the complete rollback predicates are unchanged. The earlier bounded native
opcode observation and original failed probe are preserved in preparation input.

Nine selected matmul/backward/record bodies are byte-identical to the original.
Three selected softmax forward/record bodies actually changed. The complete call
closure also records the two softmax backward bodies and other reachable changes:
144 original reachable functions, 219 current reachable functions, fifteen changed
original bodies and seventy-five newly reachable bodies. No old reachable body
disappears. Full hashes are in `source-proof.json`, and the three selected forward
diffs are retained. Historical qualifier metadata about unchanged backward
functions refers to its restored source ancestry; it does not establish equality
of current softmax backward code. Fresh complete numerical and physical execution
is required.

Source preparation H `1a27aea0877-10ced-1e368` completed with exit 0, all 966 stdout
bytes and zero stderr bytes. Its complete 508-file source census is preserved,
including the 502 unchanged parent files and the three build inputs.
Whole-file forward/inverse transformations and all original control predicates
were checked. The first core probe failed because it assumed every selected body
was unchanged; its original code, terminal failure and full streams are retained.

## Independent reference and execution

The original installed-wheel snapshot preparer completed as H
`1a27af74431-10ced-1e3de`: 12,567 independently copied single-link files,
751,277,549 bytes, every original wheel member and mode verified. The fixed wheel
and original eleven strict oracle checks are unchanged.

The full execution driver was launched as H `1a27afc9734-10ced-1e413`. At this
source checkpoint its numerical result is still pending. It retains the original
300-second reference budget and 1,800-second native coordinator budget, replays
the whole original physical qualifier, and checks all 17,482 private reference
files, 12,567 copied installed files, 117 build artifacts and full source ancestry
before and after execution. Native reports and all raw Owner/frame observations
must qualify before this group is counted.

Future read-only reference consumers use LOCK_SH on the same existing lock
inode. All writes target private per-run output directories outside the frozen
prefix; installation writers require LOCK_EX. The original supervisor's
PATH/LANG/LC_ALL child environment is preserved. Per-run Torch cache isolation
is not asserted. Lock inode, mode, links and timestamps are checked unchanged.

This source checkpoint adds zero qualified original35 groups or cases and closes
zero complete PyTorch contracts. Full target denominators remain 2590 declaration
contracts, 688 derivative contracts and 17 subsystems. The production default
test entry points and canonical HIA source are unchanged.
