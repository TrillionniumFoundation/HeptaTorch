# C32 packed-half accumulation: actual HIA arithmetic component

The candidate adds a dtype-13 branch to `normalization_cast_add_word_r46_v1`. It widens each of the two binary16 lanes, executes the original integer-HIA binary32 addition, rounds each result with the original binary16 routine, and packs the two lanes back into one word. All other dtype branches remain unchanged. The previous body incorrectly treated the packed C32 word as a binary64 value.

## Actual result

The fixed original 16,098-byte VM executed the complete 22-function arithmetic closure without any new primitive shortcut. All 3,957 finite controls passed, and all five executed fault mutations were detected. The three complete gradient-value arrays from original case 792 matched their fixed reference bytes. This is an arithmetic replay: the reference versions were read but version mutation and Owner lifecycle were not executed.

The child completed in 5.015079231990967 seconds, exit 0, under 60 CPU seconds, a 90-second wall alarm, and a 2-GiB POSIX address-space limit. This package makes no cgroup-memory claim. The model measured 4.571307739999611 seconds wall time and 4.267875858 CPU seconds. The full actual request, process observations, terminal result, and exact child output are retained.

## Scope

This is a bounded arithmetic component, not complete SOURCE, compiler, cold-build, or native qualification. The model uses explicit synthetic VM storage and does not claim a real C32 Owner snapshot. Constructor, assignment, leaf/view validation, public gradient getter, release, version flow, and native behavior remain separate work. The frozen SPEC retains its original pre-execution status; the separate actual report records the later result.

`COMPLETE_PROOF.json.zlib.b64` is the exact complete compressed proof, with one terminal LF in its transport. Its decoded JSON is 719,900 bytes, SHA-256 e08c08cae417f3f81586b4e548eeb2c27ca8065a31830edab59148a1e6903656. Its zlib stream is 108,123 bytes, SHA-256 f14ea37be74d0688ff04a4e287bc1a13a12c87f31bf98c96f25e7292c6e186ed. Raw actual JSON and output bytes were not reserialized; tool response wrappers are separately identified as process observations.
