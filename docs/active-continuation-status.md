# HIA 全量重写：当前推进状态

本页记录已核验快照 [dc43358a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/dc43358a6a46bd208bd01eb9df7412b29c38b7fa)，开发分支为 `hia/continuation-20261215`。各项实际数值资格由对应镜像、原始测试和完整运行记录确定。

## 固定目标与完整验收

目标仍为 **2,590 个 native 声明、688 个导数声明、17 个完整子系统合同**。[完整验收账本](../compatibility/full-acceptance.json) 为 `HOLD`，`whole_pytorch_rewrite_complete=false`。[完整验证器注册表](../tools/acceptance_contracts.py) 仍为空，完整合同验收为 **0/2,590、0/688、0/17**。

已有 HIA 有限域实现和历史数值回归保留各自资格。新候选的函数数量、源码检查和工作流状态分别记录。[完整合同要求](full-contract-qualification.md) 与 [canonical800 构建说明](current-runtime.md) 保持原有范围。

## 已发布的 HIA 合并候选

[完整源码 roster](../continuation/typed_permute_f64_mean_ad_union_v1/all-physical-roster.json) 将 typed permutation 与 F64 mean AD 合在同一候选中：**4,012 个 core 函数、4,040 个 native definitions、64 个单元、45,408 个调用、31,837 个跨单元调用**。完整逻辑源为 13,364,372 字节，SHA256 为 `412441fae984de865fa50ff3dfa1c28e440b6211ffc46730d5ab88a540fdcda8`。原 32,768 跨单元调用上限保持。

[执行代码和两套原测试入口](../continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/READY-native-code.json) 已发布。[原生工作流](../.github/workflows/hia-typed-permute-f64-mean-ad-union-native-qualification.yml) 在两个 checkout 各编译全部 124 个 Python 文件，运行源码门，再分别从 64 单元构建两份冷镜像。两套原测试共同使用该合并镜像，计划检查 **282 次严格比较、58 项 native controls、34 份空 Owner 证明**；实际原生结果仍待取得。

旧 typed 失败记录定位到 `float16/root-first` 关闭根对象时的 opcode 41/status 9。[完整源码对应关系](../continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/original-root-first-failure-correspondence.json) 记录持有 view 的无 AD leaf 释放路径及合并修复。修复后镜像仍须执行原完整测试。

## 已取得的实际源码结果

| 范围 | 实际结果 | 完整记录 |
| --- | --- | --- |
| 合并 HIA 源码及完整父版本还原 | 实际 CPython SOURCE 检查通过，包含 64 单元和 192 条父版本还原路线 | [SOURCE 报告](../continuation/actual_collector_terminal_recovery_v1/union-source/a46aa5c3e2dd9ea4c60bfed8c5f3b62604637ef7/decoded-report.json) |
| 合并执行链 | 7 个完整 Python 编译、6 个实际模块导入、8 项 controls 全部通过 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/union-pipeline-source/69991f959ba1f541baf70f0c3b25586eef7b3490/root-actual-source-result.json) |
| 公开 mean 包 | 15 个完整程序编译、5 项真实包导入及拒绝检查通过 | [原生发布前的实际 SOURCE 门](../continuation/f64_mean_ad_v1/public-qualification-v1/actual-source-gate/native-publication-receipt.json) |

前两项原始作业的 SOURCE 步骤成功，报告上传因隐藏目录过滤失败。完整报告已从有界终端分片恢复并校验；上传设置在 [917b6066](https://github.com/TrillionniumFoundation/HeptaTorch/commit/917b60661d16e4dd2fb416ed34a42b3205fa243a) 修复。原始整体作业的失败状态保持。

公开 mean 的原生管线已在 [0bc78dac](https://github.com/TrillionniumFoundation/HeptaTorch/commit/0bc78dacd4bbdfdf3d98d4aa300c681b8ebf0db0) 发布，分别使用 Tensor 方法和函数调用，计划执行 300 次严格比较、96 项 controls、4 份空 Owner 证明。公开 11 接口与 mean 向合并 HIA 镜像的统一加载正在实现。

## 私有分配容量修复

两份原始 setup 中成功 Owner 都为 **1,223,312 字节**；输出封装需要 `24 + 64 + Owner`，合计 **1,223,400 字节**。原输出区只有 1,048,576 字节，缺少 **174,824 字节**。

[独立 private-capacity 源码与 CI](../continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/ci-v1/all-physical-roster.json) 已在 [cb432186](https://github.com/TrillionniumFoundation/HeptaTorch/commit/cb43218671edf7a2019cc080233ca19c671797cc) 一起发布。只改变私有构造器 `f6` 的五处容量常量，其他 43 个函数保持；输入和 workspace 仍为 1 MiB，输出为 `16 MiB + 24 + 64`。原数值测试、完整 Owner 判断和分配失败搜索保持。

CI 重新编译构造器，执行 17 个实际边界与重新链接进程，再运行原分配测试。容量缺口已有原始长度记录支持；原 SIGILL 的精确指令，以及修复后的实际边界和分配结果仍需执行证据。

## 当前阻塞项和闭合出口

| 阻塞项 | 已有实现或证据 | 下一闭合条件 |
| --- | --- | --- |
| 同一镜像上的 typed-permute 与 mean | 完整 union、两冷构建、两套原测试及 join 已发布 | 原测试与四份 Runtime admission 实际通过，完整保留比较和进程输出 |
| 公开 mean | 实际 SOURCE 15+5 通过，原生工作流已发布 | 两种公开调用形式的数值结果及独立完整 join 通过 |
| 原 F64 mean 的具体失败差异 | 三个原 child 的本地检查完成；collection 超出原读取上限，旧恢复仍为 FAIL | [定点恢复](../continuation/native_failure_report_recovery_v1/mean-comparison-followup-v1/all-physical-roster.json) 两份原比较，按原 36 个 equal 标记定位差异，保持读取预算 |
| 私有分配输出容量 | 原始 Owner 长度已恢复，HIA 修复及 CI 已发布 | 新编译构造器边界控制、原分配测试和独立读回全部通过 |
| Main54 / Version16 整轮挂起 | 内层有 600 秒监督，原整轮 collector 没有独立截止时间 | 补上 3,600 秒执行、30 秒清理、60 秒封存，准确保留 3/2/2 个真实子进程记录；实际 SOURCE 通过后替换旧作业 |
| 全量 PyTorch | 固定声明和完整子系统合同保持 | 继续实现全部适用 overload、dtype/layout/device、AD、资源和错误语义，并以独立完整验证器闭合账本 |

完成的实现和必要核验随即推送远端。后续问题从完整实际结果定位，修复对应 HIA 或接口，再运行原测试。
