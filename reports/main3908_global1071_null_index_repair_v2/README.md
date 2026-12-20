# Optional saved-part index format repair

The actual new Global stage0 invocation stopped before its first saved-data read because the stage controller assumed every original had a part-index array. The unchanged original reader explicitly supports null for whole-receipt-only originals. The full original plan contains 399 originals in this format and 672 indexed originals. Both stage0 bridge originals (1001 and 935) use the null form.

The repaired controller preserves the original whole-receipt and byte validation. It registers no part-index permission for an explicit null value and validates every declared indexed entry, length, identity, bound and unique ordinal. Undefined, wrong types, mismatched counts, malformed identities and duplicate entries are refused. No index is fabricated and no original decoder or predicate is relaxed.

The complete controller inverse and profile inverse were verified. The production helper passed 2,869 SOURCE/metadata checks over all 1,071 originals and 301 stages, including ten malformed-input controls. These checks read no original data and are not actual native or Global semantic execution.

The full Root53 failure is preserved in commit22ca25e2b08bbca5a16675f1f924d79871015a8e. Its scope remains failed. Any actual use of this new source requires a different execution identity and a new Root GO and START. The old original global scope remains FAIL_COMPLETE_GLOBAL_RESULT_STORAGE.
