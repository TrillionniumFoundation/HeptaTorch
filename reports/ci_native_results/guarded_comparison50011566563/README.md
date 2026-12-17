# Guarded2487 complete comparison families: actual success

Run [50011566563](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50011566563), head `52861debdbd4412d932123a5d630310a072df43b`, completed all six jobs successfully: cold, both i64/int32 producers, both complete pure readers and final join.

The original final join reports 5,135 native input cases, 30,810 comparison calls, 166 actual native child processes, 12 allocation failures and 12 same-process recovery results. It binds the full guarded2487 source (7,744,000 bytes, b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304) to the actual native image (9,404,416 bytes, 1dfce5a288206265672b386cc218200220d1dd7a5113fd6e162a461c4b8bad6e).

Both whole family archives were inspected by the actual final join: 87,989 int32 members and 87,977 i64 members. The final archive has 44,801 members, with no missing inputs or selected native files. All eight selected parent/candidate cold copies were compared byte for byte through EOF; the four candidate copies match the qualified image. The final join launched no new native or Torch process.

This directory retains the entire original final job log, all five original JSON record lines without parsing/reformatting, all official metadata and root's independent full readback. Root verified the official artifact identities and complete log/workflow; the multi-gigabyte ZIPs and ELFs were read by the CI readers and archive checker, rather than independently downloaded by root here.

These results qualify this exact guarded2487 comparison image. They do not transfer numerical or application qualification to explicit2492, main2817 or full public PyTorch acceptance.
