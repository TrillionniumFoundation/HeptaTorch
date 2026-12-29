# Complete original SOURCE19 final-read observation

This bounded records-only observation executed the entire original 2,662-byte final-read block twice. All 24 read sites, 16 original comparison expressions, 587 logical reads (including repeated roles), and 111,441,146 read bytes per round remain. No HIA/model, SOURCE, compiler or native task was executed.

The first sequential round took 7.446172757 seconds wall and 1.005066766 seconds CPU. The following four-thread round took 1.224426510 seconds wall and 1.874396387 seconds CPU. At most four reads/results were pending, and the original parent statements consumed each result in original call order. Complete path, call arity, expected identity, returned identity and original byte comparisons agreed for all 587 entries. The full read record is included.

The entire observation took 24.903032406 seconds wall and 4.046980325 seconds CPU, with 126,048 KiB maximum RSS, under 30 CPU seconds / 2 GiB address space / 60 wall seconds. Expected in-memory values were reloaded from frozen file identities before timing; this is not a replay of the original in-process model state. The sequential-then-parallel order can affect caches, and these numbers confer no SOURCE, cold or native qualification. The original SOURCE V2 timeout remains unchanged.
