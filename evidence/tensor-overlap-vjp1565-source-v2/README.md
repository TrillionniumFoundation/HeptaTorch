# Overlap VJP1565：完整 SOURCE v2

本目录保存该候选的完整静态审阅和可复算输入。它仍是待运行自身 SOURCE、冷编译、48 项参考/原生比较及独立回放的候选，不能计为完整 PyTorch 声明通过。

## 完整源码

- [包内源码](../../tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v2/README.md)：231 份逐字沿用原件，加 30 份明确给出的文件，共 261 份；合同覆盖除合同自身以外的 260 份。
- [外置构建支持](../../tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v2_support/)：9 份完整原件，保持与包内 261 份分离。
- [完整审阅输入](review/)：23 份全文，包括原父 SOURCE 的 H、报告、清单，当前 payload/config/intent、静态 SSA 检查器和完整四 C 请求生成器。

原后端的 16 个 block 参数上限保持不变。当前修订拒绝旧 17 参数结构；ROOT 已执行完整源码包校验和 18 个选定函数体的 SSA 静态检查，并复现完整原结果。原始失败、完整逆变换以及父源码绑定均保留。静态验证不等于 Python 执行、机器码编译或数值资格。

## 已完成的核验

[root-static-review.json](root-static-review.json) 与 [runtime-peer-review.json](runtime-peer-review.json) 分别记录 ROOT 和独立审阅。原 231 份 copy 输入对应 210 个不同 Git 对象：207 个已完整读取，另外 3 个最初独立对象缺失，现从原主机的原路径按同一版本完整读回并恢复原 Git 身份；[完整恢复记录](parent-copy-complete-recovery.json) 保留最初 404、全部原读取结果和逐字节身份。

[四 C 决定](exact-four-C-decision.json) 仅覆盖 4 个精确输入文件、58 个原数据块和 4 个提交。SOURCE 请求必须与 complete intent 中固定身份一致；本提交不宣称 SOURCE 已执行，也不借用父 1555/1524 的运行结果作为自身通过。

## 尚待完成

自身 SOURCE、30 对象冷构建、固定 48 项参考/原生对照、独立纯回放和完整上游合同验收。计划的 36 个数值案例及 12 个实现域拒绝仍是计划数量。默认 800 函数应用不变；完整声明、导数、系统资格仍为 0/2590、0/688、0/17。
