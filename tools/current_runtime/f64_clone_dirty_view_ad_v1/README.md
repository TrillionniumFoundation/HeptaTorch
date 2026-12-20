# F64 clone-parent views combined with Version-dirty leaf views

This candidate passed a new cold build and **535/535 actual native cases**. The frozen 493 prior cases are the union of C's 371 lifecycle/frontend cases, the 32 dirty-view cases, 18 matmul-view cases, and 72 clone-parent view/matmul cases. A further 42 independently expected interactions combine a dirty leaf view and a normal tracked clone view in add, multiply, and matmul. These 42 cases failed 0/42 on the fixed N parent and passed 42/42 on this candidate with unchanged assertions and expectations.

## Exact scope and source

The parent is N's complete 11,867,580-byte projected source `4a264ffe57512b1ed960bf41d02cb860533e55406af6f2e1f528ee10862427d5` and 13,008,559-byte full aggregate `72eb61974f3faedb46dafff42483b2eb7466944ae5cb5df7c677a7160842faa8`. N is published under `tools/current_runtime/f64_clone_parent_view_v1`.

Eight existing dispatch/inspection functions change by the complete old/new bodies already qualified in the dirty-view increment: `to_view_refresh`, `binary`, `reduce`, `backward_command`, `retained_enable`, `publicinspect_lookup_v1`, `matmul`, and `unifiedhalf2876_previous_command_argument`. One new helper is added. Its whole prior and current bodies and the exact inserted block are preserved.

The helper now explicitly invokes the complete original `f64leafviewad_previous_leaf_valid_v1` predicate before N's expanded `f64permview_source_v1`. Therefore the first lazy rebase remains restricted to the previously admitted dense owning tracked leaf parent. N's ordinary views of nonleaf clone parents retain N's existing behavior. The first rebase still requires an unrecorded flag-1 F64 view, rank at most four, count at most 256, a strictly older Version snapshot, and complete logical-address membership in its base. Independent flag-3 view leaves and unmutated empty-edge arithmetic remain outside this increment.

The new projected source is 11,882,484 bytes / `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`. The full aggregate is 13,023,463 bytes / `7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235`. There are 3,747 projected and 3,951 full functions. Whole-source inversion returns exact N, then exact E and C sources; applying the disjoint dirty increment before the E/N changes produces the same complete source with the declared helper order. All other function bodies and signatures remain unchanged.

The original 31 units and all 14 limits remain intact. External calls total 32,382 out of 32,768. The existing `dtype_backward_admit` body moves unchanged from unit 04 to unit 05, retaining the existing signature limit. The 32 compiler/linker processes use the original 120-second tool and 1,200-second phase limits, four workers, and no object reuse.

## Actual physical validation

The new native image is 13,795,328 bytes / `866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac`. The complete cold build passed. Maximum stack path is 359,344 bytes; required stack including the unchanged reserve is 363,440 bytes under the unchanged 8 MiB limit.

The twelve test groups are 260 frontend/leaf/shape, 52 F64 lifecycle, 16 strided, 9 binary-view, 8 permutation, 22 scan lifecycle, 4 frozen reconstructed F64 controls, 32 dirty-view, 18 matmul-view, 36 clone-view, 36 clone-matmul, and 42 new interactions. Their sum is 535. Overlap between previous qualification matrices is counted once. All source inputs, native bytes, frozen assertions, and both independent expectation matrices remained unchanged during the actual run. The combined report is 15,281 bytes / `6ae4a86b4ed6879b85a7cc0423898584934d31a88e6ca331c6f8f2d148050fb8`.

The 42 new cases use coordinate enumeration for the Jacobians, pre-existing gradients on both owning roots, one- and two-level clone chains, both operand orders, and unobserved dirty views consumed directly by arithmetic. They check retained gradients in each tensor's own coordinates, repeated backward, Saved-version failure, same-frame rollback, and freed-graph refusal where saved values are required. Addition is also checked for valid repeated backward without retained saved state. Native tensor computations run in the HIA image; Python is only the protocol driver and independent expected-value calculator.

No qualification is transferred from the equal or related images used previously. The old pre-reset 371-case process remains unknown, and its original 32-case full custody remains missing. Those historical facts are unchanged by this new run.

The first attempt to start the N baseline supplied a mistyped SHA literal. The input gate rejected it before any tensor session started; the archive wrapper then reported the absent artifact directory. Its full control files and launch disposition remain preserved. A separate v2 invocation used the fixed N report's exact SHA and completed the actual 42-case baseline: 0 passed, 42 rejected with native status 5 or 7. This input-error attempt is never counted as a numerical baseline.

## Reproduction and evidence packaging

`prepare.py` accepts explicit `--basis`, `--delta`, and `--output` arguments. Provide the complete pinned N candidate, including both full source forms, the original parser, manifest, source report, and all 31 units. `source` contains the entire delta, not patches requiring an inferred predecessor. `generate.py`, `composition-report.json`, and the preparer/runner derivations preserve the original reconstruction process and complete inverses.

```sh
python3 -I -S -B prepare.py --basis "$N_SOURCE" --delta source --output "$NEW_SOURCE"
python3 -I -S -B build.py --source "$NEW_SOURCE" --source-report-sha256 "$REPORT_SHA256" --basis "$ORIGINAL_COMPILER_BASIS" --tool-repository "$ORIGINAL_TOOL_REPOSITORY" --output "$NEW_NATIVE" --workers 4
python3 -I -S -B check_interactions.py --repository "$FROZEN_TEST_REPOSITORY" --binary "$NEW_NATIVE/heptatorch" --sha256 "$NATIVE_SHA256" --runtime-source "$NEW_SOURCE/runtime.hepta" --output "$NEW_INTERACTIONS"
```

The frozen interaction checker is 13,299 bytes / `8c91541493d089eaeb57a86898a967f74f87582a2651b17ca89832768daf05fb`. Its independent expectation matrix is 61,995 bytes / `11fabacd7dc07faf242d904fa78839cff3b41dd7c081ce6e010adcddf97f95c4`. The exact original 535-case orchestration and its full command records are also preserved; its paths document the actual original workspace layout and external input dependencies.

The initial source-and-summary publication is now supplemented by all sixteen complete physical stage archives in `evidence/full-originals-v1`. Every encoded transport chunk, compressed container, member population, mode, byte count, and SHA256 is checked by `verify_complete_archives.py --repository <checkout>` without executing native code. The archives include the real 0/42 N baseline, new source admission, new cold build, complete combined 535-case execution, and all twelve per-group executions. Overlapping original members in combined and per-group archives are evidence duplicates, not additional tests. The older source-and-summary status file remains the truthful record of its earlier publication stage. This remains a bounded F64/autograd increment, not qualification of a complete PyTorch rewrite.
