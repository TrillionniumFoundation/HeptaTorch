# 修复后原四例的独立执行入口

原源码c068和映像97fa已在[双冷构建49417399671](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49417399671)成功，新四例执行资格仍以[本次工作流](../../.github/workflows/typed-autograd217-version-layout-native.yml)的实际结果为准。

[gate完整源码](gate-source-review.json)和[独立gate审阅](gate-peer.json)保留8件源码及全8处正逆，7件支持体不变。原Check全类仅首建／重建梯度预期0变1，原118帧／384 Owner／106快照、错误、回滚、公开／私有引用和最终释放均保留。

[reference完整前后](reference-source-review.json)和[独立审阅](reference-peer.json)保留9件全文，7体不变，仅native记录reader的三个绑定常量及比较器reader指纹更新。原98检查点／466快照／7922字段、全部17字段与实际Version逐值比较不变，完整原生record重放也保留94个案例内唯一Owner。

[完整工作流审阅](workflow-source-review.json)保存21,882字节工作流、38输入、两份父workflow及完整复用步骤；[ROOT审阅](root-review.json)标记发布前的实际验证边界。新工作流先执行原生，仍独立采集满足前提的参考；比较失败会保留具体差异，封存上传成功不改变失败结论。AST、native、Torch和比较均未在发布前执行。独立12不会加入原四例分母。
