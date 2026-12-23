# Cumulative HIA leaf self-multiplication and computed seeds

The actual public Make entry passes all **36 supervised phases**. Original leaf self-multiplication improves from **4/16 to 16/16** and computed-gradient seeds from **0/6 to 6/6**, including lifecycle and full native replay.

Run `make native-leaf-selfmul-reproduce` with Python 3.12 and a fresh output directory. [Reproduction instructions](PUBLIC_ENTRY.md), [qualification](QUALIFICATION.json) and [complete Make report](evidence/complete-entry.json) record all products, unchanged prior gates and actual results.

Postchecks verify 3,226 input identities and 194,354 historical raw frames. CI covers 575 repository inputs in 41 patterns. Original failures and signed-zero expectation history remain preserved. The 267-member fresh-entry small-product archive is distinct from complete raw archives retained on the host for separate publication.

Full PyTorch acceptance remains **HOLD** under all seventeen original subsystem gates. Backward-error side effects and transposed-output stride compatibility have separate successors.
