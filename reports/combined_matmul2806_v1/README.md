# Combined native HIA runtime: matmul and clone/view gradients

This increment composes the complete 2774-function parent with the F64 low-rank matmul implementation, rank-N F32/F64 matmul, low-rank Half/BFloat16 leaf admission, the empty-root gradient-version correction, and low-rank Half/BFloat16 matmul. The emitted HIA is 9,324,076 bytes, SHA256 5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e. Its 2806-function count is source identity, not a PyTorch API coverage metric.

The whole-parent inverse restores all 2774 original functions exactly. Eight original function bodies change, 2766 remain byte-identical, and 32 functions are added. The complete 207,792-byte delta and all 58 contributor/build source files are in tools/current_runtime/combined_matmul2806_v1. The public rank-N matmul body remains available through the complete retained alias. All seven F64 helpers are unchanged.

Two actual cloud cold builds produce identical complete sets of 54 translation units and 169 products. The ELF SHA256 is 94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac. The reports contain the actual launch requests, process records, normal exit status and both complete output streams. An independent desktop pair reproduced the same source and ELF; original retained160 execution is separately recorded and has no inherited pass result.

## Same-image results

- Original matmul94: all 94 protocol/Owner cases pass, including the four formerly failing requires-grad factories. The unchanged independent integer model verifies 70 forward cases, 408 output values and 1143 contraction steps. A separate join against the actually executed fixed PyTorch reference compares all 14 tensor fields and all 11 provenance checks, complete recorded before/after installation inventories, original process identity and complete reference sources. All 70 forward cases and 408 values match. Eighteen reference shape/dtype exceptions and six unsupported native gradient cases remain explicit.
- Original clone/view100: all 100 native cases and the strict fixed-reference join pass. The join accounts for 7240 reference snapshots, 6700 native frames and 6800 complete Owner endpoints; zero field differences.
- Rank-N matmul52: all 52 protocol/Owner cases pass. The independent replay reads all 629 physical inputs and 1,289,000,256 logical Owner bytes. Its strict fixed-reference join matches all 36 forward cases and 344 output values, preserving ten shape/dtype exceptions, two unsupported gradient cases and four native resource boundaries.

The fixed references are prior actual executions with complete original source, process and custody records re-read by these joins. These joins start no child process and import no Torch. They do not claim a fresh inspection of the private PyTorch installation on this cloud host. Original predecessor failures are retained.

## Remaining scope

General matmul autograd, high-rank Half/BFloat16 forward matmul and complete PyTorch API/derivative/subsystem conformance remain open. The full rewrite gate remains HOLD at 0/2590 complete native declarations, 0/688 complete derivative contracts and 0/17 complete subsystems. Runtime suites establish their stated finite scope only. Complete raw archival and the ordinary unified-build profile are tracked separately; no source-stage test is counted as native execution.
