# 旧工作流的真实依赖与精确路径触发

本次仅给 transpose2026-native、combined2044-native 和 native-extensions 的原路径列表追加三个独立新目录的负匹配；前两者各一个 push 站点，后者保留 push/pull_request 两站点。全部旧正负规则、优先顺序、分支、手动入口、权限、资源、执行正文、失败判断与归档正文逐字不变。

排除范围为 `tools/current_runtime/typed_autograd217_version_layout_v1/**`、`tools/current_runtime/transpose_copy168_bool2044_v1/**` 和 `tests/transpose_copy168_bool2044_v1/**`。完整审阅读取 188 份原 Git 正文，核对旧源管线的 507 项输入／49 个 Python 源、旧扩展的 419 项输入／45 个 projector，以及 1,060 个合并依赖路径。三份工作流的 workspace 归档选择分别为 54、57、4，共 115 项，均不包含排除目录。

`caller2044-version-layout-cold.yml` 保持原样：它的 always 归档会递归读取整个 version_layout 目录，因此确实依赖其中的 boundary12。没有把归档读取说成无依赖。

- [master.json](master.json)、[complete-review.json](complete-review.json) 与 [original-inputs.json](original-inputs.json) 保存全文来源及原 SDK 回复。
- [whole-workflow-inverses.json](whole-workflow-inverses.json) 保存三份完整前后正文与逐字正逆。
- [dependency-proof.json](dependency-proof.json) 说明固定输入、模块装载、限定目录枚举和归档读取。
- [verify-trigger-patch.js](verify-trigger-patch.js)、[static-result.json](static-result.json) 与 [root-review.json](root-review.json) 记录双路实际 V8 检查，ROOT 结果与原 4,069 字节结果相同。
- [next-hia-blocker.json](next-hia-blocker.json) 记录后续多层 view 图遍历的源码阻断，不授予新功能资格。

这些是源码字节与路径路由检查，未执行 Python/YAML 或产品，也没有重跑旧数值用例。工作流自身的修改仍会正常触发一次；已知旧比较失败没有被隐藏或改为 PASS。默认应用、完整合同闭合数和新 Bool 映像所需的实际验收保持原要求。
