# Prepared 3811 portable reproduction source

This source checkpoint preserves the full wrapper written before the Primary execution environment reset. It is prepared source, not an executed qualification. No portable build or regression job had been launched at that reset.

`reproduce.py` and `archive_reader.py` were recovered verbatim from V8. `candidate.json` was reconstructed from the preserved deterministic configuration and will be checked against its previously observed byte/hash pin. `basis-process.py` is the complete unchanged original process supervisor.

`historical-prepare-before-primary-reset.py` is preserved historical preparation code; its absolute paths record the interrupted work and are not the portable entry point. The former beta27 subset archive was not read back before the reset, so its bytes are not claimed recovered here. Its complete original source and frozen reference are already preserved by the separately committed beta27 evidence and can be resealed.

Repository dependencies, the optional beta27 subset, source lock, guide, Make fragment, and a fresh actual portable validation will be completed in a subsequent commit. All original 14/35 and full PyTorch rewrite gates remain HOLD.
