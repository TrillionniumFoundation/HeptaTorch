# R47：canonical 客户端原生图接口

本次将现有原生 graph ABI 2 接入 canonical Python 客户端。修改限于 `_native.py` 的 query 7 编码和 `_tensor.py` 的图节点、父边、保存元数据、租约生命周期传递。图信息由原生句柄查询返回。

## 实际结果

固定使用原3043项计划中的1、19、199、217四项；数值、原参考、比较器及Owner判据保持。

| 同一原生镜像上的客户端 | 匹配 | 图字段差异 | 帧数 | 完整Owner读取 | 实际退出码 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原canonical | 0/4 | 16 | 657 | 42 | 1 |
| 新canonical | 4/4 | 0 | 5211 | 42 | 0 |

四项在两个客户端的24次backward调用全部成功，所有非图观察完全相同。新帧来自实际图租约与父边查询。82个HIA源文件、14个matching客户端文件、原生镜像、数值Tensor方法和旧图解码器均保持原字节。原生镜像为 `67fbc61f60760e61e645a94c62ca04c8f41aa2c5795f26c205755f788fa9649a`，大小16,756,736字节。

## 可重建交付

源码包位于 [canonical_owned_graph_abi_r47_v1](../tools/current_runtime/canonical_owned_graph_abi_r47_v1/README.md)：97文件、4,134,548字节，tree `c421658f75f3644b3950e854c9db2ff347eb399a`。已逐字回读全部97个远端blob，重算四棵Git tree，核对manifest和lock。包包含278条逻辑记录、250个唯一内容，以及原始请求、响应、四项完整观察和84次完整Owner捕获。

从仓库根目录运行：

```sh
python3 -I -S -B tools/current_runtime/canonical_owned_graph_abi_r47_v1/materialize.py --output build/canonical-owned-graph-abi-r47
```

该原始默认命令已在300秒／2GiB限制下实际退出0，标准输出1863字节、标准错误0字节；原始请求无stdin。它重建父包和两文件增量，验证完整正逆、63个编码检查、原64编译单元图及14项限制，并完整读取已记录运行。此命令的职责是源码与记录核验。新GitHub工作流按相同300秒／2GiB边界执行，并保存完整输出；其远端运行结果单独跟踪。

完整资料：[发布说明JSON](r47-canonical-owned-graph-abi.json)、[实际默认CLI](r47-canonical-owned-graph-abi-cli.json)、[97文件交付与回读清单](r47-canonical-owned-graph-abi-package.json)。原canonical失败和首版收集器的tuple/JSON表示失败均保留；后者仅修正完整序列化对象比较。

## 尚未取得的资格

新canonical客户端的全3043项尚未执行；高维matching AccumulateGrad导出是独立修复。完整SOURCE、全PyTorch兼容、长会话与默认提升继续开放。本次四项结果只属于上述源与镜像组合。
