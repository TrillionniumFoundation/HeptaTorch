# Original 128-case diagnostic and CPU attribution

This is one completed instrumented diagnostic of the unchanged original fifth batch, case IDs 512 through 639. Full3043 remains a 1200-second timeout with 512 complete partial matches; matching full3043 remains unstarted.

The source index is `9f517e52a81604fb7284a33b7626accece58b1018b37e36ceab34a57b6705b59`; the native image is `b816ee7fe2e66f1ee99fee671d94ef4f89248a4dc445f69e063d5b58a80d036b`. Both were unchanged. The diagnostic completed in 250.844817785 seconds under the original 1200-second / 4-GiB cgroup: 128/128 matches, zero differences, all Owner checks and whole same-image replay. Capture request and response files equal the entire retained original fifth-batch files.

| Phase | Frames | 96/7/2 frames | Child CPU | Query CPU | Query share |
| --- | ---: | ---: | ---: | ---: | ---: |
| Capture, PID 682334 | 91,692 | 60,914 | 95.76 s | 61.25 s | 63.962% |
| Replay, PID 692220 | 91,692 | 60,914 | 93.73 s | 59.99 s | 64.003% |

The independent 24.479682796-second readback checked all 183,384 complete frame packets and classifications, 306,853 event rows, PID/start-time/parent identities, and 1,282 original Owner raw hashes and word-8 bounds. No nested or multiple-frame CPU spans were accepted, and all ticks within each measured first-to-last child interval were assigned to one frame. Resolution is 0.01 second; an individual zero-tick frame is not free. These are protocol-path measurements, not sampled function PCs.

Original Owner capture consumed 12.434566 parent CPU seconds and 13.266867 wall seconds. Explicit base pre/post sampling accounted for 6.233810 parent CPU seconds, logging for 2.171951. These are partial overhead components, not a complete counterfactual overhead estimate. Nested timings must not be added together.

## Exact archive

Four transport parts decode one strict zlib stream containing 95 exact original UTF-8 metadata/control files, 15,164,217 bytes before wrapper encoding. Original JSON strings, including nanosecond integers, remain unmodified. This includes whole numerical and CPU reports, observations, differences, selected inputs, 17 operator originals, 26 frozen controls, and full preflight, prepare and analysis outputs.

Run the default offline reader:

```sh
python3 -I -S -B VERIFY.py
```

Producer and offline reader completed in 0.466502105 and 0.166251083 seconds in separate 600-second / 4-GiB POSIX wrappers. These archive budgets are distinct from the original native cgroup.

The 187,095,001-byte EVENTS.jsonl stream, raw wire containers and raw Owner payloads remain at pinned original host paths. They are not embedded here. The complete index and successful full-host readback are retained; the offline reader explicitly reports that it does not rehash these large files. No numerical/native run was repeated and no full3043 qualification was granted.
