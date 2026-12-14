# Complete physical verification of restoration19f9f

The original restoration job `1a275511c82-10ced-19f9f` succeeded with exit code0. ROOT independently executed the complete 31,062-byte checker against all 47 immutable input bodies and reproduced the exact 3,803-byte result. [ROOT closure](ROOT-closure.json), [full review master](complete-review-master.json), and [input manifest](input-manifest.json) identify every original input.

The checker reconstructs the full 11,372,440-byte current census from the original23 transport parts and compares it with the entire original census and official wheel member index. All12,388 original files are unchanged, all179 missing files totaling667,696,580 bytes have matching payload identities, and all770 directories retain their identities. Only size and timestamps on the21 direct insertion parents may change. The complete installed population is12,567 files totaling751,277,549 bytes.

Every one of the179 original intent records and179 original publication receipts is read in full and independently reconstructed. The stage and destination inode relationship matches the original atomic no-replace publication. The90 prior failed-reference files,24 fixed inputs,two original archives and separate real-file execution controller are preserved. Raw large integer timestamps are parsed without rounding.

The original4 SSH255 read errors,one generic multi-file read error and an unreturned read-only batch with UNKNOWN outcome remain recorded. No missing historical response is inferred from a later successful read. The old18f4b and19e6f jobs retain historically UNKNOWN and future-fenced status.

This closes the original restoration's physical evidence. It does not run PyTorch,HIA native code,SOURCE or a cold build. Future numerical execution uses a fresh exact request with current input checks; no prior failed or unknown request is replayed and no numerical qualification is transferred.
