# Current reduction regression repair

The original Module regression expected `MSELoss(reduction="sum")` to fail,
which predates the current implementation. On main `d84dc453`, the unmodified
runner passed 15 of 16 cases; the one failure was that obsolete refusal after
its forward and backward numerical checks had already passed.

The corrected runner requires native sum and elementwise MSE values, and checks
the sum derivative. It also snapshots every client Python module, including
functional dispatch. The same unchanged HIA image passes all 16 Module cases
(336 protocol frames), plus all 25 existing plain-SGD cases (676 frames).

`records.tar.gz` contains the complete original baseline, corrected Module and
SGD captures, including requests, responses, terminal records and selected
source copies. It is 194,283 bytes with SHA256
`13a0ecb1372c8560cd6a6def5127cc6997ad36c4d937d8e0e2d1c28a69c1d2e1`.
The adjacent JSON files expose the three reports for convenient inspection.

This repairs a regression expectation and source accounting. It adds no kernel
and changes no full-contract acceptance result.

Reproduce against the explicit joint image:

```sh
python3 -I -S -B tests/native_python_nn_v1/run.py \
  --binary /absolute/path/to/heptatorch \
  --sha256 aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f \
  --output build/current-module-regression
```
