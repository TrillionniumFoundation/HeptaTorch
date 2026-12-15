# SavedADleaf228 当前实现状态

## 最新统一集成阻塞：编号228已在后来的main分配

发布前核对到main `05352fd644bdbd296f0fd7dece4eb9bb5a43a7d0`。其完整原README明确228分配给rankn_roll_v1，typed functional SGD移到229。创建时d6c2eb25路由census保持为历史事实；本目录是已实际独立构建的2115派生原型，当前不能按228并入该main。[完整新分配观察](../../../evidence/typed-saved-adleaf228-source-cold-v1/main-wire-allocation-observation.json)保留原Git正文与接口。

下一实现将依据当前完整命令census登记独立扩展编号，保留完整编号/namespace/Hold差异证明并重新独立验收。现有原型的源码、编译和原生原件继续保留，资格不自动转到新编号。

## 已实现并固定

本目录的 `aggregate.hepta` 是6748956字节的2136函数HIA候选，SHA-256 `00b436448456793d0a463d7e46886f9bd8139a7f3ae593173ed0ed4429294f9b`。它保留2115父版本中2111个函数原体；四个审计／入口体委托原体，并增加21个Saved叶节点辅助函数。ROOT重新执行完整JS生成器，整候选与既有源码逐字相同，父源码完整逆变换恢复，126个保护函数保持；25个新增／替换体共380块／1492指令，最大块参数9，原16限制不改。

支持普通Float32、非view、no-hooks、rank0至4、最多262144元素且保存时requires_grad为真的leaf。Saved持有原node/UID及真实.grad绑定384/392；保存后的当前requires_grad和梯度绑定变化可见。私有引用312和总计208、优化器临时计数336的原一致性检查保持。check/unpack核原Version；stale Saved仍可释放。Hooks、非leaf还原、forward AD和其它dtype/高rank属于后续工作。

## 实际独立冷构建

原Python完整解析／39单元分割与自身39新对象＋链接已执行成功，共40工具进程、123完整产物。实际ELF8232960字节，SHA-256 `3fde3373607de32281bdcd3ec391b57c797ae2aa5b00398a465731c9d9b79732`。原8MiB图像门保留，剩155648字节；1.5GiB地址空间、64MiB单文件和512MiB可用空间门保持。

完整cold归档186成员／66016279正文字节由九个Git文本carrier持久保存，整XZ4430376字节。原first/final执行SDK、完整runner/stdout/stderr、原成员读取报告和root核验见[完整证据](../../../evidence/typed-saved-adleaf228-source-cold-v1/README.md)。缺失的中间44aac1 SDK明确null，不补造。ROOT完整读取24源＋aggregate，重算九片至相同XZ，核全部186原成员身份/mode和123产物绑定；ROOT此步未重新解压或执行产品。

## 源码重建与后续门

从仓库根运行 `node tools/current_runtime/typed_saved_adleaf228_v1/compose.js tools/current_runtime/typed_saved_original220_v1/aggregate.hepta /tmp/heptatorch-adleaf228-new-output`，输出目录必须不存在。生成源码应与本目录aggregate逐字相同。原 `derive-cold.py`／`cold-source-v1` 保存实际本地执行配方及完整正逆，其中绝对路径属于原执行记录。正式可移植SOURCE＋双冷构建＋native/pure/官方比较工作流继续单独接入。

本目录README、lifecycle-plan和generated-v1/source-report保留创建时的null状态；本STATUS及证据目录提供后续实际事实。原wire227草稿与固定main的unfold227冲突保留；新228仅在固定父版本与d6c2eb25路由census中确认空闲，不表示对未来main预留。

新的20例native/pure实际记录与官方AD叶节点参考继续独立闭合，之前noAD16或detached36不转移资格。默认800／15与完整合同0／2590、0／688、0／17保持。
