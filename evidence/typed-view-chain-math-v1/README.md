# 多层 view 梯度：伴随、可见域与有限实现边界

六个有理数案例和两个次正规舍入例已在 V8 执行。本目录是下一段 HIA 实现的独立设计参考，没有执行新 HIA 或官方 Torch，不授予运行资格。

## 原始来源与局部导数

ROOT 完整读取 [PyTorch 官方 FunctionsManual.cpp](https://github.com/pytorch/pytorch/blob/main/torch/csrc/autograd/FunctionsManual.cpp)，又按[实际 Git blob](https://api.github.com/repos/pytorch/pytorch/git/blobs/3c973d8c33f0178d11e37e2e9473845bb4869ae1)全文读取相等。正文 327,391 字节，SHA256 为 7247246338be5e62e142834e4ef7ff767348b0d7a3740e362c9650d2e864c680。

as_strided_backward 按输出地址聚合梯度；存在输入重叠时按地址的输入逻辑出现次数归一；最后按输入几何读取梯度。这个源码观察用于设计。锁定 2.15.0 的真实图边、dtype 舍入与实际数值仍须独立运行验证。

## ROOT 的精确代数推导

在有限 storage 地址集合上，令 G_x 每行表示 x 的一个逻辑元素，其唯一的 1 位于对应地址。D_x = G_x^T G_x 是每地址出现次数的对角矩阵；D_x^+ 对非零计数取倒数，零计数仍取零。

局部 Jacobian 为 J_yx = G_y D_x^+ G_x^T，局部 VJP 为 J_yx^T g = G_x D_x^+ G_y^T g。这里只描述局部导数：child 访问 parent 不可见地址时，实际图把那些值视作常量还是连到更早 base，必须另行确认。

若真实图沿 x→y→z 两条局部边执行：

J_zy J_yx = G_z D_y^+ G_y^T G_y D_x^+ G_x^T
           = G_z Π_y D_x^+ G_x^T，

Π_y = D_y^+ D_y 是中间 view 的可见地址投影。直接回传到 x 会省略 Π_y。每个 child 地址均处于立即父可见域，是精确实数等价的一个充分条件。共享 Storage 本身不满足这个条件。

这不证明官方图必然保留立即父边，也不证明有限精度下可以合并操作。

## 已执行的独立参考

[model.js](model.js) 使用整数地址和 BigInt 有理数，不调用 HIA、Torch 或仓库内核。调用 runExactViewChainModel() 得到 [result.json](result.json)。

| 案例 | 精确模型结果 | 实现含义 |
| --- | --- | --- |
| parent [2]、stride 0；child 单元素、seed 1 | parent 局部梯度 [1/2,1/2]，回单元素 leaf 为 1；不归一则为 2 | 连续叶 VJP 不能直接串接处理重叠父 |
| parent 仅看三元素 leaf 的地址1，child 看地址0–2 | 逐边模型 [0,1,0]；直接模型 [1,1,1] | 核对中间可见域与实际图边 |
| parent 看 {0,2}，child 看 {1,2} | 逐边模型 [0,0,1,0]；直接模型 [0,1,1,0] | 最大 span 检查不能独自处理 holes |
| 连续 parent 带 offset，child 完全位于其内，seed [2,-1] | 两种模型同为 [0,0,2,-1,0] | 合法有限链的参考 |
| 两条合法分支在同一 leaf 汇合 | 贡献之和 [1,5,4,0] | 每条贡献保留，正确汇合与发布 |
| 空链 | 数学结果为零；首个新子域拒绝空 parent | 原四例／十二例原路径维持独立合同 |

这些只是模型结果。

## dtype 舍入仍需实验

模型精确计算了指定的 ties-to-even 步骤：Half 的最小正次正规 seed 为 2^-24，BF16 为 2^-133。将 seed 分给两个局部逻辑元素、每个各除 2 后分别舍入，得到 0 和 0；直接保留 seed 的最低有效 mantissa 位则为 1。

它没有测量官方内核的累加精度、次正规处理、图折叠或最终梯度。这个例子用于区分实际运算顺序，不能把实数恒等式当作 dtype 实验的替代。

## 首个 HIA 后继子域

同时要求：立即父节点非空且 contiguous，size=1 轴不影响连续性判断；child 非空且自身不重叠；child 所有地址属于立即父可见域。重叠父、非连续父、可见域越界和空链在新入口明确拒绝。已有 view-of-leaf、独立十二例和 Bool 转置保留各自实现和验收。

实际实现仍须验证：

1. 真实 parent 边、dtype、Storage/Version 和 geometry；共享祖先处 Half/BF16 贡献的明确汇合顺序。
2. 私有中间梯度和 view 的持有、发布、释放及失败回滚，通过完整 Owner 记录核验。
3. 锁定官方参考下的合法链、两分支汇合、offset 和域拒绝，并采集实际 grad_fn/保留梯度行为识别图折叠。
4. 后继源码自己的冷构建、映像、原生记录和独立参考，当前映像资格不转授新代码。

任意 DAG、重叠输入归一、高阶 AD 和完整 PyTorch 合同仍待后续实现。
