# Rank-N half/BFloat16 constructor entry

The frozen 41fa native source already accepts dtype 5/6 in
`u1524_rankn_leaf_state_valid`, and its complete geometry validation handles ranks
through 64. Both public clients still reject these dtypes in the high-rank
`literal_commands` entry before sending any native request.

This package changes that one guard in each client from `(0, 4)` to
`(0, 4, 5, 6)`. Complete input membership and file identities are verified. The
two complete client inverses are checked, and all 82 HIA-source-package files
and the other 26 client files remain byte-identical. Each supported request
continues to use the original native import plus native leaf-enable commands;
Python performs no tensor arithmetic or gradient calculation.

```
python3 -I -S -B apply.py --base-assembly BASE --base-index INDEX --output FRESH
python3 -I -S -B probe_native.py --client FRESH/candidate/client14 \
  --native IMAGE --native-sha256 SHA256 --output FRESH_PROBE
```

The native probe executes exact-byte constructors and no-grad F32/F64 casts for
F16/BF16 at ranks 1, 5, 6 and 64, with nonempty and empty tensors. It retains
native transport traces, input identities, each failure and cleanup errors.
Run it separately against the matching and canonical client. These independent
16-case construction populations (with 32 no-grad casts each) are not the original 196-case cast/autograd
population. The latter includes retained graphs, views, gradient accumulation,
mutation and complex/float8 targets, which require their own native work.

This package initially records a client transformation only. A passing source
transformation does not establish native constructor or autograd compatibility.

Actual execution of the exact `4966179e` image now confirms that both clients
pass 4/16 cases before and after this client-only change. All twelve high-rank
constructors still fail: Python `TypeError` before, native status 7 after.
`OBSERVED_BASELINE.json` preserves those results and the original report
identities. The coupled HIA dispatcher fix is developed separately in
`../highrank_half_leaf_source_r47_v1`; this client-only transform must not be
reported as completed high-rank support.
