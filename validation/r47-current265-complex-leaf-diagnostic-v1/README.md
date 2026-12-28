# Current-image complex leaf diagnostic

Both unchanged clients ran the same eight domains: complex64/complex128, shapes [6]/[1,1,2,3], and requires_grad false/true. All 16 initial metadata reads passed. All eight tracked casts to float32 returned NativeError 5; all eight untracked casts succeeded. The original report contains each observation, complete 28-file client binding, the c6d8 SOURCE index, native26509ccc identity, both complete process terminals and final input rechecks.

This diagnostic used its own 90-second wall / 60-second CPU / 4-GiB POSIX bound and completed in 1.5168273439921904 seconds. It is separate from the unchanged 3043-case, 1200-second / 4-GiB acceptance gate. No post-fix execution or whole-PyTorch qualification is claimed. Original terminal and audit records are retained unchanged.
