# Partial root review v4 transfer after executor disconnect

This commit preserves exactly 104 fully verified Git objects from an interrupted 331-file transfer. The complete root-review archive is not recoverable from this partial packet. The remaining 227 exact identities are listed in transfer-manifest.json.

attempted-publication contains the original intended publication files, including the original README, index and manifest. Statements about complete local sealing/restoration in those files describe the actual finished local executions before disconnect. They do not mean that every archive part is present in this commit. The original recover.py will reject the absent parts.

Before disconnection, the complete local archive was sealed and restored successfully: 482 full originals /48,362,815 bytes; compressed15,559,928 bytes with SHA25656ccfab9be778d622ea52adc1d4baed9c8a3a853481f7a0e5448353b06ddae6d. The complete SDK observations of those terminal results are retained in transfer-manifest.json. The primary filesystem subsequently became offline; loss of its files has not been established.

Already integrated complete source packages through main6318307b6723c81891b037899dfb49f1568d1922 remain separately recoverable. No new source qualification, whole-owner invariant, default-runtime promotion, or final35-suite result follows from this partial transfer.
