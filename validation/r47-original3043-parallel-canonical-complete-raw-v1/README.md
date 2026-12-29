# Complete canonical original3043 raw records

This package preserves the completed canonical run on the getter32 b816 image. Its original qualification is **DIFFERENCES**, with 3,043 observed cases, 1,244 matches, 1,799 mismatches, 1,739 observed errors, 3,792 field differences, and 1,304 value differences. The original run completed its 24 tasks in 484.283489 seconds within the declared 1,200-second, 4-GiB gate. Nothing in this archive changes those results.

Run the portable integrity reader from this package with:

```sh
python3 -I -S -B portable-v1/VERIFY.py
```

The default reader checks the full bytes of 107 delivery files, restores and verifies all 234 original level-9 transport fragments in their original order, verifies the unchanged original reader, and then verifies the complete compressed stream, decoded stream, and every original member. The 46 original members contain 221,480,953 bytes. They include the original aggregate REPORT/OBSERVATIONS/DIFFERENCES, all 24 task REPORTs, complete case classification and readback records, original plan, reference report, comparator, and process/resource records. The three aggregate files and 24 task reports alone total 212,203,819 bytes. All embedded JSON is preserved as original raw bytes, without parsing or reserialization.

The level-9 stream is 10,738,205 bytes with SHA-256 699b060ef7c764d5dfe57100d006020119157fb45803fba8632e1967ae425b0d. Its decoded stream is 221,495,036 bytes with SHA-256 3247a3ea52fdb286b68639cade26f9c607d5f5f7f0776c5607d8ceacffc58554. The original level-1 transport and its 19,063,504-byte stream remain separately pinned in the original records; the portable delivery uses level 9. The complete member manifest and both original transport indices are included.

The 93-MB reference observations, all native images, and large raw Owner/wire files are retained at their complete original pinned paths in the original reports. They are **not embedded** in this package. This is an offline archive of the stated 46 members, not an offline reproduction of every native input or raw wire/Owner artifact.

The initial raw-byte archive producer completed in 15.508194100 seconds. Its level-9 encoding completed in 5.853653769 seconds. The final regrouping and unchanged strict reader completed in 0.539033828 seconds, with exit 0 and complete stdout/stderr. Each archive operation retained the 60-second wall and 2-GiB address-space bounds; these records make no cgroup resource claim. No native process, Torch reference, numerical comparator, or HIA model was rerun by these archive operations.

The final materializer writes a new directory only, requires byte equality at any existing destination, and validates each written file completely. Its four independent output writers preserve input-order results. Grouping changes only transport fragment boundaries and terminal newlines; every original fragment is reconstructed and checked before the original reader runs. The actual child/start/terminal witness, original runner, exact request, full streams, and API observation records are included.

During Git transport, one interrupted tool cell lost only in-memory row mappings. The final checkpoint records only the 107 verified delivery objects. A metadata-only list comparison initially distinguished JSON key order; a complete fieldwise comparison confirmed identical names, byte counts, hashes, and original order for all 234 parts. No raw artifact was changed by either event. A later platform runtime replacement required reconstruction of this small delivery-control metadata from immutable pins; the final actual materializer has a distinct v2 identity. The source and native result are unchanged.
