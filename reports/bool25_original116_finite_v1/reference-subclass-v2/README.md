# Bool116 reference exception-category correction

The first complete Bool116 attempt remains FAIL at check 37,372. The complete 116 original members (3,981,850 bytes) and the original host, inner result, and publication records are preserved in commit e646fdac981dc1fcb3728d02c60b5cb2d46e5e45.

The complete original reference report records an F32 bitwise-not exception whose concrete class name is NotImplementedError and whose original is_RuntimeError field is true. Its complete five Tensor before/after objects are equal. The unchanged original torch_case.py catches RuntimeError, records type(error).__name__ and isinstance(error, RuntimeError), and its original comparison accepts that category. The new hosted reader had incorrectly added an exact class-name equality that the original comparator does not require.

This correction changes one expression in reference.js: the concrete class name must be a nonempty string, while is_RuntimeError must remain true. The message, complete before/after objects, unchanged flag, native-status policy, every other reference predicate, original fixtures, numerical expectations, and original reports remain unchanged. loader-inputs.json changes only the exact reference.js blob/length/SHA binding.

The complete before/after source and loader images, coordinate inverse and global inverse, full original reference report, complete original source, original failure, and original captured source identity are included in the diagnosis input and edit evidence. Forty-nine source/data checks and eleven isolated predicate controls were run. A fresh replay reread all four complete input blobs and reproduced the entire 24,958-byte diagnosis result byte for byte. These controls do not run the full corrected semantic reader.

The first failure is not reclassified. No ZIP or archived application was rerun. No Python, HIA, native program, or Torch was executed. The corrected full semantic pass remains pending root review and explicit authorization, and must use the 116 already preserved original member blobs. Four independent CPython compilation associations, outer observer custody, private wheel/environment inputs, and the other previously declared full-qualification boundaries remain open.

Replay entry: replayBool116SubclassCorrection(replayInputs, {fetchBlob}).
fetchBlob must return the complete UTF-8 body for an immutable Git blob.
