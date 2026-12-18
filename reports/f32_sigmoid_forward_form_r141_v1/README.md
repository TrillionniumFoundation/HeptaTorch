# F32 sigmoid forward form: complete source and paired cold build

The negative-input path previously evaluated exp(x)/(1+exp(x)). The fixed CPU reference evaluates 1/(1+exp(-x)); the two expressions can round differently in binary32. The HIA producer now uses the latter expression with the original F32 primitives and NaN branch.

Only sigmoidf changes on the R140 VJP-corrected parent. All other 3334 whole functions, including Saved lifetime, Owner handling, dispatch and the corrected VJP, are preserved. The complete original function, inverse, official CPU source, source checker and call checker are included in the producer.

Actual job 1a287003e70-774e-4019 completed with exit 0 and complete 1545-byte stdout plus empty stderr. Both cold builds independently compiled 29 units. Their complete 94-file product maps are identical, including the final 12349440-byte image d1b59f6274d511bc001c89a9a16a8baad5977d0e885e753046bf8ef706c96e78. The final 10930446-byte source is e309f30c727a6ac6a98862e6b6390f94ff9dd38a8d0c0ead5a731a048cafe50a.

This commit records source and actual cold-build evidence. It does not transfer the R140 numerical result to this image. The frozen sixteen-case numerical observation is a separate actual job, and the previously observed legacy after-free ABI and Owner differences remain open. The default manifest and global accepted counts are unchanged.
