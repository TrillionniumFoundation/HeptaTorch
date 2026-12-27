# Exact CDE to 822e source recovery

This CLI reconstructs the frozen 822e source and both original CDE clients from published, immutable inputs. It feeds a new CI execution; it does not confer a new compiler, native, SOURCE, or full PyTorch qualification.

```sh
python3 -I -S -B /absolute/checkout/tools/current_runtime/recover_cde822e_source_r47_v1/RECOVER_SOURCE82.py --repository /absolute/checkout --output /absolute/fresh-output
```

Optionally append `--parent-assembly /absolute/CDE-output/candidate` to reuse an exact existing CDE assembly. The command still verifies all 211 parent package members and every source/client byte. The output directory must be fresh.

Required checkout inputs are the complete `tools/current_runtime/owned_none_offset_accumulator_updates_r47_v1` package and its published recursive parents, all 56 files in `docs/recovery/r47-CDE822e-source-and-original3918-v1`, and these two exact donor files: `tools/current_runtime/f64_normalization_retained_row_r47_v1/source/TRANSFORM.py` (48,893 bytes, SHA256 e2068f2cff7c77e8b3634df0ee1b1cc513acb6083ba6ac686ef0e289256bcc47) and `INDEPENDENT_VERIFIER.py` (7,165 bytes, SHA256 282e30e9713535e5f5fff2209cd3d0baf9c2227031e7e1de5645e7f96dcca1d0). A complete checkout avoids omitting recursive dependencies in sparse checkout.

Output: `candidate/source82`, `candidate/client14` (matching), `candidate/canonical-client14`, `RESTORED_SOURCE_INDEX.json`, `COMPLETE_SOURCE_PROOF.json`, the original full inverse in a lossless zlib stream, `REPORT.json`, and the executed controller. Source/client bytes must match original index d047e02bc6ac52d20f2fb6a17aea3f2e6a9d5b6be7e98bedca4f1e68ac6886cc.

The CLI replays the complete transform and independent verifier, three negative controls, original builder checks for all 64 units and 14 limits, ABI/call/DAG equality, and whole-function/source double inverses. It must reproduce the original 33,910,742-byte inverse SHA256 59cf482c40534d43d8c1c08af33d152ce7d8c3e62a699267b1910c4d96b7fc52. Other 63 owners and all 28 clients remain byte-identical.

The CI owner restores the exact compiler/linker separately using the published `tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/restore_tools.py` and runs a fresh original 64+1 build. This source CLI does not substitute for that build. Original absolute paths in indices are historical identities; reconstruction reads the checkout or explicit parent assembly.

At preparation, this CLI has not run because the H tunnel and local executor are unavailable. Its full Git blob was read back and verified. New CI must preserve its actual result, including failures. The prior original3918 collector terminal remains unread, and 24 base3043 raw artifacts remain missing. The original 822e build record is pinned but its full body is not in the 56-file relay. None of those items is closed by this command. It never updates refs or the default profile.
