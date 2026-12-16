# Transport the six existing HIA2506 evidence ZIPs

This transport reads only the six existing artifacts in
[`artifact-transport-requests-v1.json`](artifact-transport-requests-v1.json).
It does not run a numerical gate, execute artifact contents, change an original
artifact, or add runtime qualification. The original ZIP bytes are preserved;
the ZIP is neither extracted to a tree nor repacked.

| Request | Pinned original ZIP bytes | Raw parts at 96 MiB maximum |
| --- | ---: | ---: |
| `core` | 670,108,594 | 7 |
| `layout1692` | 686,256,858 | 7 |
| `chain1032` | 625,218,479 | 7 |
| `direct2088` | 667,918,035 | 7 |
| `layout112` | 559,410,739 | 6 |
| `version60` | 557,978,717 | 6 |

The helper checks the artifact ID, name, source workflow run, source head,
byte count, full SHA-256 digest and unexpired state against the frozen request.
It uses the [official artifact REST endpoints](https://docs.github.com/en/rest/actions/artifacts)
with API version `2026-03-10`. Only `api.github.com` receives the built-in Actions
token. The download API's explicit 302 is handled separately: its short-lived
HTTPS target is opened with a new request/opener containing no Authorization
header. Neither the token nor the signed redirect URL is written to output.
HTTP failures retain sanitized status information and the fetched metadata.

After downloading, every ZIP member is completely read and its CRC and size
checked. The raw ZIP is split into consecutive parts of at most 100,663,296
bytes. Every part is then read again, independently hashed and included in a
complete concatenated SHA-256 calculation that must recover the original ZIP
identity. The original ZIP is also hashed again after splitting.

Every `parts/part-NN/` directory contains `source.part-NN.bin` and an identical
complete `transport-manifest.json`. That manifest includes the original
artifact identity, all ZIP member CRC observations, every part's index, offset,
size and SHA-256, the successful complete reassembly, and the exact request-file
and helper identities. It distinguishes the source run from the transport run.

The dedicated workflow has six independent matrix jobs, `actions: read` and
`contents: read`, and the same pinned checkout/upload actions as the qualified
workflows. Up to eight conditional upload steps publish one raw part each with
compression disabled. A following check requires every needed remote artifact
ID and digest. A separate small receipt artifact preserves metadata, the
transport report, complete manifest, upload identities and offline fixture
report even if a transport step fails. The large original ZIP is never uploaded
again as a single transport artifact.

## Local offline check

```sh
python3 -I -S -B tools/ci/artifact_transport_v1.py \
  --self-test --output /tmp/hepta-artifact-transport-fixture
```

Use a fresh output path. This small deterministic 5,036-byte ZIP includes an
empty member, binary data and a member with a colon in its name. The fixture
uses five 1,024-byte-or-smaller parts, verifies each complete manifest and the
full byte-stream reconstruction, and rejects expired metadata, a changed ZIP
member and a changed copied part. The network opener is disabled throughout.
Live downloads require the selected GitHub Actions repository and its built-in
token; local validation makes no network request or large download.

For independent recovery, compare the complete manifests from every downloaded
part, check each raw part's declared size and SHA-256, then concatenate parts by
their numeric index. The resulting byte count and SHA-256 must equal the source
ZIP in the original request. Feed that unchanged ZIP to the separate
[`read_composed2506_artifact_v1.py`](read_composed2506_artifact_v1.py) reader for
the original ZIP/PAX evidence checks. Transport success alone is not numerical
qualification.
