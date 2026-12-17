# Scoped transaction gateway source model

This check interprets every instruction of the four complete HIA gateway functions using exact BigInt words and bounded byte buffers. It compares their behavior with a separate finite family specification. The 118,477 source checks cover 65,127 frame classifications, 43,200 successful-effect decisions, 4,102 header decisions and 6,048 entry delegation/commit boundaries. All 15 complete requests recovered from original failed run 49964744294 are included without editing their observed or expected status.

Run from a repository checkout with Node.js:

```sh
node tools/scoped_legacy_session_model_v1/check.mjs .
```

The original HIA entry, command and header bodies are explicit external test boundaries here. The check proves no native execution, mathematical tensor result, real process rollback, private PyTorch equivalence or production acceptance. The actual four-cold/120-boundary workflow must still complete. The original failed run remains failed. Public qualification remains **HOLD**.
