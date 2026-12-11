# 共同 HIA 候选 1217

本层把六项独立修复组合到同一份 HIA 源码，SHA256 为 `00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084`。父源码是最终视图／Saved 1177 的 `9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36`。共 1,217 个内部 HIA 函数，改变 13 个父函数、添加 40 个函数，其余 1,164 个父函数保持完整原字节。

## 组合内容

RReLU 先创建不带梯度的私有 noise，再创建输出，保留严格 Saved 前驱代次检查。incoming cache 在共享旧 Storage 时先准备独立 Storage／Version，再替换保留缓存，按原 bind/drop 路径释放旧引用。Expm1 与 Rsqrt 保留各自完整数值和布局内核；三个共同钩子显式合并 graph 82 与 83，三个 Rsqrt dispatcher alias 保存已经包含 Expm1 的完整前驱函数。Softmin 仍通过实际 Neg 与 Softmax 数值图执行，其 Saved result 别名共享原私有 SoftmaxBackward，并保持原梯度路由、保留梯度和释放语义。

已经实际运行的 `composer.py` 完整字节没有变化。生产投影器额外调用六个独立生产投影器，逐一检查完整构造及逆向，再核共同来源的六层完整字节逆像、所有调用边与原全局 SSA。固定来源见 `components.json` 和 `composition-inputs.json`。旧配置的资格状态文本保留原生成时内容，当前资格只以实际任务报告与终态为准。

## 已完成的共同源码模型

`source-models.json` 固定四份实际报告、原任务编号及真实终态。RReLU 的 8 帧请求、响应和前后完整 699,024 字节 Owner 与独立修复候选逐字一致，原 8 项语义反例全部拒绝。incoming-cache 模型重现旧失败的全部响应和 Owner，修复后完整入口、5 项容量拒绝、10 项不变量拒绝、旧引用释放与清理通过。Softmin 保留原 27 帧，包括反向、retained、释放和最终审计。共享标记模型保留 76 个原例及完整期望逆像，另有 150 个 82／83 组合例、255 个其他图号差分及 13 个损坏源码拒绝。

这些是实际 HIA 函数的源码模型。标记模型使用合成描述符状态，其余入口模型使用完整捕获 Owner；均未执行共同源码的原生映像。终态门要求原任务成功退出、完整且持久的日志、无超时或取消，不能仅凭已哈希的报告放行。

## 正式构建与来源门

本层定义 65 个完整源码损坏控制和 32 个独立终态反例。完整源控还必须执行原 861 个继承控制及 1,722 次生产拒绝，原始 111 项只执行一次；合计 926 个源码变体和 1,852 次生产拒绝。终态反例独立计数。四个框架保留原完整文件逆像和预算，编译单元数从实际分区产生，每单元编译预算保持 120 秒。

正式顺序为本层来源控制、全部物理单元编译、完整原始 800 来源逆链，再执行唯一一次双冷构建任务和同一新映像上的原生回归。目录提供的是候选实现；安装成功或模型通过都不等于后续门已通过。实际输出须按源码、project、contract、ELF 和任务终态单独绑定。

默认 800 入口未改变。固定目标仍为 2,590 条完整原生声明、688 条导数声明和 17 项系统合同；内部函数数不计作这些目标的完成数，完整 PyTorch 重写尚未完成。

## Explicit input dependency sharing V2

The original common1217 source job reached its unchanged 1800-second local-stage limit before local controls. This directory preserves that failure and all original HIA, compiler, source-control and full800 predicates. Only repeated input ancestry is shared within one verify_inputs call. Each original component input checker runs its complete body with one declared parent-call substitution; every shared physical input is reread in full. The original project and complete component functions are recovered byte for byte by the declared inverses. No cross-process cached PASS, compiler cache, native qualification or API completion is granted.
