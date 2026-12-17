# Bounded complete CI restoration

The streaming restorer reads every original compressed part, every TAR byte, every content object and every materialized file. It restores the existing complete CI packet format while retaining only one decoded part and bounded copy buffers in memory. Duplicate members become independent files. ZIP mode fields remain metadata; this does not infer the original runner's filesystem permissions.

The source was executed with `python3 -I -S -B` on the actual paired2743 packet: all 743 original files and 210,120,581 logical bytes restored under a 128 MiB address-space limit. Peak resident memory was 24,108 KiB; no children, network accesses, Torch imports or foreign source paths were permitted or attempted. The entire original restore report is retained in `reports/completed_ci_stream_restore_v2/`.

Run `python3 -I -S -B restore.py --package PACKET --output NEW_DIRECTORY`. The output must be absent. Successful archive restoration does not qualify a new tensor runtime or complete the PyTorch rewrite.
