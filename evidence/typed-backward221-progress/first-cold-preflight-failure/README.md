# First 221 cold build: complete preserved preflight failure

The real H job `1a27892e15b-10ced-1ca10` exited 1. The original process supervisor captured both complete child streams and a clean process-tree termination. The builder failed during its source inventory because the parent sparse checkout did not contain the fixed `tests/native_extensions_v3/cold_pair.py`. No compiler was invoked and no runtime qualification is claimed.

The follow-up attempt copies the original fixed dependency bytes into the independent 221 directory and uses that directory as `--repository`. It does not modify the shared parent checkout or any HIA or test predicate. Its output and process directory are new. The files in this directory preserve the first failure verbatim, including authoritative H state, complete empty outer streams, the child's full stderr, and its complete original exit receipt.
