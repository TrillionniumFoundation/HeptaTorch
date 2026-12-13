# Actual original live32 and Generator native11

Both selected continuations succeeded on the same 1445-function source and native image. The old failed35 record remains unchanged.

| Scope | Actual result |
| --- | --- |
| live32 | 32 cases; 2,132 frames; 32 native sessions and 64 EOFs; 4,264 Owner observations; 17,455 exact binary32 words; 1,137,600 serialized state bytes; 11 original provenance checks |
| Generator native11 | 11 cases; 1,715 frames; 121,611 exact values; 471 RNG state checks; 72 pool-failure rollbacks; 5 native children; 3,430 Owner observations; 98 independent reference processes |
| Report custody | Four complete outer/runner reports and 13,244,813 bytes of complete main reports matched to original H and physical file identities |

Source: `a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08`.
Native: `d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c`.
Cold build: `1e162e9670cac5e1fd228959e5483ae89d49f693f432892602bdc7d2b8b28f78`.

`root-closure.json` binds all original execution evidence. `complete-main-reports.zlib.json` contains both full zlib/base64 streams, their physical identities, and the actual transport index. Decode with a bounded zlib decoder, require exact EOF without trailing data, and verify complete length/SHA-256 before parsing. The main reports expand to 7,459,194 and 5,785,619 bytes. `root-report-checker.py` retains its original local path and exact checks; it validates all recorded Generator frame/Owner results but does not replay underlying trace files or execute native code.

The [actual controllers](../../tools/current_runtime/default_runtime1445_selected_native43_v1/README.md) are separate from the earlier SOURCE repairs. Generator groups 24/59/37 were not rerun. This increment claims neither whole131 nor whole35 PASS nor a complete private allocation-transition ledger. Default800 and acceptance registration remain unchanged: 0/2,590 declarations, 0/688 derivatives, 0/17 system contracts.
