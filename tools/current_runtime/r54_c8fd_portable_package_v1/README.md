# Current R54 portable source and production-entry verification

This directory preserves the actual packaging and isolated-entry verification of [the current 110-file package](../../../runtime/current110_r54/README.md).

The unchanged original loader is 13,138 bytes with SHA-256 `d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c`. The production R54 entry decodes four bounded text parts and delegates to that exact loader. No source member, original build algorithm, native expectation, 64-unit limit or original fourteen-limit contract is changed.

## Actual runs

| Run | Job | Result |
| --- | --- | --- |
| Package all 110 files, restore through original loader and reread every member | 1a2c33c7796-49c7-1940b | PASS |
| Run the new R54 entry in an isolated repository layout and check four invalid inputs | 1a2c341568a-49c7-19477 | PASS |

The first run took 6.49 seconds and 222,100 KiB maximum RSS. Both runs have successful exit codes, no timeout, complete durable output and both stream EOFs. The first has 852 stdout bytes and no stderr. All exact launches, requests and original MCP JSON text are retained; 64-bit request identifiers remain original decimal strings.

The complete 86,900-byte input/restore record contains all 113 initial and final input identities and all 110 restored members. Root independently compared every restored pin with the original c8fd source composition and with all 110 members restored by the isolated production-entry test.

The entry test executes a fresh complete restoration and four genuine rejection cases: a modified archive byte, a missing part, a changed index, and output within the source package. Every rejected case exits unsuccessfully and creates no output directory. The complete command, stdout, stderr and exit code for each case are retained in ENTRY_TEST_REPORT.json.

## Transport

The exact archive contains 33,085,440 deterministic USTAR bytes compressed to 2,585,348 XZ bytes. Its 110 source members contain 32,993,978 bytes. Root read the whole compressed archive through version-pinned binary pages, verified every page and the whole archive, and reconstructed the exact four published base64 parts. Each published part is individually created in Git and read back in full.

The original cold summary binds this source composition to image `a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef`. These two packaging jobs do not run a compiler, native code, source model or SOURCE admission. The current native/cgroup and semantic results retain their separate original records and limits.
