# R47：低阶 Permute 保存参数的 HIA 实现与实际验证

本次实现了 **F32 kind48、rank0–4 的原始 permutation 轴参数保存与读取**。完整源码包在 [lowrank_permute_saved_metadata_r47_v1](../tools/current_runtime/lowrank_permute_saved_metadata_r47_v1/README.md)，机器可读的实际作业、镜像与结果见 [r47-lowrank-permute-saved-metadata.json](r47-lowrank-permute-saved-metadata.json)。

## 代码变化

HIA 仅修改 `native_f32_owned_graph_query_r46_v1` 一个完整函数：新增只读 action5，验证持有的 Node lease、原生记录和原始/规范化轴的一致性后，返回原始轴参数。负轴保持参考语义，例如 -1 返回 uint64 的 18446744073709551615。共增加 11 个基本块、137 条指令、12 次外部调用；其他 4,441 个函数及公共 ABI 保持。

匹配客户端仅有三个片段变化：请求传递原始 `dims`，保留原有规范化轴校验；新增原生保存参数读取适配器；暴露 `PermuteBackward0._saved_dims`。客户端不计算张量数值。另一套完整客户端和其他 27 个模块保持原字节。

## 实际结果

| 验证 | 实际结果 | 资格范围 |
| --- | --- | --- |
| 原 64 次编译 + 一次链接 | 全部 exit 0，完整输出，零 stderr | 新镜像冷构建 |
| 原 14 项构建限制 | 全部保持；镜像 16,728,064 字节 | 原 16 MiB 限制内，剩余 49,152 字节 |
| 与父镜像对象比较 | 仅 scan3920v1_27 改变，其他 63 个相同 | 整体行为仍由新镜像实测 |
| 原 3,043 项完整比较 | 110 匹配、2,933 差异、5,562 字段差异；实际 exit 1 | 相对父版本 99 项新增 11 项，无回退 |
| 独立保存参数 58 项 | 19 匹配、39 差异、105 字段差异；实际 exit 1 | 原始 58 项全部保留 |
| 独立原生 action5 查询 | 27/27 匹配 | rank0/1/2 的 9 个案例，各在 backward 前、后、删除 output 后查询 |
| 发布包声明 CLI | 实际 exit 0；完整 82 源、两套各 14 客户端重建与逆验 | 源码还原及已记录冷构建元数据；不执行新数值运行 |

3,043 项新增完整匹配案例为 **4、7、10、22、25、28、2182、2185、2188、2774、2775**。原 24 批、每批最多 128 项、全部 48 个子进程及 9,707 字节比较尾部保持。读取了 198,038 帧和 12,783 次 Owner 记录；未过滤失败项或扩大原预算。

独立 58 项中，低阶 Permute 的 9 项全部匹配，显式 AsStrided offset 与大空张量的 10 项全部匹配。39 项剩余差异为 **高阶 Permute 9 项、Transpose 22 项、AsStrided omitted/None 8 项**。27 次查询直接经过原生协议，未复用 Python 元数据缓存，9 个输出均实际删除。完整 2,063 帧逐字重放一致，230 次 Owner 读取后仅描述符页保留。该检查与原 3,043 项分别记账。

镜像 SHA-256：`380aacfbe2082456de28d0a60d65a5f870c5f2a9185a4b19fbce3ec45dfaedd3`。

## 还原与证据

```sh
python3 -I -S -B tools/current_runtime/lowrank_permute_saved_metadata_r47_v1/materialize.py --output /tmp/heptatorch-lowrank-permute
```

要求父包 `owned_cast_graph_saved_metadata_r47_v1` 同时存在；所有 46 个父包文件均逐字绑定。新包共 37 文件、1,844,870 字节，包含完整前后 HIA 函数、客户端片段与全文件哈希、原 65 份构建记录、实际 cold 和 3043 原始作业文件及前置失败。大型逐案轨迹仍由原工作区的完整文件索引绑定，未宣称全部嵌入此源码包。

原前置 source-envelope 失败、双 JSON stdout 控制解析失败、工具 RPC 超时及精确作业对账均保留原状态。保存参数读取收集器曾错误假定一个查询区间只有一帧，修正为 action5 后的两个 action2 后完成全读取，未重跑原生测试。

## 继续实施的 blocker

高阶 kind44 必须实际保存原始轴及其生命周期；Transpose 需要保留原始维度而非仅规范化值；AsStrided 需要区分省略/None 与显式 offset。已有 cast backward、更多 dtype 梯度准入和完整长路径资格仍开放。容量分支和其他有限行为资格各自绑定其确切镜像，不能转移给本镜像。

默认运行时未提升为本候选。全量 SOURCE、全部 PyTorch 合同及最终系统集成继续开放；本次有限案例通过数不表示完整重写已经闭合。
