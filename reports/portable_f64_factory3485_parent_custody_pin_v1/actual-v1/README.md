# Parent6107 custody pin adaptation: actual finite source results

The producer differs from fixed `028f45a1abc691d1b98f9dd5fccb745049dce984` only in its single complete `BASIS` declaration: the original 10024-byte custody source is replaced by the fixed 6107-byte parent custody source. Every complete producer function remains identical. The original `read`, `pin`, and `same` functions are identical in both custody bases.

The actual source preparation, custody derivation, and unchanged original finite controls each exited 0 under CPython 3.12.16, with both output streams fully collected, no timeout, and empty stderr. Elapsed seconds were 0.28485850599827245, 0.16194699100014986, and 1.1880333190056263 respectively. The finite control report contains all 33 accepted read cases, 29 rejected read cases, and 4 rejected source mutations.

The resulting producer is 5657 bytes, SHA256 `01a1233f83ffe4b1f6214c6c6f99fedae0d7adb25c0faf9547d135ba5439d6a9`. Its actual derived custody source is 6173 bytes, SHA256 `d3ff56122591244a89c4e0e6d7c0e06858fba209087d38eb7d6da891a96cb98c`.

The complete original control report is 310849 bytes, SHA256 `24cb64998fcd8317563f11f3b8127a1bc009fddff1aac2659d12e74718450b72`. Its retained gzip is 6872 bytes, SHA256 `c40af4072b6bf0203c9c3d500ffcef77bde6273115e5b0d31173c91ecb152c8f`. The preserver verified the full gzip CRC and EOF, absence of trailing data, and equality to every original report byte. All surviving regular fixture bytes, source outputs, inverse proofs, requests, terminals, and stdout/stderr streams are retained. The symlink fixture's target and original physical identity are recorded in `index.json`; the archive does not recreate a Git symlink.

The normal-result equivalence claim is limited to the original fixed ordinary JSON dictionaries and deterministic successful hash implementation. It does not claim arbitrary custom mapping behavior, monkeypatched hashing, or identical resource-exception timing. No full binding, source33, native execution, or Torch numerical execution occurred in this work, and the existing eight-file optimized reader was not changed. The separate independent source review did not rerun these controls.
