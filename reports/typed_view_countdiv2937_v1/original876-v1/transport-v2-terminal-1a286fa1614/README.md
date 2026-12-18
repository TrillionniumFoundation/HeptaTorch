# Original archive transport attempt, failed terminal retained

The original job `1a286fa1614-774e-3fc6` reached exit 1, with complete 9,371-byte stdout, empty stderr, and both EOFs. The retained original report records 29 complete 1 MiB Git blobs, each whole-read back, before the thirtieth POST returned a nonzero process status. The exact API response underlying that POST has not yet been collected, so this checkpoint does not infer its cause.

The fixed archive remains 43,399,895 bytes with SHA256 `fad68c799c48ef532bc18c6cb52328b1e6d32d1a8ca1ed4ee68cbf55e736612f`. The original report says the envelope did not change, no branch ref changed, no Library file was created, and no Torch/native task was repeated. The complete original stdout retains the partial ledger. This is a failed partial transport, not a completed archive preservation result. No retry was started while collecting this terminal.
