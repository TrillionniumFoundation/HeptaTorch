# Lossless JSON array sink

This hosted JavaScript reader parses a complete original JSON text while delivering each element of explicitly selected arrays to a synchronous reviewer. It releases its reference to each selected element after the callback and retains the nonselected metadata. This supports complete review of the existing large application reports.

## Interface

Evaluate `reader.js` with `new Function(readerSource)()` to obtain the parser. Supply `arrayPaths`, `maximumInputCharacters`, and `maximumElementCharacters`, then a synchronous callback `(value, context) => { ... }` that returns `undefined`.

Paths use strings for object keys and nonnegative integers for array indices. Between 1 and 64 disjoint paths are required; `[]` selects an array at the root. Every selected path must exist and name an array. The callback receives `array_path`, `index`, `start_character`, `end_character`, and `element_characters`.

All offsets and limits are JavaScript UTF-16 character positions. They are not UTF-8 byte offsets. Both configured numeric bounds are captured before the first callback.

The result contains `value`, `array_sink`, and `stats`. Selected arrays are replaced with `null` in `value`; `array_sink.complete_original_value_materialized` is explicitly false. Callback observations remain provisional until the entire input, end-of-file, and all requested paths have passed. Callers should commit accumulated review results only after the parser returns successfully.

The complete raw input text remains resident. The parser is not an incremental byte-input decoder. No peak-memory measurement or constant-memory claim is made.

## Preserved original parsing behavior

The source is derived from the complete 2,852-byte original lossless JSON parser by 12 exact edits with complete forward and inverse identities. Duplicate keys, invalid grammar, extra trailing input, and depth above 512 remain failures. Unsafe integer and decimal lexemes remain exact. Objects retain a null prototype. Full parse statistics use the unchanged original schema.

## Validation

The complete bounded suite contains 223 checks over valid values, whole raw spans, unsafe numbers, escaped keys, Unicode, typed paths, grammar refusals, selector/callback refusals, and exact character boundaries. `checks.js` is the complete executable suite; `checks.json` contains every input and result.

The actual original94 Native A report was independently received as 25 complete parts: 21,778,787 bytes, SHA-256 `783b1841680cf6a543dd483f8aaf826cff44b9593ee4601abdb827e1e34f350a`. Selecting `["rows"]` reproduced all 94 complete case hashes against the separately preserved pure report. The whole report's 1,080,070 tokens, 1,171 unsafe integer lexemes, maximum depth 7, and all other parsing statistics exactly matched the earlier full materialization.

The largest actual selected element occupies 2,316,539 UTF-16 positions. The reviewer used an explicit 11,332,540-character element cap derived from the complete canonical case identities. These are observations of this fixed original report. The validation did not rerun native code, Torch, or the numerical oracle.

`actual-original94-review.json` contains the complete actual result. `original94-inputs.json`, `read-original-file.js`, `review-original94.js`, and `exact-pretty-json.js` preserve all reproduction inputs, part identities, and complete reviewer source. The canonical writer is qualified only for the fixed original94 case domain.

## Retained correction

An initial callback could mutate the options object and enlarge the element cap for a later element. The fixture `{"cases":[0,"abcdef"]}` with initial element cap 1 originally delivered two elements. The corrected reader captures the initial bounds, delivers the first element, and refuses the second at character 20. Both complete source versions, both derivations, the original passing bounded suite, and the exact two generator edits remain under `history/`.

The history also records an authoring snippet that failed JavaScript parsing before execution. It made no production change.

## Scope

This package is host receipt infrastructure. Its actual94 result establishes complete parser/case identity equivalence for that historical input. New large reports still require their own complete received bytes, exact selectors, independent case checks, and final whole-input admission.
