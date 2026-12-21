# Original AD597 recovery: complete historical evidence and exact derived inputs

This package recovers historical SOURCE and two complete historical Torch JSON reports. It does not run HIA, native code, Python or Torch, and does not qualify the current Exp3908 image.

## Complete recovered evidence

The original 47-member producer SOURCE gzip is preserved and verified, together with all five nested SOURCE bundles. The separately authorized old-evidence scope binds all 29 TAR parts, every TAR header/member, the complete manifest, padding and EOF. Only the two selected XZ reports were expanded:

* AD597-actual-reference-suite.json: 1,459,217 bytes, SHA256 e90a90867567d6e0a29136fcdd79883c884489c100f7174d745b04dd3ef211b6.
* AD597-actual-reference.json: 22,502,680 bytes, SHA256 f300e92e6c3f5e090d34ac87a83b8e677aec99895d797d4c4c9d27b38fe20fcf.

The suite and reference are stored as 2 and 26 exact UTF-8 fragments, each at most 900,000 bytes. Their logical aggregate Git identities are descriptions only: the aggregates were not created. Read the receipt and its part pins; do not GET the aggregate identity. The 616,180,721-byte historical native report was not expanded.

The reference report contains all 597 original case specifications, 777 forward operations, 1,791 backwards, 59,968 input elements, 1,791 leaf-gradient observations and 2,331 retained-gradient observations. Its 216,851 unsafe integer tokens are preserved exactly. The tensor observation binary files named by the report have not been recovered. A historical PASS field therefore remains historical evidence, not a complete locally recovered raw-reference inventory or current numerical admission.

## XZ implementation and original notices

The decoder source is the complete original Kiwix kiwix-js tree at commit 03fa84d404eff02a0b64ebc68819ff6db0f70e52, https://github.com/kiwix/kiwix-js. The upstream provenance records all 14 original paths, Git blobs, byte counts and SHA256 values. The complete repository GPLv3 license and original C/header copyright and public-domain notices are included unchanged. The factory makes only three recorded host bindings: two import.meta.url substitutions and the final module export. Both whole forward and inverse texts are preserved. No decoder algorithm was changed.

The new strict outer reader independently validates XZ header/index/footer CRCs, CRC64 flags, complete canonical variable-length integers, filter/dictionary bounds, block/index sizes and padding, and single-stream EOF. The original compiled decoder verifies the data CRC64 and stream completion. Limits remain the original 80 MiB heap, at most 64 MiB dictionary, 1 MiB output chunks, 4,096 calls, and exactly the selected compressed/raw identities. Ten explicit synthetic cases exercise the relevant CRC, EOF and bound refusals. No WebAssembly, shell, filesystem, network decoder, native invocation or dynamic original report code is used.

## Exact derived population

The original historical population object was 4,685,651 bytes / SHA256 0465dbd76b18ffdf5daa22afcf86d937a4b6951931e8b6f355dadb703601d2f3. Its exact outer wrapper and the seven missing historical reference-producer files have not been recovered. A 372-byte length difference from a compact bare case array is only a measured difference; no missing bytes were guessed or recovered from a hash.

The new derived input is explicitly named heptatorch.current3908.original597-extracted-cases.v1. It has 7,900,152 bytes / SHA256 9545c5b2b582a8238e364786ea4abeea17b5f98bbb1ae46b6d173059688beb7d and is stored in nine fragments. Each of the 597 spec texts is copied verbatim from the actual original report, preserving whitespace, every original field, uint64 input and seed lexemes, and order. Only the documented prefix, separators and suffix are new. The complete mapping records both source and destination byte/character ranges and every span identity. The original extraction verified the whole inverse using the unchanged original complement. This is not the old 0465 population file.

The bounded follow-up verifier reads all 26 reference fragments once, retains at most one current reference fragment plus one selected span, checks the literal spec field boundaries and compares every complete span against the derived input. It verifies the entire 7.9 MB derived logical identity, original field sets, all seed/input words, all group/rank counts and every unsafe token. Its 7,914 checks passed; no XZ decoding occurs. The earlier complete JSON parsing and whole-reference SHA check remain separately bound evidence, not a claim that this bounded pass recalculated a whole-reference SHA from a streaming hash.

## Replay entry points

The immutable ready.json gives the exact replayer and fixed-input pins. Read every requested pin in full and verify Git SHA1 plus bytes/SHA256. A reader callback accepts the complete pin object and returns its raw UTF-8 string.

    const replay = new Function(replayerRaw + ";return replayOriginal597Recovery;")();
    const result = await replay(fixedInput, readWhole, phase);

Run separate source47, tar, upstream, suite and reference phases sequentially, freezing each result and releasing large transient data before the next. Their five complete author results are included. The optional xz-suite and xz-reference phases explicitly re-decode the saved selected evidence; they are not required for ordinary saved-byte readback and were not repeated by the author.

For the preferred bounded case review:

    const review = new Function(boundedSource + ";return reviewOriginal597BoundedSpans;")();
    const result = await review(boundedInput, readWhole);

The original whole cases replay in g40:147 was interrupted by runtime replacement. Its outcome remains UNKNOWN. A separately recorded exact expected-result lookup returned explicit 404; that expected raw was never promoted to an observed result and no CREATE retry occurred. Use the new bounded review result for the subsequent SOURCE verification; do not relabel the interrupted invocation.

## Boundaries and next production work

This report-only publication changes no production file or ref. The current 64-object Exp3908 collector will be a separately reviewed successor with the unchanged AD597 engine/comparator, exact complete recovered specs, a newly derived collector against the fixed real private Torch provenance, complete Owner/frame replay, and current A/B image admission. Missing historical source bodies and missing historical tensor binary files must remain explicit. No historical image, old failed scope, old scalar sample population, or status string grants current numerical acceptance.
