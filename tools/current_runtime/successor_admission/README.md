# Actual successor build admission

`profile.py` independently reads two real cold builds. Function counts come
from a pinned complete source inverse, and unit counts come from re-executing
the unchanged source partitioner over the actual complete source. Every unit
source, object and ELF is compared in full, with independent file identities,
original process receipts and the unchanged generic build-reader predicates.
No old golden build identity or numerical PASS is assigned to a successor.

The Python API is:

```python
profile, report = admit_pair(
    first_build_directory,
    second_build_directory,
    source_inverse,
    expected_build_sha256=(first_receipt_sha256, second_receipt_sha256),
    bind=optional_physical_input_binder,
)
```

The pinned callback returns `(canonical800_bytes, source_proof)` for the actual
supplied source. Its proof must contain the actual `source_sha256`, exact
`functions`, `whole_actual_to_original800_source_chain_verified=True`, and
`numerical_qualification_transferred=False`. The caller must bind and pin the
callback implementation before loading it. The CLI accepts that implementation
and all three expected digests explicitly.

The reader's source SHA256 is
`6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55`;
its complete 23-input immutable support manifest is
`352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd`.
Both files were recovered with exactly these original hashes after the
execution workspace reset. Previously generated unpublished profiles are not
recreated here. New build directories must receive a new physical admission.
The original35/F64 and full33 observer successors are separate work and have
not received numerical qualification from this reader.
