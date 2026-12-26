# Saved whole-terminal storage adapter

This standalone adapter changes only the physical carrier of an already saved terminal. It never requests logs, calls a reader, runs a workflow or writes Git refs.

Load the fixed strict JSON codec d71afe, then:
```js
const create = Function(programRaw + ';return createSavedWholeTerminalStorageAdapter')();
const adapter = create(H, exactCodec);
const saved = await adapter.adapt(IO, {
  capture_pin: originalWholeFileCapturePin,
  expected_spec: exactRegisteredSixFieldSpec,
  publication: {
    source_capture_path_state: 'UNPUBLISHED_SOURCE_CAPTURE',
    expected_current_capture: null
  }
}, notify);
```

For an already published original capture, use PUBLISHED_SOURCE_CAPTURE and its complete original pin as expected_current_capture. The adapter writes immutable blobs only. Root must apply the returned same-path replacement plan using a fresh path lease. For unpublished capture payloads, remove the original capture.json item from that pending payload, preserve its exact bytes through the separate alias, and use the derived capture for the required path. Never publish two different identities for the same path.

The original capture is retained under storage-adaptation-v1/original-capture.whole-file.json with exactly the original blob/bytes/SHA-256. The original complete-terminal.txt remains unchanged. Every terminal part is at most 400000 UTF-8 bytes and ends at a codepoint boundary. A complete manifest preserves the original terminal identity and offsets.

The adapter edits only the JSON token for the top-level terminal member. Every other original character, integer lexeme, failure field and availability field remains unchanged. The fixed strict JSON codec verifies the entire original and derived captures. The full inverse and all nonterminal strict values are checked. Complete before/after capture text and the terminal replacement are saved as separate provenance, physically split if needed.

Each successful IO.put is immediately reported through the required onSeal callback and then read back completely. The derived capture is the final payload item. No reader invocation follows automatically. Runtime reset or publication interruption does not authorize a second log GET or reader invocation.

The finite source check ran 78 assertions, including empty strings, 400000-byte boundaries, 2/3/4-byte characters, surrogate-pair boundaries, unpaired-surrogate rejection, strict duplicate JSON rejection, I64 lexeme preservation, distinct aliases and explicit publication modes. These are pure storage tests, not SOURCE/native success fixtures. The asynchronous adapter and all actual readers remain uncalled by the author.

The archived check source corrects a reporting-only counter from five plan calls to four successful plan examples. Its assertion code is unchanged; the exact executed source is preserved separately. The adapter source was unchanged during the finite check.
