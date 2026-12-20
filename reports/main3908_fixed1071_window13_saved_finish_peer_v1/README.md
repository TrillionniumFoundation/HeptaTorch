# W13 saved-parts continuation: independent SOURCE review

This package reviews the five new files in author Ready 0c133d5f792c5e6bca3e9c829504a217481647df. The production bytes are unchanged. The review is limited to complete source, complete previously saved metadata, and the pending entry with live tools and state replaced by throwing sentinels.

## Result and scope

The independent review completed 1,932 checks. Its remote fresh replay performed 53 complete reads, representing 50 unique immutable objects and 6,204,702 read bytes, and completed 55 replay checks. The entire 391,917-byte independent result matched exactly. The separately saved 40,829-byte pending observation also matched exactly.

The pending call had 30 source reads and 228 context checks. It made zero actual tool calls, state reads, state writes, Plan.admit calls, raw-part reads, stream decodes, or START publications. No actual continuation was run. The original CollectionJoin was read but not called.

## Preserved original outcome

The original W13 execution g16:203 remains FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED. Original CREATE ordinal 637 remains UNKNOWN. The original request, complete response, wanted receipt text, and one historical readonly404 are bound in full to publication 7041008370e05475f330ed3e0e62220f6f0e0df7. The old W13 failed guard and older W10 guard are preserved.

The unknown original receipt c9524ed3a622ea546ef6f0f1388fa8bdac17e171 was neither fetched nor created. Its wanted text was inspected only inside the already frozen original invocation capture.

## Exact completion boundary

The plan independently yields 108 saved part indexes (1037 through 1144), five earlier metadata indexes (1032 through 1036), and 70 already complete whole receipts (843 through 912). The new continuation permits only files 913 through 933, using the 24 previously stored raw intervals 1120 through 1143. Those files total 2,294,537 bytes and include five empty files: 919, 923, 926, 929, 932. Original outgoing index 1144 is unchanged.

The complete original Window.finalizeFile is reused: every ordered interval, canonical base64 roundtrip, raw SHA, streaming whole SHA and EOF must still pass. All twelve original source pins and every original budget remain exact. Original CollectionJoin keeps every original required-field and population predicate. The new receipt adds one complete continuation-provenance member after the exact original receipt text prefix; every original field remains unchanged.

The new execution requires a separate published GO, complete durable START, new namespace, a runtime-local closure guard, and the explicitly scoped IO claim. It does not invoke the old receiver or executor. Publication excludes the old unknown identity. The existing strict IO stops on an unknown new CREATE after a readonly probe, preserves the complete failure response, and does not retry.

## Error and history boundaries

The author’s two original SOURCE failures and complete three edits are included as immutable inputs and checked forward, reverse, and second-forward. The author’s sixteen NON_NATIVE controls and 62 assertions were read and associated without rerunning them.

The peer’s first reviewer incorrectly assumed GitHub step numbers 1 through 10. The actual complete producer has [1,2,3,4,5,6,7,8,16,17], with optional failure step 7 skipped. The complete failed review, full reviewer before/after, and one exact correction are retained. No production source changed.

A prior interrupted pure pending observation lost its runtime before a result was frozen. That outcome remains UNKNOWN. The later pending observation is recorded as a distinct new reversible SOURCE observation, not a reconstruction of the lost return.

## Reproduction

Read replay-input.json and replay.js by their complete immutable pins. Evaluate the single function expression and call:

```javascript
await replayWindow13SavedFinishIndependent(
  replayInput,
  readSHA,       // receives a Git blob SHA string and returns its entire raw UTF-8 body
  captureFresh  // receives (label, completeRaw); preserve before comparison
);
```

The reader may access only the exact SOURCE/metadata allowlist in the fixed input. The replayer reserves read slots and raw dictionary keys before awaits. It captures the complete generated pending observation and complete review result before comparing them. Compare the complete fresh envelope using JSON.stringify(value, null, 2) plus a final newline.

This package supplies no actual GO or START and grants no byte-reception, global collection, native, application, or numerical qualification. Root remains the sole ref publisher.
