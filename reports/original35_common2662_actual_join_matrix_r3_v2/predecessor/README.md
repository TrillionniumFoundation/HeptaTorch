# 原35组 common2662 实际连接矩阵

固定分母：**35组、16,365 cases**。全35组实际 coordinator join 尚未执行；全项目和默认运行时仍为 **HOLD**。本文件是冻结证据快照，不是替代资格程序。

6组3,193 cases分别完成native与独立pure；current35的35 cases及原4正向/18负向控制完成native整门、附加pure运行中；8组8,947 cases实际运行中；20组4,190 cases尚无本镜像完整记录。

| 序号 | 固定组 | cases | 实际状态 | 共享要求 |
|---:|---|---:|---|---|
| 1 | `bool27` | 27 | 尚无本镜像整门记录 | 固定本组原门 |
| 2 | `original76` | 76 | 尚无本镜像整门记录 | 固定本组原门 |
| 3 | `integral24` | 24 | 尚无本镜像整门记录 | 固定本组原门 |
| 4 | `sum_f32_17` | 17 | 尚无本镜像整门记录 | 固定本组原门 |
| 5 | `current35` | 35 | native 整门完成；pure 运行中 | 固定本组原门 |
| 6 | `base270` | 270 | 实际整组运行中 | 固定本组原门 |
| 7 | `sum32` | 32 | 尚无本镜像整门记录 | 固定本组原门 |
| 8 | `live32` | 32 | 实际整组运行中 | 固定本组原门 |
| 9 | `logical147` | 147 | 尚无本镜像整门记录 | 固定本组原门 |
| 10 | `resource7` | 7 | 尚无本镜像整门记录 | 固定本组原门 |
| 11 | `asstrided16` | 16 | 尚无本镜像整门记录 | 固定本组原门 |
| 12 | `cat4` | 4 | 尚无本镜像整门记录 | 固定本组原门 |
| 13 | `metadata10` | 10 | 尚无本镜像整门记录 | 固定本组原门 |
| 14 | `generator131` | 131 | 尚无本镜像整门记录 | 固定本组原门 |
| 15 | `public_f64_logical192` | 192 | 实际整组运行中 | actual188 |
| 16 | `f64_48` | 48 | 实际整组运行中 | actual188, actual2541, actual405 |
| 17 | `half47` | 47 | 尚无本镜像整门记录 | actual312, actual371, actual1006, actual1196 |
| 18 | `half_logical264` | 264 | 尚无本镜像整门记录 | half_logical_reference |
| 19 | `half_transactions12` | 12 | 尚无本镜像整门记录 | half_logical_reference |
| 20 | `numeric_predicates` | 485 | 尚无本镜像整门记录 | 固定本组原门 |
| 21 | `bf16_copy` | 280 | 尚无本镜像整门记录 | 固定本组原门 |
| 22 | `half_mul` | 312 | 尚无本镜像整门记录 | actual312, actual1006, actual1196 |
| 23 | `half_neg` | 371 | 实际整组运行中 | actual776, actual371 |
| 24 | `half_addsub` | 1006 | 尚无本镜像整门记录 | actual1006, actual1196 |
| 25 | `wide_neg` | 405 | 实际整组运行中 | actual776, actual405 |
| 26 | `half_div` | 1196 | 尚无本镜像整门记录 | actual1196 |
| 27 | `public_f64_arithmetic` | 2541 | 实际整组运行中 | actual2541 |
| 28 | `same_f64_arithmetic` | 5088 | 实际整组运行中 | actual5088 |
| 29 | `typed_relu` | 776 | 本镜像 native + 独立 pure 完成 | actual776 |
| 30 | `signbit` | 97 | 尚无本镜像整门记录 | 固定本组原门 |
| 31 | `typed_index_select` | 866 | 本镜像 native + 独立 pure 完成 | 固定本组原门 |
| 32 | `indexed_f32` | 331 | 本镜像 native + 独立 pure 完成 | 固定本组原门 |
| 33 | `forward_nograd` | 462 | 本镜像 native + 独立 pure 完成 | 固定本组原门 |
| 34 | `join_forward` | 414 | 本镜像 native + 独立 pure 完成 | 固定本组原门 |
| 35 | `spatial_forward` | 344 | 本镜像 native + 独立 pure 完成 | 固定本组原门 |

## 尚未关闭的连接

- mandatory view1124 / 1,175 sessions / 原188参考是额外前置条件，不计入16,365。AD597、rounding/math、额外unary15也不填入原35分母。
- public192与F64现源码绑定同actual188 `ced4dc…`；F64与public2541绑定同actual2541 `93de3f…`。各实际整组仍运行中。
- half_neg、wide_neg与typed_relu必须共享actual776 `3a275f…`；typed776单组已完成，两个消费者运行中。
- 新actual405 `6d3434…`已由root实际生成；F64 v3仍锁旧405参考，保留v3原件并新建v4连接。不可将同188/2541扩大为全部共享关系闭合。
- half47共享312/371/1006/1196；half_mul另消费1006/1196；half_addsub消费1196。剩余8个Half/numeric/BF16组共3,602 cases缺本镜像整门。
- generator131要求current ABI、reordered ABI、entropy tool、stack配套构建，不能由其他主ELF门代替。

## 原件与边界

matrix.json绑定逐组完整native/pure/suite报告SHA-256、字节数、路径及完整controller终态。typed_index_select成功证据来自forward-typed-profile-recovery-v1，旧v2缺失目录只保留在初始观察中。所有PASS属于固定common2662 source/ELF。旧2350/2504/2629 PASS不迁移；历史argv不改写；source-only、RUNNING与native-only不充当全门PASS。

原coordinator固定来源：commit 562b4c4b72b8d92829024265a4a374dd310ebc47，blob7119ac2842a2f632924dd67c658d97e46653f420，tests/qualify_current_runtime.py，120,839 B SHA ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618。其完整原文及全量观察与生成程序随附。
