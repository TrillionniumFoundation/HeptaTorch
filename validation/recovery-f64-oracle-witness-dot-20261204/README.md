# F64 strided rounding: preserve the first mismatch

The [original #132 job](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/47402621995/job/145284765336)
failed at zero-based fixture 4, trunc, with a logical-word assertion. The
[original #134 job](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/47404174989/job/145290207191)
passed that fixture. The two archives contain byte-identical child source,
ELFs and installation reports, and all 117 request/response pairs in the
failed archive are exact prefixes of the passing archive. The successful
PyTorch oracle matches all 24 of the failed run's native output words. The
failed run's own expected words were not written before its assertion.

Use the original workflow artifacts, not regenerated inputs:

```sh
python validation/recovery-f64-oracle-witness-dot-20261204/compare_originals.py FAILED.zip PASSED.zip
```

| ZIP | Artifact |
| --- | ---: |
| `FAILED.zip` | 15879615808 |
| `PASSED.zip` | 15880310149 |

The updated rounding observer writes exact PyTorch input, logical and
physical output bytes, case identity and bounded CPU profile **before**
the native assertion. The existing execution archive retains these
files on both outcomes. It neither changes HIA nor normalizes NaNs,
auto-selects a profile or waives any checks. A passing run on one host
does not repair another host's mismatch.
