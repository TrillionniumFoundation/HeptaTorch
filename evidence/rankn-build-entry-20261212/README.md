# Rank-N build entry verification

The unified entry now exposes explicit shape_views1498, indexing1511 and
f32_binary1525 profiles. The default remains integrated1409.

The actual source gate passes all ten profiles and 106 dispatcher paths. Nine
route mutations, three frozen-profile alterations and the three existing CLI
refusals are rejected. The separate actual F32 unified cold build compiles all
29 objects and reproduces source d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593
and ELF eb641af04e5249e0816d5ff6fca2f3558613e0ff8864ba0b414e3b307386413d.

The JSON reports and complete cold-build stdout/stderr are retained here. This
small report set does not contain the full cold-build byte archive. The
separate finite-runtime qualification supplies its own complete raw archive
and numeric results; source admission does not transfer those qualifications.

```sh
python3 -I -S -B tests/rankn_current/check_profiles.py --output /tmp/rankn-profiles
```

The complete PyTorch rewrite, original35 and AD qualifications remain open.
