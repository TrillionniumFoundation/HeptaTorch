# 自动梯度源码修复与两次新冷构建

[source-review.json](../../tools/current_runtime/typed_autograd217_version_layout_v1/source-review.json)保留根据真实四例＋十二例修改的完整旧／新caller和正逆变换；[caller-peer.json](caller-peer.json)审阅几何写入、Version、Owner与失败事务。其余2043体不变，新源码和旧已执行映像是不同身份。

[cold-helper-review.json](cold-helper-review.json)保留37470字节helper、九件原依赖与原归档资料；[cold-helper-peer.json](cold-helper-peer.json)独立核验完整接口和资源边界。工具来自固定原归档的全3545成员扫描，只有两个匹配完整SHA的工具被写出；新构建不运行旧或新候选ELF，不自举工具链。

[workflow-pair-refinement.json](workflow-pair-refinement.json)保留从hash-only草稿接回原完整artifacts37.check的四处全文变换；最终比较包含117个产物逐字相等与独立inode判定。[workflow-peer.json](workflow-peer.json)审阅最终实际工作流。新AST、冷构建、ELF和数值结论以各自新CI实际结果为准。

原2026运行49397953010整体failure，step18是真实观察差异；2044运行49404769628也在该步失败，后续AD跳过。这两项失败和独立217参考success分别保留；原转置差异正在从固定artifact回收。
