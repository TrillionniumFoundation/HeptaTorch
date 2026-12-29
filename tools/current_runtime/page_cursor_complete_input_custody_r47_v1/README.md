# Complete original SOURCE input custody

All **291** missing logical inputs from the original 556-file static read plan now have exact local byte equivalents on ai395. The complete map retains all 556 original logical paths and their **145,919,585 bytes**. It combines the original 265 available inputs, the five whole-source references recovered in commit `23b585f28aa376aecfbaa94cdf534c4d051b1347`, and the 286 inputs restored here. No source index or original logical path is rewritten.

## Actual fixed-input transport

Desktop job `1a2c1045d5c-49c7-13d0d` read every one of the 286 requested files in full, checked each exact expected identity, verified the whole compressed inverse for every distinct payload, and reread all originals. The 286 logical files total **64,173,381 bytes**, with 255 distinct payload identities. The job exited 0 without timeout under 20 CPU seconds, 30 wall seconds and 512 MiB; actual elapsed time was 8,934,981,113 ns, CPU time 5,330,253,057 ns, and peak RSS 105,852 KiB.

The exact transport remains in both workspaces: 13,527,379 compressed bytes / `2184b89f523452ee52b708c23f721f6c0f9cd7afa4ae7b0bfcaff6e752700d57`, decoding to 17,679,656 bytes / `0936ba79edf183c26191d0f7a4751ebca067b700e3b5dcd4f0e65b22ec6d9a17`. All 35 original transport-part identities are recorded in the report and recovery request.

## Actual restoration

ai395 job `1a2c108f0dc-49c7-13da6` used the existing authenticated `desktop-ts` route with host-key verification enabled. It copied the exact report, inventory and transport, checked the complete 286-file membership and all 255 decoded payloads, then independently created, fsynced and reread all 286 outputs. It exited 0 without timeout under 20 CPU seconds, 60 wall seconds and 512 MiB. Actual restoration used 3,790,813,621 elapsed ns, 795,580,106 CPU ns and 154,600 KiB peak RSS.

Root checked every restored logical identity against the original missing list, all output aliases, the complete original 556-file map, both controllers and requests, and authoritative process records. The complete recovery proof, map and unaltered raw MCP responses are included. The original source-byte payload is retained at the exact paths and identities recorded above; this commit stores the code and complete custody records.

This closes the original input-availability blocker. New control revisions and actual SOURCE outputs are separately tracked inputs. Byte recovery executes no HIA model, compiler or native workload and grants no SOURCE, numerical, full-3043 or full PyTorch qualification.
