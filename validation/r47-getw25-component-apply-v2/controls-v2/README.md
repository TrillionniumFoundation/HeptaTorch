# getw25 component apply V2

V1 remains a failed 180-second component execution. Its 102 complete candidate files and original empty streams are retained. V2 changes only independent output scheduling and adds progress records. It asserts 110 unique target paths, uses four threads, invokes the unchanged write/fsync/complete-readback function for every file, and joins results in the original group/member order. All original final64, ABI, DAG, 110-member readbacks, full inverses and other predicates run serially after every write completes.

The original runner is byte-for-byte unchanged: 180-second wall timeout, 2 GiB POSIX address-space limit, isolated session and exact three-variable child environment. No cgroup limit is claimed. Progress contains flushed complete-file records plus process user/system CPU and peak RSS; product-file fsync is unchanged. V1 did not separately time write, fsync and readback, so no individual I/O operation is identified as the timeout cause.

Parent ef9b, SPEC, TRANSFORM, original18797 builder, both support units and all14 limits are fixed. Exactly25 aliases,16 imports and27 source files change; the other83 source/client members remain identical. This is component application only: no semantic models, full SOURCE qualification, compiler, linker, native execution or estimated machine savings. V2 has not yet executed.
