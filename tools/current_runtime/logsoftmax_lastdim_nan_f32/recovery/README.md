# Complete dual-branch source and native recovery

The archive contains full union/candidate/primary/secondary/common/intermediate aggregates, every projection dependency, the prior complete Softmax distribution, original and combined reference streams, actual native source/object/image/raw outputs, old preparation failures and pinned HIA compiler/linker.

Restore to a fresh absolute destination:

    python3 -I -S -B restore.py --output /absolute/new/recovered

The manifest, complete compressed/tar bytes, every unique regular relative member, file size, mode and SHA-256 are verified before writing. Restored bytes and modes are checked again. Optimized Python is refused.

Verify all entire source branch inverses and replay both original 702-frame native streams:

    python3 -I -S -B replay_archive.py --root /absolute/new/recovered --manifest manifest.json --output /absolute/new/replay

Perform actual compilation, linking and execution of both images with the original /home absent:

    python3 -I -S -B run_isolated.py --workspace /absolute/new/recovered/workspace --output /absolute/new/isolated

The isolation launcher requires Linux x86-64, bwrap with unprivileged namespace support and system Python under /usr. It exposes /usr, system libraries, minimal /proc and /dev, an empty /home, read-only explicit capsule workspace and fresh writable output. It compiles both complete production dependency closures, links both images, and executes 690 actual official cases plus 12 inherited non-last-axis controls per image. The rebuilt image identities must equal the original images. No Torch installation, numerical Python library, original home path, network or old full-runtime lock is required.

Roundtrip, raw replay and isolated native rebuild receipts here are actual completed executions. Replaying the union parent's preserved 210 failures reproduces evidence; its official baseline remains 480/690. The candidate matches all690 official frames and all12 inherited output controls.

This gate is restricted to the declared forward kernels and references. It grants no full-runtime, public owner protocol, autograd or source800 qualification. Original acquisition scripts retain provenance paths; fresh official Torch reference acquisition remains a separate pinned-installation task.
