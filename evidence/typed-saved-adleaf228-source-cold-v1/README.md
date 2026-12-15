# SavedADleaf228 HIA源码与自身冷构建原件

[当前状态与重建入口](../../tools/current_runtime/typed_saved_adleaf228_v1/STATUS.md)固定2136函数候选。新增路径保留真实叶节点／UID／当前.grad与requires_grad，四个入口／审计体保留完整旧委托，原图和数值体保持。

[source-master.json](source-master.json)、[complete-source-review.json](complete-source-review.json)保存24全文源和原创建时状态。ROOT的[root-recompose.js](root-recompose.js)已实际重建整个6748956字节候选并逆恢复6683011字节父体：2111旧体、126保护体、21新增和四替换、完整声明/effects、外部依赖与25体typed SSA均一致。[root-recomposition.json](root-recomposition.json)保存实际源生成结果。

[cold-master.json](cold-master.json)与[cold/index.json](cold/index.json)保存原39新对象＋链接／40工具进程／123产物。原ELF8232960字节、SHA-256 `3fde3373607de32281bdcd3ec391b57c797ae2aa5b00398a465731c9d9b79732`；原8MiB门余155648字节。原1.5GiB地址空间、64MiB单文件、512MiB可用空间及CPU门保持。九个part-00.b64至part-08.b64完整恢复4430376字节XZ，SHA-256 `ef569ee76266cf9a56ee79460e10f2b78b00ceb544b24a2e1605bdcc36f0a550`。使用[cold/verify.py](cold/verify.py)的`--input`指向含index.json和九片的目录，可只读核186完整成员／66016279字节。

原冷构建SDK first/final与完整原进程记录保存在cold目录；中间44aac1明确null。原186成员读取报告保存于cold/readback.json。ROOT逐字读取所有Git片、重算所有片解码及整XZ、核每个原成员身份/mode、全部123产物和完整阶段流绑定；本次ROOT未再次解压归档，也未重跑HIA／Torch。完整细节及固定main路由census见[root-review.json](root-review.json)。

原wire227与固定main unfold227冲突、完整227→228候选逆变换、原草稿和失败均保留；更改只涉及新命名空间、SSA标签、wire与Hold magic。ROOT初始辅助检查漏列ad227_标签替换并拒绝，修正检查器后整源逆变换通过，产品未改。另保留原大review传输失败，最终无损按24全文及固定父源组织。

这是源码与一次实际本地冷构建闭合。新20例native/pure、官方AD叶节点参考和正式同次SOURCE＋双cold门仍独立推进。当前文件的创建时null记录不重写成后来运行结果。完整SavedVariable和全PyTorch合同保持开放；默认800／15、完整合同0／2590、0／688、0／17保持。

## 发布前新增的当前main编号冲突

最新main05352fd644bdbd296f0fd7dece4eb9bb5a43a7d0的[完整分配说明与原接口](main-wire-allocation-observation.json)已明确228用于rankn_roll_v1、typed functional SGD移229。本批次保存已完成的独立SavedADleaf228原型及原始cold；它不宣称兼容后来main。正式统一入口需要新的已登记空闲编号及自己的新cold/native验证，正在继续实施。第一次发布计划因main在写入前推进而拒绝，未产生tree/commit/ref写入；原只读lease记录一并保留。
