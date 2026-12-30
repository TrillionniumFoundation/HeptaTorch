# Actual matching Query v2 materialization

Job `1a2c63c3e6d-49c7-1fe33` finished with durable exit 0 and complete stdout/stderr, without a timeout. All 27 actual written payloads match the complete frozen prepared bytes; all 8 Python syntax checks and the original whole source inverses are retained. The exact actual 17,765-byte binding equals the prepared binding.

The source change is one fixed unit update in Integration and one in Task. The other 20 assets remain byte-identical. The complete 22-asset/592,107-byte population, 26 final reads/1,043,317 bytes, and 231 endpoint rows remain. Root independently replayed the complete 25/11/3 source inverses and all v2 direct edits. The original 15 CPU / 30 alarm / 35 outer / 512 MiB materializer bounds remain.

This materialization prepares the fresh SOURCE v2 unit. It does not execute SOURCE, original semantic models or native code and grants no downstream qualification.
