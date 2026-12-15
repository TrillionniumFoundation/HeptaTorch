# narrow_copy60002：独立官方参考CI入口

这次提交接入官方参考捕获入口。**尚未取得本次官方运行或原生比较结果。**
原60002 HIA、原72×2 native和共同2303资格继续分别记录。

## 已完成的检查

原六份CI生产叶完整读取；当前工作分支另外缺少三份固定main原始依赖：
layout_extensions_v1/oracle.py、rankn_expand_v1/reference.py和
strict_private_reference_v1/dependencies.py。本提交加入其全部原字节，没有更改现有同名文件。
原24运行输入中18份与当前分支逐项一致，六份为三新运行模块及三缺失依赖；
合约和workflow另在实际before／after中物理绑定。

原七本地＋六仓库参考源和lock共14份保持不变；ROOT真正执行原6035字节检查器，
结果payload逐字复现。原24输入／19 AST／11 shell／15步骤、canonical source-before和
14份实际staging均已有0终态。全部11份本地原件58726字节已解码并完整核SHA；
合成归档fixture及此前非canonical拒绝不算Torch结果。

[完整review](complete-review.json)、[原checker](original-checker.js)、
[ROOT实际结果](root-static-result.json)、[当前树绑定](root-input-tree-binding.json)和
[统一审阅](root-review.json)保存完整来源。原六叶manifest不改写成九叶；
三额外依赖另由[root-dependency-census](root-dependency-census.json)及最终Git提交列明。

## 实际运行要求

入口复用完整官方wheel安装、依赖锁、独立Python复制和完整12567成员前后核验。
原14参考源精确staging后，由原900秒supervisor执行72配方×两释放顺序。
计划144生命周期／1152快照／19584原字段；捕获真实异常和部分观察，禁止改写Version、Bool、
步长或对象身份。after直接调用原compare_reference.reference的全部来源及三流判定。
仅捕获参考可成功，不代表native比较成功。之后须原strict comparer与对应映像全部原件比较。

完整归档、显式紧凑归档和terminal三个artifact均保存真实ID／digest，末门要求全部实际成功。
原完整安装与wheel保留在full归档；compact列明所有被省略项。

## 触发范围

ROOT全文读取当前73个workflow并实际解析全部74份YAML。当前提交除新参考入口外，
三新增共享依赖会自然触发combined2044-native、native-extensions、transpose2026-native和
typed-autograd217-version-layout-native四个既有工作流。它们是新commit的独立运行；
未改任何已有触发规则。[完整触发记录](root-trigger-review.json)列出全部路径匹配。
public283恢复、f64 unknown-v2和default270均不匹配本次路径，旧UNKNOWN保持未重放。

[生产说明](../../tools/ci/narrow_copy60002_reference_v1/README.md)和
[工作流](../../.github/workflows/narrow-copy60002-reference.yml)包含实际运行步骤。
默认800／15与完整0／2590、0／688、0／17保持。
