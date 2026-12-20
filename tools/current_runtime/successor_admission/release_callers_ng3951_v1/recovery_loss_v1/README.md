# Release caller records after executor reset

The executor reset removed the working and archive directories before this new caller packet was published. This packet retains 17 exact original SDK records from V8, including successful and failed checks. Report hashes and actual exit codes remain useful execution evidence; they do not replace lost full reports, archive payloads or physical input ledgers.

New reconstruction and replay will use separate identities. This unreferenced commit changes no branch or tag. Global owner induction and Source33 remain HOLD.
