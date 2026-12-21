# Complete saved public-reader records

After `verify.py --output /absolute/new-directory`, run:

```sh
python3 -I -S -B tools/current_runtime/whole_function_capacity_evidence_v1/verify_recorded_replay.py --recovery /absolute/new-directory/recovery --output /absolute/new-record-review --restore-all
```

This restores all 5,752 files from the first successful complete public-reader execution (570,771,081 logical bytes), including its complete ledgers, control payloads, raw subprocess streams and duplicate restored inputs. Repeated content references the pinned base corpus; all 33 new payloads are embedded in 15 transport parts. Every logical file retains its recorded bytes and mode and receives a fresh physical identity. Omitting `--restore-all` checks every content reference and payload without duplicating the full saved replay tree. This verifies saved-record custody; it executes no native workload, Torch oracle or compiler and grants no Source33, original35, strict-pair or default qualification.
