# 自动梯度 Version 与单例步长修复

此HIA候选只替换完整2044父源码的typed_autograd217_backward，其余2043函数、函数顺序、九外部绑定和非caller字节不变；完整正逆变换见[source-review.json](source-review.json)。

[实际官方参考49412348185](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49412348185)成功：原四例0错误，98检查点／466快照／7922字段；独立十二例0错误，168检查点／564快照／9588字段／36次反向。首次和清空后重建的梯度Version都为1，包含空视图；重复累加增加1。非空梯度保留叶子原单例步长，空梯度使用规范连续步长。完整日志与原JSON见[实际参考证据](../../../evidence/typed-autograd217-reference-actual49412348185-v1/README.md)。内部detach／clone分支未直接观测。

VJP成功后，新caller读取root视图的真实numel。非空时复制叶子的rank个步长至新梯度独立几何存储；空视图保留原规范布局。两路都调用原bump_version后进入原accumulate／finish／error尾部。现有累加、clear、公开引用、失败事务和全部216 VJP函数不变，没有新增分配或Owner引用。早期未执行草稿关于空视图Version0的推断已被真实十二例否定，发布前已更正。

完整源6412437字节，SHA256 c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26，2044函数／22307块／87681赋值指令。源码计数不等于汇编或执行通过。

[独立冷构建CI](../../../.github/workflows/caller2044-version-layout-cold.yml)使用固定编译器和链接器，两次各编译37个新对象并链接，由原artifacts37.check逐字比较117产物、拒绝共享inode，保留完整输入、进程、栈限制和失败原件。实际双冷构建49417399671已成功，117件产物逐字一致；新ELF为7860224字节／SHA256 97fa28c104a41353418fc58435fcba5f630fc156853e0863568caf54889c1349。[原四例新原生／官方比较CI](../../../.github/workflows/typed-autograd217-version-layout-native.yml)已接入，原118帧／384 Owner／106快照与98检查点／466共同快照／7922字段均保留；新实际执行和独立十二例仍待完成。当前范围是Half/BF16、rank5–64连续叶子的直接可微视图；默认800／15与完整合同0／2590、0／688、0／17不变。
