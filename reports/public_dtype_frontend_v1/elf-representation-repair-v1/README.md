# Public dtype ELF report representation repair

## Actual failure

Run 50490227220, attempt 1, head 51534c0901e48121d7b66133e168fcae704d5f80, job 155791054245 failed in workflow step 28. Step 29 was skipped. The complete original 220,220-byte job log and all three official metadata objects are retained unchanged. The first traceback reaches common.py:278 while comparing the freshly inspected library to the cold producer's saved inspection.

The fixed original ELF reader returns 17 complete fields. Its sections, program_headers and dynamic_tags contain respectively 7, 6 and 6 struct.unpack_from tuple rows. The fixed producer writes those rows through json.dumps; the original Inputs.json reads them through json.loads. A fresh tuple row and a JSON list row compare unequal in Python even when every ordered element agrees. The fixed original object readback already uses canonical JSON for this same boundary.

## Production changes

Only one executable comparison changes: canonical(inspection) == canonical(cold["library"]["inspection"]). The existing canonical function, complete original ELF parser, every field, key, ordered array, source identity, actual-byte read, lifetime assertion, numeric case, refusal, deadline and native budget are retained.

The standalone dtype source contract and its workflow pins bind the new common.py bytes. The Tensor source contract binds all 15 complete dtype files, including the three changed upstream files. It retains 51534c0901e48121d7b66133e168fcae704d5f80 as the historical parent and explicitly records the correction. Tensor .frontend and .tensor-source both check out the same exact github.sha from their workflow execution; no future commit SHA is invented and no historical commit is described as containing new source bytes.

The standalone dtype workflow retains all 32 steps, with one pin-map step changed. The Tensor workflow retains all 52 steps, with only the frontend checkout and two pin-map steps changed. All other complete step bodies, the 15 native steps, Tensor implementation files, fixtures and their original source pins remain identical. The five production files are listed in production-roster.json.

## Complete source verification

derive.js replays seven exact edits and their full coordinate inverses, validates all original source identities, and checks complete contracts, workflow steps and inherited limits. review.js binds the official failed run and full traceback to the fixed source path. Its explicit hosted JavaScript tuple/list model preserves all 17 source-return fields and exercises 192 different-field, missing-key, added-key, array-order and array-length rejections. This model is a source/control proof; it does not execute CPython or inspect a received native ELF.

The source-reviewer's initial step enumeration omitted the original 15 block-style YAML steps. Two premature explanations of their textual layout are retained and corrected in reviewer-failure-history.json; the final parser recognizes both actual forms. An ineffective section-order control initially swapped two equal values and was rejected by its own inequality requirement. Its one-coordinate correction and original failure are retained. No production change was made to accommodate these reviewer mistakes.

## Replay

Read replay.js and replay-inputs.json as complete UTF-8 strings. Construct the exported function with new Function("return (" + program.trim() + ");")(). Call it as await replay(dependencies, readBlob), where readBlob(blob_sha) returns the entire immutable UTF-8 blob. The loader freshly reads all required whole inputs, recomputes both full results, checks them byte for byte, and rereads the five complete production files and all four original official/log objects.

## Qualification boundary

The original actual failure is not reclassified. The artifact's official identity is retained: artifact 17313231563, ZIP 1,476,342,027 bytes, SHA256 80af7ce1e7dc8ed61dbba8e604713b85f8e44ac342c46ab8e1b75638d5df59c9. This task has not received that ZIP, the inner reports or actual ELF bytes. No Python, HIA, native, Torch or workflow was executed by this source repair. A new complete real dtype and Tensor CI run remains necessary; native/source success and global acceptance counts are not transferred.
