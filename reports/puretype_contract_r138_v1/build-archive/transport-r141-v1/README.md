# Retained immutable transport failure

The original 11,328-byte immutable artifact publisher (SHA256 `599a7c7fb7cb911eae141d5bbbe91535a3caeec7e2e8570d7d99cd66f5f49cdc`) was run unchanged for two exact ordinary files: the 89,458,822-byte build archive and its 295,617-byte manifest. It was limited to immutable blob creation/readback, the existing ProfHepta identity (102159240), 1 MiB chunks, reserve 200, and no ref updates.

Job `1a287196447-774e-40ee` reported failure on the first plan POST. The retained official response is HTTP 403, core remaining 0, used 5,589 / limit 5,000, reset epoch 1797564413. The full HTTP metadata and complete process receipt are retained. The helper did not automatically retry POST, change identity, or update a ref; archive parts are not claimed published. Authoritative terminal reconciliation is pending in this publication.

The exact complete archive remains under /data and had already passed complete original CRC/byte/mode readback and both source-owned contract checks. This transport failure does not change that completed qualification. Library checkpoint remains pending; no Library write was attempted.
