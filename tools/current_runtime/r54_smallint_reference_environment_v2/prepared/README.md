# Exact fresh-environment stdin repair, v2

Root actually ran v1 as job `1a2c630761f-49c7-1fbc5`. It failed after the eleven downloads, before any pip child existed: Python opens `/dev/null` read/write for `subprocess.DEVNULL`, and the original broad mutation audit correctly rejected that operation. The original output and all actual failure receipts remain intact.

The only changed function is `declared_process`: it opens `/dev/null` read-only in the same context manager as the stdout/stderr files and passes that handle as stdin. Every other function, including the entire audit and mutation guard, is byte-for-byte unchanged. The only fixed-data change is the fresh v2 output root. The launch changes only its complete program argument, matching stdin request and unique v2 key; the original resources remain identical.

The cumulative five-step inverse includes all three original source edits unchanged and the two new exact edits. The incremental inverse separately restores the actual failed v1 controller. JSON relations preserve the full old/new request and launch.

Local validation repeats all eleven positives and 59 refusals. A separate actual subprocess regression executes the exact old/new helpers under the exact production audit in isolated local workers. The old helper reproduces the `/dev/null` refusal with zero child launches. The new helper executes both declared local fixture roles, proves EOF on read-only stdin, zero exits and empty stderr, and verifies that a write-open of `/dev/null` is still refused. These are labelled local fixtures: no pip installation, 37-module production smoke, Torch operation or H process was executed by this subagent.

New H root: `/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-environment-v2`. It must not exist. All eleven original official URLs/hashes, actual fresh pip report, complete RECORD and 12,567 immutable-file/mode checks, and whole source/installed-prefix pre/post reads remain in force. No old archive or installation result is relabelled.

Preparation remains 300 CPU seconds / 600-second alarm / 610-second outer / 4 GiB / Nice 19, without a CPU quota. Pip retains 180 seconds; the original stdlib smoke retains 120 seconds. Reference populations and original numerical budgets remain unchanged. `LAUNCH.json` is the precise root-run H request. Both reference requests remain unbound pending the genuine environment result.
