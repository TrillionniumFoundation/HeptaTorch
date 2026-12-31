# Independent complete SGD164 artifact audit

The fixed artifact from run `52870759385`, head
`aa3b79af657194ee4c6b9ab3a0a08a9a3b673dd9`, independently passes the complete
archive, original predicate, native-frame and transcript-replay audit. This is
an audit of the real captured run, not a new execution of the native image.

## Fixed input and complete scope

- Artifact ID: `18291037669`.
- ZIP: 58,913,447 bytes; SHA-256
  `95f21504262e55b302d45400451c74cc236186faaf2e98e3341d90e23d22778a`.
- All 11,787 members, 415,101,391 decoded bytes, were read and checked against
  ZIP CRC32, member sizes and complete SHA-256 values. Unique canonical regular
  member paths and the complete ancestor relation are checked.
- All 1,317 declared result outputs plus the result report and inventory
  themselves were read. The result tree has exactly 1,319 files.
- All 21 frozen original inputs and the complete four-step named-worker source
  inverse were independently verified. Original pure `frames`, `trace_record`,
  `suite`, `frozen_inputs`, `named_readback`, `lifecycle_readback` and named-case
  predicates were executed from their complete pinned source bytes.
- Both exact 14-module client roles, all 110 source/client files, all 64 object
  files and the entire 16,756,736-byte native image were compared to the actual
  recorded identities. The full machine proof was decoded as one bounded zlib
  stream with Adler32/EOF and full decoded-byte SHA verification. This audit did
  not rerun its machine-code decoder, compiler or linker.
- All 1,692 recorded watched-input identities have complete byte witnesses.
  Four controls are not embedded in the ZIP; their full bytes were obtained
  from the exact original Git blobs/fixed head and are included separately.
  They are explicitly distinguished from archive members.

| Original group | Cases | Complete request/response pairs |
|---|---:|---:|
| Named SGD, client14 | 56 | 3,676 |
| Named SGD, canonical-client14 | 56 | 2,818 |
| Lifecycle, client14 | 26 | 1,753 |
| Lifecycle, canonical-client14 | 26 | 1,349 |
| Total | 164 | 9,596 |

## Independent semantic transcript replay

`REPLAY_CLIENT.py` loads the complete unchanged archived clients and unchanged
original case functions. Only the OS transport operations are replaced with a
read-only source of the original recorded bytes. Every generated request must
be byte-for-byte identical to the next archived request, and the original
`NativeSession.exchange`, `request`, `command`, response parser, SGD behavior,
public tensor behavior and graph-owner synchronization execute unchanged.
Every response and frame event must be consumed exactly once; no tail, extra
request or automatic retry is accepted. All 164 cases and 9,596 pairs passed.
Every full case observation matched both the captured case record and its
applicable frozen numerical expectation. Original lifecycle assertions also
rechecked closure exception identity/mode restoration, native values, gradient
ownership, version rollback and the eight-word Storage state through replay.

An additional direct response-stream audit checked all 56 Storage metadata
records (448 unsigned 64-bit words), 28 expected expired-weak refusals with
status 6, four expected atomic update refusals with status 1, and one successful
native object-obligation response in each of 164 distinct recorded processes.
The response population is exactly 9,564 status-zero frames, 28 status-six
frames and four status-one frames. Refusals contain no trial result records.

Twenty independent negative controls reject terminal, executable, envelope,
trailing-byte, truncation, event-order/status, per-frame custody, stderr,
numerical observation and Owner-obligation changes. A changed first application
request also fails the unchanged client replay at the precise generated-request
byte comparison, before any frame completes. Its full chained error is retained.

## Paths, resource observations and limits of the result

The original runner's absolute paths and integral device/inode/time values are
preserved as historical evidence. The verifier uses an explicit closed mapping
to recovered archive bytes. It does not create those historical paths or claim
that the current container has the original inode, process or cgroup. Exactly
one input has only a same-byte archive witness rather than the direct archive
locator; the complete report identifies it. Four further controls use exact
Git witnesses, as described above.

The complete recorded process argv, both stdout/stderr streams, EOF and cgroup
termination records agree. Original 900-second aggregate, 600-second group,
120-second session and 10-second cleanup declarations remain unchanged; the
observed CI envelope is 4 GiB, Nice 19 and no service/ancestor CPU quota. This
inspection verifies historical records and never claims a live measurement.

The local audit hook observed zero process attempts, zero network attempts and
zero writes to archived inputs. There is no new native, machine, full SOURCE,
original32, original276 or complete-optimizer qualification in this audit.

## Reproduction

Download the fixed artifact through the authorized GitHub artifact interface.
Keep the ZIP and extracted large tree in a temporary filesystem. The three
Python files and `SUPPLEMENTAL_CODE_INPUTS.json` plus its four exact sibling
controls form the verifier package.

```sh
python3 -I -S -B ARCHIVE.py \
  --archive /tmp/sgd164.zip \
  --output /tmp/sgd164-audit/extracted
python3 -I -S -B AUDIT.py \
  --archive /tmp/sgd164.zip \
  --extracted /tmp/sgd164-audit/extracted \
  --output /tmp/sgd164-audit/COMPLETE_AUDIT.json
```

Both output locations must be fresh. `ARCHIVE.py` writes the complete member
inventory next to the extraction directory. `AUDIT.py` reads it only after its
full fixed size/SHA matches, rechecks every consumed member and complete ZIP,
and checks all complete member-name ancestors independently. Both scripts use
Python integer parsing; unsigned 64-bit metadata and nanosecond fields are not
round-tripped through JavaScript numbers.

The delivery includes lossless gzip envelopes for the full final audit and ZIP
member inventory. Each envelope carries compressed and decoded pins and must
be decoded as a complete single gzip stream with CRC/ISIZE/EOF and full decoded
SHA verification. The audit's local import/schema/negative-harness development
failures are retained separately. None was a production or native failure, and
none is used as a passing check.
