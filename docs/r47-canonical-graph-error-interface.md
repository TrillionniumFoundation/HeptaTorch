# Canonical图接口与错误语义：完整3043项核验

[167文件源码与完整记录包](../tools/current_runtime/canonical_graph_error_interface_r47_v1/README.md)已逐远端blob全文核对，5,444,246字节，tree为32338355938fa21cb7ce6b707363e4114869f541。51个原始逻辑记录共199,297,220字节。

## 实现与原始结果

使用已发布的owned-graph transform与独立verifier，修复query7 inspect编码、图节点拥有者与释放接线；随后修改canonical的TensorSession.from_bytes和Tensor.backward，使整数requires_grad与原生状态12产生原始RuntimeError。数值与梯度仍由HIA执行。全部82个HIA文件、14个matching客户端及原生镜像保持，canonical仅两个文件改变。两方法660→875、491→781字节，完整110端点、AST范围及正反变换均核验。

三次运行绑定同一16,769,024字节镜像a88b8cfb043916c019f7830a6b5da61ed8811d18472c9b5976d1ab8556e481d4；原1200秒／4GiB、完整计划、固定参考与比较器保持。控制器仅改变客户端选择块，全部函数和比较／Owner尾部保持。

| Canonical接口 | 匹配 | 不匹配 | 不同字段 |
| --- | ---: | ---: | ---: |
| 原始 | 24 | 3019 | 6327 |
| owned-graph ABI | 122 | 2921 | 5815 |
| 图接口＋两个错误方法 | 175 | 2868 | 5302 |

两阶段分别新增98和53匹配，零匹配回退。最终canonical与matching全部3043观察文件逐字相同：11,822,636字节，SHA256为91117c53cbcbd6f05383a9906fc6f9416573d8b79803be838805f4d7e43791dc。仍有2868项与PyTorch不一致，三次原生比较均保留退出码1。

每次完成24批、48个清洁原生／重放进程和12957次完整Owner读取。原始canonical79586帧，后两次各184471帧。最后完整收集重读17015产物、517输入并验证全部84-word描述符、八张表、释放状态与重放。

## 公开复现

```sh
python3 -I -S -B tools/current_runtime/canonical_graph_error_interface_r47_v1/materialize.py --output /absolute/new/output
```

需已发布highrank_f64_cast_nograd_fill_r47_v1父包及祖先，或用--parent-package指定精确父包。原600秒／4GiB声明命令实际退出0，无stdin；[原始CLI五文件／API](r47-canonical-graph-error-interface-cli.json)已独立核验。

命令重建110文件，重算三轮全部3043，并逐字重建原DIFFERENCES、核原SHA256，验证四组完整差分、13个原任务六文件／API及原完整收集记录。包不含原始wire／Owner大文件；便携命令不重新执行原生程序。

首轮打包因四份观察缺失而失败，原六文件／API保留。恢复使用已发布B完整观察与原D／E／canonical完整差分，全部原长度／SHA256吻合，没有用新运行替代。见[机器可读记录](r47-canonical-graph-error-interface.json)。

默认development的int64客户端、matching种子错误及新的822e0ca3组合镜像继续整合与同镜像回归。完整SOURCE和全PyTorch合同保持开放。
