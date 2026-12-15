# 多级 view 与双路径梯度汇合：完整 HIA 源码复核

[完整2073源码及三个生成器](../../tools/current_runtime/typed_view_chain218_v1/README.md)已形成，父源码为已实际通过144＋4＋12的7658 Bool2044候选。新聚合6,508,671字节，SHA256为`1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c`。

ROOT实际运行未经修改的三生成器和typed-SSA检查器，完整生成候选并逐字核对Git原件，再用整逆还原6,413,558字节父源码。耗时33,198 ms。新增29个函数，4个原函数增加委托入口并保留只改声明名的原正文，其余2,040个父函数正文及顺序不变。原wire217的4,670字节backward、Bool dense修复和全部tvjp216保护函数正文不变。相同正文不自动证明被调用入口扩展后的行为等价，新映像仍需独立执行。

[完整审阅输入](complete-source-review.json)、[ROOT只读复算器](root-replay.js)与[实际结果](root-result.json)保留了全部字节关系。33个新改体的检查结果为367 blocks、1,375 instructions、402 calls、575 branches，最大13个block参数，errors=[]。这是V8源码结构计算；正式parser、SOURCE门、冷构建、官方参考、native和完整Owner原子回滚尚未取得结果。

## 具体实现

wire218支持Half/BF16、rank5–64、最多262,144逻辑元素、最多8条view边。每条边的直接父必须非空且逻辑连续，singleton strides可不同；非空子view必须通过保守nonoverlap检查，地址落在直接父可见连续区间内。最终空view允许，空view不能继续成为父。

反向传播逐条图边计算VJP，不扁平化为对叶子的直接调用。一个真实Add根可连接同一叶子的两条view路径；实现找到第一个共同祖先，在那里执行一次Half/BF16梯度相加，再沿共享尾路径传播一次。新入口检查有限seed、正向值和梯度；私有中间view在被图边保留时维持Tensor、Storage、Version与geometry。释放、Version拒绝以及晚溢出后的全部数据和八张Owner表回滚必须由实际验收证明。

广播、多个Add层、不同叶子、重叠父、任意DAG、高阶AD尚未包含。旧144／4／12结果属于父映像；此源码不冒领这些结果。默认应用仍为800／15，完整合同仍为0／2590、0／688、0／17。
