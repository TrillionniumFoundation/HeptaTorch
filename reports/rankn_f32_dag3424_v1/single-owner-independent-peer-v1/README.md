# Independent review of the exact single-Owner repair

Status: **PASS for complete unit and appended-source structural alias equivalence; native qualification remains HOLD.**

The review pins and fully consumes the original 205,173-byte failed unit, the root's exact repair packet, and the complete fixed original source graft. It replays the root's derivation and independently parses all 65 local functions and every block, instruction and edge. The 30-function append is parsed in full as well.

Only `ranknf32dag_run` and `ranknf32dag_execute` change. The other 63 unit bodies and 28 appended bodies are byte-identical. The header, exports, imports, order, returns and effects are preserved. The private exported run signature changes from nine arguments to eight; downstream module signatures must be regenerated from the repaired source.

At the old unique call within this unit, both Owner arguments are the same `run_s`. All ten edges entering the nine paired blocks preserve that alias. No worker instruction produces another resource value. Eliminating the second parameter and rebinding the three operations to the first Owner therefore preserves the original data effects under that exact call. The three operations are `putw`, `ranknf64partial_count` and `getw`. All 2,562 instructions and 659 CFG edges in the complete unit retain their structure; the new unit has no repeated owned/mutable instruction argument or repeated read/mutable edge argument.

The full upstream `args` function rejects repeated values of type 7–9, and mutbuf is type 7. Ordinary instructions invoke this check before call lowering. The old unit has one concrete matching violation; the repaired unit has none. The original first-error helper is preserved. The complete existing capacity, owned/borrowed authoring and bootstrap sources are included for inspection. This review does **not** claim it executed Python authoring, regenerated the compiler binary, observed an internal native error 16, or ran native/HIA execution. The actual exit-2/no-stdout observation was supplied by the root; this peer proves the fixed source rejection predicate.

The repaired unit is 204,930 bytes / f66c882d208ea28211f1c6fb15042020c4355d259bd4d4baa1471fccb04078f6. The appended region is 104,774 bytes / 11286b318914f36112f74a112151bdbf289110634e949e39dd6741ac5bd972fe. Both whole strings pass global and coordinate forward/inverse reconstruction, including full intermediate identities.

The root's complete-source index is bound to the exact reviewed bodies and declares a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94 / 11,231,517 bytes. This peer intentionally did not reread that entire aggregate. The two changed functions belong to the original append, so this repair does not alter the original 3394 replacement records or ABIs. The root's separate 3,422-unchanged-body full-source proof remains its own evidence.

## Replay

Load the full JSON inputs file, identity.js and review.js as UTF-8 strings. In hosted JavaScript:

```js
const { identity } = new Function(identityText)();
const review = new Function("return (" + reviewText + "\n);")();
const result = review(JSON.parse(inputsText).complete_inputs, identity);
const raw = JSON.stringify(result, null, 2) + "\n";
```

Compare the complete returned JSON string against review.json, not a summary. The input file includes all 11 exact sources and their original GitHub locators. No network, filesystem, HIA execution or Python execution occurs inside the reviewer.

Earlier fe13 source-model results retain their original identity. They are not transferred to the repaired source, and no repaired native image is claimed.
