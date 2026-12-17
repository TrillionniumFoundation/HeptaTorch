# Registered unified3128 source entry

This directory freezes the complete 501-input source reconstruction used by the original 3128 canonical full cold build. The original process exited 0 and produced source `957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342` and native image `e65ff30adedb248158b15a8d89f07d5ce0e8645befd93fc2c2e7eec170e54e85`.

The 914-file original capture was CRC/SHA/mode verified before the cloud environment went offline. The first Library upload failed before its first file. The complete original process result is retained under `reports/registered3128_entry_r119_v1/`; the original archive remains a pending Library transfer.

The frozen profile and source lock are complete. Publishing the corresponding whole canonical registry entry is a separate integration step; this commit does not change the default runtime profile or claim PyTorch-wide qualification. Direct source reconstruction is `python3 -I -S -B tools/current_runtime/registered3128_v1/compose.py --output NEW_DIRECTORY` from a complete checkout, with original source file modes preserved.
