# HeptaTorch 持续 HIA 重写：当前实际状态

## 当前出口

续作分支为 `hia/continuation-20261215`。本次记录之前的分支提交为 [54e6efd](https://github.com/TrillionniumFoundation/HeptaTorch/commit/54e6efd239857b0a22a24f86b9ae402bb4c7bcaa)。**全量 PyTorch 重写仍未完成；完整验收仍为 HOLD，17 个子系统门没有任何一个被标为 PASS。** 函数数目和局部有限案例通过数不作为全量兼容完成率。

此前发布的 Conv 基线把共享体接入 4395 源码，完整生产器产生 **4396 函数／44831 块／208993 指令／64 单元／24247 外调**。源码聚合为 `1ec5b466f2402fe890af10ad500acdb5b7522af8`，15,389,545 字节，SHA-256 `cbca1d930663e183908b3fa9fd71ceab08311ea9b1f3e40907fc004fa34481fd`。根回读完成 48,816 项检查，覆盖 407 个完整对象、73,727,970 字节。只有两个既有函数改变并增加一个私有 helper；其余 4393 个旧函数体、全部旧 ABI、其他 63 单元与 14 个客户端均完整保留。该结果是源码接入结果，尚无这一聚合的实际编译、链接和数值资格。

## 最新源码与实际故障出口

[b1a8f4a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b1a8f4a1be849ae369292712048a41052eb38ee1) 已发布剩余九组原CFG变换，66个文件。完整父链、原作用域及效果顺序、全部旧ABI与4387个其他函数正文均核对；根完整复放 **56295检查／453原件／75,345,560字节**，finding逐字一致。新聚合为 `e66ddf4ee52641a590a1319c0b2312cfa036c2c5`／15,386,644字节／SHA-256 `2f5c14545b63ba0f0f22abe0d71a40191c975011d1d20a343fafdb92d7af537a`，4396函数／44803块／208973指令／64单元／24242外调。相比Conv基线减少2901字节、28块、20条指令和5个静态调用点；实际镜像收益待构建。

[d9948c8](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d9948c89934388300896e56295fbd7288f40305c) 已发布4396 Conv两次冷构建，22文件。根复放当前7023项检查与原4395的6099项完整检查，共515原件／96,276,665字节；原14限额、64编译单元、65工具过程、68产品和25个原对象比较域均保留。该运行固定指向上一节的Conv基线 `1ec5b466…`，尚未应用剩余九组CFG，须与 `e66ddf4e…` 分别记账。实际 [run51760064148](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51760064148)／job160012937862 已创建，快照queued。

**4393实际冷构建已终态失败。** [run51747926549](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51747926549) 完整build报告中64个编译过程均exit0、stderr空；第65个link过程exit2，两流均完整0字节。源码4393函数／44939块／209423指令，SHA-256 `c473886b96ba3978be2355801c2eb8f7aff1bacf01b188886fbf1410b7c0188d`。根260检查核对16个完整对象与48个明确index-only对象。链接输入20,739,684字节，小于原33,554,432输入限额；最大栈路径475,664、加4096保留后479,760字节。原frame总和不充当实际路径栈。具体link拒绝原因待原链接器路径分析；没有把exit2直接等同于镜像超限。第二轮冷构建及链接后执行尚未发生。

**隔离读取的五阶段通过，完整证据输出失败。** [54e6efd](https://github.com/TrillionniumFoundation/HeptaTorch/commit/54e6efd239857b0a22a24f86b9ae402bb4c7bcaa) 已保留 [run51742658390](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51742658390) 的唯一完整终态。原python-source/build/read/install/functional五阶段与父停止summary均PASS；证据输出步骤failure。96份完整UTF-8、1份完整gzip、40索引和51缺失角色中，原49个必需完整角色只有42个完整、7个仅索引。按实际原件长度独立计算，base64正文至少2,432,124字节，超过2MiB共享限额334,972字节，尚未计报头和其他索引。仅重排优先级不能解决。

根257检查确认五个真实reader的 `-I -S -B`、BASE3、请求身份、退出与两端EOF，以及原三个安装反向示例完整case/transport报告的正确位模式：F32[2]→loss4/grad[4]，F64[1.5,-2]→loss6.25/grad[3,-4]，F32[-3,0,2]→loss13/grad[-6,0,4]。原报告合计111帧；原始请求/响应帧与ordinary-site-entry完整报告仅索引，未重建。15,029,884字节共同readback尚未解压。修复限定同一OWNED_LEAF通道的无损全文件编码，保持原49角色、原完整文件与三身份、原测试集合和原限额。

Conv MODE→POST参数链已完成作者37616检查／502原件／78,090,332字节，实际新聚合15,385,328字节（Git `a3c54f39b4e1e330969f0a24850ca2002a98cf65`，SHA-256 `e8e8a446ff3b1c7f8d202653c6bf904609edba924923ddc1894eecbd1bc6fabb`）。函数、块、指令、模块和外调数不变；其余4395函数与14客户端完整保留。最终READY／分支路径与根完整复核仍待完成，未获得实际编译或数值资格。

## 已推送增量

| 提交 | 交付及实际结论 |
| --- | --- |
| [93df292](https://github.com/TrillionniumFoundation/HeptaTorch/commit/93df29251d9b73f8f7f43591db3a755884da1fcb) | 修复 lazy Adam 启动时旧编译身份与诊断留存接线，保留原案例和原编译器。新作业待执行。 |
| [8d207f8](https://github.com/TrillionniumFoundation/HeptaTorch/commit/8d207f8eea11115badace485cc77c0af2abd9400) | 完整十四前向 SOURCE 生产器：4394→4395；根侧完整复放 44,162 检查／359 对象／71,332,572 字节。 |
| [00b24cc](https://github.com/TrillionniumFoundation/HeptaTorch/commit/00b24ccd870e590253b7f9268f33efa49e1f9752) | 固定 4396 Conv 源码种子与完整逆变换。 |
| [8ad288a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/8ad288ac05d29f7c1cdbeec7d6898007cc1f9308) | 保留 exact31a CPU 实际失败：源码 wheel 已构建并执行 Torch 导入，私有导入来源检查失败；未取得完整 selection 资格。 |
| [c08a210](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c08a210c8ebaad49aa8c4bbfd4393b758b94cbad) | 集成86 Heaviside 原52例实际 CI 通过；根侧核对保留完整的43例、三个既有安装反向例，保留9例只有索引的边界。 |
| [1f09187](https://github.com/TrillionniumFoundation/HeptaTorch/commit/1f0918731eb957a970efb22e9d58900ce719aad5) | exact31a 私有导入来源修复：精确识别 torch.classes／torch.ops 两个上游虚拟模块，真实磁盘模块仍核对私有 wheel 来源。新作业待执行。 |
| [6870c55](https://github.com/TrillionniumFoundation/HeptaTorch/commit/6870c5542755258700a547c5334ea8d6660ea5d8) | 完整 4395 两次冷构建入口；根侧 6099 检查／455 对象／91,327,613 字节。原14项限制和完整64单元保留。 |
| [641ef44](https://github.com/TrillionniumFoundation/HeptaTorch/commit/641ef446bb3f65d458290cb4c8104a1bb7608bef) | 集成86 F64 原28例／每侧46次反向调用的实际成功终态，完整保留一次抓取及预算。 |
| [3db1950](https://github.com/TrillionniumFoundation/HeptaTorch/commit/3db195023e5138d377e80f0363c3b337e03d0dd3) | 完整 4396 Conv 生产器及全部输入落到分支，58个文件。 |
| [ebfe453](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ebfe453416bc94db9d9d159af62735e422cf20e5) | 集成86 F64 完整可见记录复核：5944检查／16个Git对象／2,505,578字节。 |

## 已执行的集成86镜像

原运行 [51734103577](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51734103577) 的两个作业均为 success：

- `f64-leaf-version`：原28例／每个冷镜像46次反向调用、两个原 before-None 拒绝，由原执行器报告通过。
- `public-heaviside-profile`：原52例，由原执行器报告通过。

两作业分别重建并报告相同的集成86镜像：4230函数／53单元；源码 SHA-256 `a6db68ebca65cdb42885885a1c56202950eebe3ef5c8f215fd11990d36dc6c12`；镜像16,236,544字节，SHA-256 `108730aa4f4e899e5c0f3c610976f0e44ed6d0e217c634da9b77120c765bad15`。

F64 终端完整保留200份UTF-8内容和6份二进制内容，另有117个只有索引的角色及17个缺失角色。独立回读比较了32份完整 native case 与11份完整 comparison，去重后每侧17个实际案例全部等于完整参考记录。case14实际梯度为4且版本为1；case27完整comparison的x梯度4、z梯度2，两个版本均为0。三个原安装示例及其111帧完整请求／响应身份均核对。原28例全量 native 报告、原 Owner 内存与只有索引的内容没有重构。

Heaviside 根侧回读覆盖43个完整案例的元数据／逻辑值、四次shape拒绝、恢复及记录中的清理状态；剩余9例只有索引。以上资格均绑定上述具体集成86镜像，不能移用于4393／4394／4395／4396新源码。实际参考 wheel 的构建提交仍为 `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`，与语义固定源 `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` 分别记账。

## exact31a CPU 导入失败与修复

原作业 [51718288865](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51718288865) 构建出 `torch-2.15.0+cpu.frozen31a77fc9-cp312-cp312-linux_x86_64.whl`，161,415,753字节；实际导入Torch后，在“all imported Torch files installed privately”检查失败。原失败未列出触发模块，完整wheel与部分报告只有索引，不能据此声称全CPU选择通过。

完整读取固定上游的 `torch/_classes.py`、`torch/_ops.py` 和 `torch/__init__.py` 后，修复限定两个确切的上游虚拟模块：验证实例、owner导出、精确class、class中的相对文件哨兵和三个私有上游文件的完整身份；其他真磁盘模块继续核对私有wheel清单。新增的失败记录会保留具体模块位置。根／同行静态复核已通过，新实际作业 [51753297089](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51753297089) 尚在排队，动态结论待执行。

## 当前固定作业与下一出口

以下是本记录所保留的最新只读元数据快照，后续状态可继续变化：

| 运行 | 固定作业 | 快照状态 |
| --- | --- | --- |
| 51730739643 | 原 combined native | 运行中，step66固定27例permute；早先135/270、Sub12、Sub18、MSE binary20步骤曾失败，终态未到达 |
| 51742658390 | 普通安装后 isolated reader | completed/failure，五阶段成功，完整证据输出拒绝 |
| 51747926549 | 4393 两次冷构建 | completed/failure，64编译成功，cold-a链接exit2 |
| 51749285212 | lazy Adam 启动修复 | queued |
| 51753297089 | exact31a CPU 私有导入修复 | queued |
| 51754334443 | 4395 两次冷构建 | queued |
| 51760064148 | 4396 Conv 两次冷构建 | queued |

4396冷入口的profile／父收据时限接线以及剩余九组CFG已完成根复核并发布。当前推进原链接拒绝原因、同限额完整证据编码、Conv参数链最终生产器与根复核，并跟进已有固定作业的实际终态。

此前完整读取的固定 main 为 [405d8a3](https://github.com/TrillionniumFoundation/HeptaTorch/commit/405d8a3fac1789a16840ffc3b80d2ce6d41237ea)，比此前审计的b8b2前进10个提交／219个文件。其当前验收文件仍为HOLD、17门无PASS。新增Conv mode、post-mode、Dropout／IndexedAdd和旧rank-4 F32 Pool容量包单独定位；它们尚未自动并入续作源码，独立候选的镜像节省量不相加。main文档中另一个共同候选的84KiB缺口也不当作当前4396的实测缺口。

## 恢复与抓取预算

当前已关闭 **108个job日志预算、156个旧run预算**，固定规格121份，完整抓取39份。所有新的日志抓取继续逐项执行，每个固定job最多一次；已关闭日志与artifact不重取。根侧是唯一分支ref写入者，发布采用预期head校验。完整恢复材料位于 [v127 INDEX](../continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v127/INDEX.json)，所有源码、执行记录和派生结果通过不可变Git blob身份定位。已完成的根侧完整回读保留原结果，恢复后不重复执行。

本记录没有把源码检查冒充CPython执行、编译器执行或原生数值资格；没有宣称已经连续执行40小时或已经关闭全量重写所有blocker。仍然开放的完整dtype／layout／device、视图／变更、各阶微分、模块／优化器／RNG／序列化、加速器／分布式／编译导出／数据管道与平台集成门，继续以原完整验收文件为准。

## Earlier detailed implementation snapshot


Branch: `hia/continuation-20261215`. Implementation head before this evidence checkpoint: `8812648aa82c594cd7b40044734fc4c21b5e5039`.

**Full acceptance remains HOLD: 0 of 17 complete gates is closed.** The unchanged [ledger](../compatibility/full-acceptance.json) covers 2,590 native and 688 derivative declarations; no complete native declaration is qualified. Frozen source: `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`, version `2.15.0`. HIA function counts below are separate from complete PyTorch declaration coverage.

## Earlier published implementation and execution

| Commit | Implemented change | Verification and execution |
| --- | --- | --- |
| [8812648](https://github.com/TrillionniumFoundation/HeptaTorch/commit/8812648aa82c594cd7b40044734fc4c21b5e5039) | Three original native workflow trigger-path closures | Root 6,188 checks/691 complete path versions/641 distinct bodies; complete jobs and budgets unchanged. Fresh 1,037-path dependency coverage verified by six unchanged root subtrees and 77 individual paths |
| [77d371e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/77d371e0d8e636b0a62890f9bcb9d2a0c3946a79) | Integrated HIA root-seed ownership and existing I64 operators | Root 250,013 static checks/70 whole blobs/30,485,241 bytes; independent496-check SOURCE peer; aggregate86c827,4,230 functions. Actual compilation/native qualification pending |
| [2e5ddd4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/2e5ddd4c508a6c4515be7bc849603777b5dafe83) | Original nine-phase F64 regression on the root-seed repair | Root1,165 checks/140 whole inputs/27,460,318 bytes; independent293-check interface review;129 current+68 retained. [Run51728858613](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51728858613), job159912886432 queued; original28/46 and all gates unchanged |
| [cac41b8](https://github.com/TrillionniumFoundation/HeptaTorch/commit/cac41b8de3f210b35b53468d0c888f16db677bd7) | Complete actual pow SOURCE success and stopped readback retained | Independent entry and root replay6,012 checks/25 complete inputs/2,730,762 bytes; all71 source+14 client outputs and original437 SOURCE observations checked. HIA/native/Torch qualification remains false |
| [098b10a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/098b10aad1bdd761286b14053404622c3a5433c0) | Complete explicit F64 root-seed producer | Root604 checks/110 whole inputs/36,501,405 bytes;70 current+68 retained. Original14 limits and28/46 workload preserved |
| [177c3e8](https://github.com/TrillionniumFoundation/HeptaTorch/commit/177c3e8cadd4862d67f31862a87c0d5aa8148192) | HIA F64 root-seed ownership repair | Complete source/21 parts,134-function unit,775ed/2c inverses and typed functions reviewed by root; independent227-check semantic peer. Original28/46 execution remains pending |
| [153632a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/153632a47650ab071c15bbba0fddc12d175e0560) | Corrected portable metadata Power Actions | Root997 checks/273 whole inputs/47,303,791 bytes;192 current plus68 retained paths. Outer359/360 minutes; future producer selection remains absent |
| [ab8d39c](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ab8d39c703aaf4b5c12eb8eceaba951722ee51b8) | Bind the complete portable Power functional/native/controller chain to the corrected CPU metadata producer and consumer | Root2,605 checks/260 whole records/47,024,643 bytes and a separate54-record interface review;182 current plus68 retained paths bound. Original37 recipes/111 public calls and316/357/360-minute budget preserved. Actual producer artifact and successor numerical execution remain pending |
| [332550b](https://github.com/TrillionniumFoundation/HeptaTorch/commit/332550b20f15e8f726423f7a2b0436dd9d8a27b1) | Publish explicit new CPU consumer/admission/acquisition authority and retain original acquisition package | Root355/47 and1,166/64 complete-entry replays;51 current paths bound. No successful artifact supplied |
| [bd67fff](https://github.com/TrillionniumFoundation/HeptaTorch/commit/bd67fff920d2b7ad681ff0fee1bfe14d6f4ba91c) | Supervised independent HIA and portable-oracle preparations followed by original power run/read | Root1,032 checks/236 whole files/44,113,363 bytes, complete sealed finding equal; original163+68 closure preserved. New identity cascade in progress |
| [f0dc745](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f0dc745fa8b2272b9428511b178cd140c402b747) | Actual complete frozen main F32 parent source recovery and immutable blob export | Root414 checks/25 whole roles/21 unique bodies;6 current paths and230 frozen paths bound. [Run51719462207](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51719462207), job159882360813 queued |
| [1031cc3](https://github.com/TrillionniumFoundation/HeptaTorch/commit/1031cc33a92618c3e619018aa541dfd853e51751) | Fix the exact-source CPU builder's top-level wheel distribution metadata selector; retain complete actual dependency-stage failure | Whole29-file inverse review and independent peer; [run51718288865](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51718288865), job159878519153 queued |
| [e7d05bc](https://github.com/TrillionniumFoundation/HeptaTorch/commit/e7d05bc3afe03ac4c5354b1bce0cb50b60510f94) | Complete portable integrated power parent and native component | Root1,099 parent checks/175 whole inputs plus267 native checks/10 selected whole inputs;159 runtime files. Actual oracle artifact and execution still pending |
| [e2822e9](https://github.com/TrillionniumFoundation/HeptaTorch/commit/e2822e90ff873ea52653c683637fc5a1bd0bcf67) | Complete portable exact31a producer-artifact admission, fresh offline CPU oracle installation and stopped readback | Root304 checks/41 whole physical inputs;29 runtime files/11 Python/2,934,830 bytes. Actual successful producer artifact is pending |
| [11d3efe](https://github.com/TrillionniumFoundation/HeptaTorch/commit/11d3efe610c1c6584f2e31ac846cc951d878b03a) | Actual two-job integrated F64 and public Heaviside workflow | Root1,331 checks/238 whole inputs; [run51713476124](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51713476124), jobs159862916392 and159862915832 in progress at latest recorded metadata, in their original build and functional phases |
| [6182314](https://github.com/TrillionniumFoundation/HeptaTorch/commit/618231484dd3a36e48e0a12520f6005c4c24bf6c) | Complete F64, Heaviside and shared Python installation adapters over the integrated source | Root1,476 checks/211 whole inputs; original28/46 and52/104+4 workloads preserved |
| [917afeb](https://github.com/TrillionniumFoundation/HeptaTorch/commit/917afebe4054c6007feb48f3fc0ab4edf94fee3c) | Original37 recipes by three public pow forms with exact31a reference/native observation and stopped parent readback | Root710 checks/140 whole inputs. The portable integrated successor is published ate7d05bc; both packages remain parameterized and have no actual power workflow |
| [ed14079](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ed14079bc788848e78267026158138acb9a8f233) | Single integrated53-unit HIA source containing F64 leaf fix, public I64 Heaviside and tensor power | Root16,277 checks/114 whole inputs; sourcea2bc,4,230 functions/43,460 blocks/199,784 instructions,44 original objects |
| [caac4dc](https://github.com/TrillionniumFoundation/HeptaTorch/commit/caac4dcf6417e405a4a3e8907bba05d2dcde31f2) | Explicit pow producer successor fixes mixed-key identity maps and client insertion inverses; adds actual Python SOURCE and independent readback | Root405 checks/100 whole inputs, fresh95+68 checkout review; [run51707861502](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51707861502), job159844597869 completed successfully; complete terminal and full independent observation retained; root6,012/25/2,730,762 exact replay |
| [6ab169d](https://github.com/TrillionniumFoundation/HeptaTorch/commit/6ab169d08e85a3387330b9a6323efe072d0ddef6) | Complete actual775ed build, installation and three public native examples | Run51695040023/job159802519830 succeeded;69 root cross-checks,71 whole UTF-8 and6 whole binary bodies retained |
| [e317bd2](https://github.com/TrillionniumFoundation/HeptaTorch/commit/e317bd26ed9202d1fa2ed1cae65ed8293de1b3f2) | I64 pow HIA kernel, broadcast route and public Tensor/function/operator interfaces | Whole source and semantic reviews completed; deterministic Python source-map equality and client inverse failures are addressed by explicit successorcaac4dc; actual execution remains pending |
| [9a65d59](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9a65d59e708e627c96979840550597aaa5921bdd) | Combined original F64 native workload, installation and public examples on one two-cold profile | Run51705019262/job159835252329 completed with failure. Both cold summaries passed; both images fail original F64 case14 solely at gradient version0 versus reference1. Complete failures retained; installation skipped |
| [d28501a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d28501abeb409fc2a4efaa2e89af0c0c6aa2b65a) | Actual portable-wheel export, fresh offline installation, complete installed-member inspection and the original three public examples | Root replay678 checks/94 whole inputs; [run51700756066](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51700756066), job159821323608 completed successfully;11 original phases and three relocated public examples passed. Full terminal retained once; independent2,168-check whole-result review passes |
| [d8bfcfd](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d8bfcfd759accb22943c1c89afefe8b1a81b3a08) | Native F64 private leaf-gradient accumulation now uses an out-of-place temporary buffer; complete unit18, profile producer and unchanged28-case/46-backward worker are published | Root replay628 checks/125 whole inputs; source2c1c,53 units,4,230 functions and22,463 external calls. Actual execution of this source remains pending |
| [287c026](https://github.com/TrillionniumFoundation/HeptaTorch/commit/287c02681f447f66e913449422e607b039c97f0b) | Independent heptatorch_f64_leaf installation and public session factory bound to the complete new profile | Root replay545 checks/156 whole inputs; original14 clients,21 SOURCE controls and three public examples preserved |
| [3104305](https://github.com/TrillionniumFoundation/HeptaTorch/commit/310430553e00ed4a8d6116756b3fae1fabb27ee4) | Complete observed two-image GC/Saved failure and independent producer results retained | One completed-job terminal capture,313 whole/469 indexed/138 unavailable roles; no full native qualification |

The [F64 source and native package](../continuation/f64_shared_leaf_gradient_version_v1/README.md) changes one call inside f64dag_leaf_buffer_v1, while4,229 other complete functions remain byte-identical to775ed. Its complete source has53 units;44 original object expectations remain unchanged because unit18 is now changed as well. The installed [F64 factory](../tools/f64_leaf_profile_v1/README.md) performs the complete producer read on installation and opening, and passes the recorded native executable identity to every session. The combined workflow published at9a65d59 reuses one two-cold profile for the original backward workload, installation, original21 SOURCE controls and three public examples; its actual job now failed at original case14 on both images. The complete observation below identifies the exact gradient-version difference; the unconditional out-of-place merge is not qualified.

### Actual F64 first-gradient version regression

[Run51705019262](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51705019262), job159835252329 at9a65d59, completed with failure. The [complete retained observation](../continuation/actual_collector_terminal_recovery_v1/actual-f64-v867/complete-observed-finding.json) and sealed entry pass381 observation checks over16 complete external inputs (2,284,917 bytes). The2,208,886-byte terminal was captured once and has169 complete UTF-8,54 indexed and117 absent roles. Both original cold summaries report4,230 functions/53 units and the same16,232,448-byte imagec9e09d424c33d8f330b754d69bf8ca9ba0207b0f1b17192aea16264305230164. Full profile/object bodies remain indexed.

Both images reach the first F64 case, ordinal14 `float64/implicit-default`, and fail the original complete comparison. The only difference is `steps[0].gradients.x.version`: HIA0 versus original Torch1. Logical and physical gradient bytes are identical (`0000000000001040`, scalar binary64 value4), as are all other comparable fields. The entire before-comparison records, all28 reference cases,15 stopped supervisors, four complete21/750-frame transport records and16 available successful comparison bodies are checked. The two before refusals passed per image. Frame/Owner/ELF bodies are not independently fetched, and all54 indexed reports remain unread.

The original shared-leaf case27 expects version0 for both gradients and was not reached here. Simply reversing the one-call out-of-place change restores the exact original775ed source, which previously failed case27; it is not a new repaired aggregate. The [root-seed ownership source](../continuation/f64_root_seed_ownership_v1/SOURCE-CHECKPOINT.md) is published at177c3e8. It restores the ownership-aware leaf merge and adds implicit root-seed Storage to the existing exclusion with two pure instructions. Root and peer source reviews passed; actual original28/46 execution and all comparison conditions remain required. Installation was skipped. The fixed actual oracle wheel buildd0f2 remains distinct from frozen source semantics31a and from the pending exact-source CPU build.

### Actual CPU dependency failure and successor

The [retained actual precursor](../continuation/pytorch_canonical_wheel_metadata_oracle_v1/observed-precursor.json) contains the complete original failure,1,428,217-byte build report, source summary and original parent run/read records. The source gate completed38 canonical materializations and144,324 files across62 repositories (2,464,659,594 bytes). All237 original source/dependency process records remain retained. The successful dependency download produced25 wheel files; distribution-metadata selection then raised `one complete wheel distribution metadata`. The original report does not identify the first failing wheel or its metadata members. CPU compilation and Torch execution were false.

The [minimal successor](../continuation/pytorch_canonical_wheel_metadata_oracle_v1/README.md) requires exactly one root-level `.dist-info/METADATA` while still reading and CRC-checking every nested member. The4 MiB collected-metadata bound, original complete wheel hashes, dependency versions, source commit, all process deadlines and complete stopped reader remain unchanged. Only one of37 top-level functions changes behavior;29 complete inputs (2,926,618 bytes) and an independent nine-unique-body peer review support the static change. Actual closure requires the new run to pass.

### Actual portable775ed wheel run

[Run51700756066](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51700756066), job159821323608, completed all11 original phases successfully. The complete retained terminal contains115 whole UTF-8 bodies,12 whole binary bodies, three indexed large reports and six absent failure-only files. It records a29,715,231-byte wheel with25 members, a fresh offline installation and the same16,232,448-byte775ed native image. Both original and relocated groups of three public forward/backward examples passed. The [complete independent observation](../continuation/actual_collector_terminal_recovery_v1/actual-wheel-v806/complete-observed-finding.json) and root replay pass2,168 checks across29 fixed whole inputs (2,301,677 bytes). All17 supervised stop receipts,108 compile/link records,25 wheel/28 installed-file manifests, six full cases and222 full request/response frames are checked. The three cases produce loss/gradient4/[4] (F32),6.25/[3,-4] (F64),13/[-6,0,4] (selected F32). Six pairs of complete binary streams and three JSONL pairs are byte-identical before and after relocation. The three indexed reports remain unread; ZIP/native/member bodies are bound through complete original records, not separately downloaded. The original smoke does not observe eight Owner tables being zero, so that qualification is not added. These facts do not transfer qualification to F64, power, the integrated profile or the exact31a oracle.

### Actual installed public Heaviside result

The [complete observed result](../continuation/actual_collector_terminal_recovery_v1/actual-results-v776/root-complete-observed-results.json) binds [run51696693467](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51696693467), job159807995699 atd0c8da9. All ten original phases passed. The parent execution and separate stopped readback report52 original reference/native cases,104 public method/function calls and four original continuations after shape refusals. The SOURCE19 controls and original three installed examples also passed. The native process completed2,160 frames, exited zero and reached clean EOF without cleanup errors or automatic retries.

Root read145 complete UTF-8 bodies,117 indexed bodies and five absent failure-only files from the one retained terminal capture. Of52 case extractions,42 complete bodies were available:80 successful public results, four shape refusals and four continuations. The independent reader verifies all nine metadata fields, signed I64 output bytes directly from observed storage/geometry, fresh versions, recorded eight-table zeros and17 whole supervised runner records. All1,356 checks pass. Ten case bodies, the large complete reports, compressed Owner bodies and frame files remain indexed. Exact integer decoding preserves423 case and234 metadata tokens, including INT64_MAX strides. The observed image remains the old775ed image; this does not qualify the later F64 fix, power, integrated source or exact31a oracle.

### Actual installed775ed result

The [complete observed result](../continuation/actual_collector_terminal_recovery_v1/actual-results-v697/root-complete-observed-results.json) binds [run51695040023](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51695040023), job159802519830 at e088d2e. All five original phases passed. Actual CPython executed21 SOURCE controls. Each cold build compiled53 units and linked without object reuse; all54 processes per build exited zero with complete streams. Both16,232,448-byte native images have SHA256 `12f94033793691e11d306dc612d022b6a033b2723906070bb98ed9307b15c22a`. The source retains4,230 functions,43,453 blocks,199,759 instructions,22,463 external calls,45 original object identities and all14 limits.

| Original installed case | Input | Actual loss | Actual gradient |
| --- | --- | --- | --- |
| F32 square-sum, default backward | [2] | 4 | [4] |
| F64 square-sum, default backward | [1.5, -2] | 6.25 | [3, -4] |
| F32 square-sum, selected leaf | [-3, 0, 2] | 13 | [-6, 0, 4] |

Each case passed its13 functional checks, completed its original transport, and closed its session. Root independently checked loss and gradient bytes against exact finite values. The capture preserves71 whole UTF-8 bodies and6 whole binary frame files; two larger bodies are indexed and three failure-only bodies absent. The [byte-preserving decoder](../continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js) retains all original part/whole checks and exact base64 binary round-trips.

Actual Torch was not executed in this job. The original28-case None workload, F64 repair2c1c, pow36fe and integrated successor retain their own execution gates.

### Published pow source-producer correction

Producer05bc directly compares complete three-field identities with mixed source71 records:60 entries have bytes/SHA256 and11 also have Git blob identity. Both maps therefore fail equality. The published7b54/fc1a successor preserves the exact71 paths and all originally fixed fields, including11 Git identities, using each record's original field set.

A second failure is the client inverse: the generic replacement helper rejects a target already present inside its source, while all three following fragments contain prior. The successor requires a unique complete following fragment and verifies replacement restores the complete before-file identity. The published real Python SOURCE run/read entry exercises both corrected paths, records the original producer's rejection and all three original inverse rejections, and compares all85 complete outputs. Original437 scalar and9 public route controls remain fixed. The actual SOURCE and independent Python readback job completed successfully. The [complete observation](../continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/complete-observed-finding.json) and root entry replay pass6,012 checks/25 whole inputs/2,730,762 bytes. All71 source and14 client outputs, original437 scalar SOURCE observations, nine public SOURCE routes, eight command and eight fill observations are checked. Five complete supervised processes stopped cleanly. The original SOURCE and recovery report bytes remain INDEX_ONLY; complete parsed SOURCE values are retained in the whole independent source-read report. HIA compilation, native and Torch execution remain false.

The independent integrated profile combines three complete HIA function deltas and both public operator interfaces. The [latest main boundary report](../continuation/main_default_refresh_v2/main-d32a955-source-and-merge-boundaries.json) confirms default main remains800 functions/15 units at d32a955. Future combination with the separate F32 parent64-unit package gives a65-unit union, beyond the fixed64-object bound; that combination needs explicit unit allocation and complete source/client composition.

The [next main increment](../continuation/main_default_refresh_v2/main-751a9cb-namespace-increment.json) reaches751a9cb through9 commits and126 added paths confined to a separate NLL field/role/CFG capacity capsule and its CI. Default source, builder, clients and Makefile are unchanged by this increment. Its README reports4,096 bytes of independent image savings; root read the complete README, lock and source index without reproducing that build or adding its savings to another image.

The [following main increment](../continuation/actual_collector_terminal_recovery_v1/actual-results-v779/main-bitmap-cfg-increment.json) reachese452f25 through eight commits and92 changed paths:86 files in a separate F32 leaf bitmap/CFG capacity capsule, one workflow and five documentation files. Default runtime source, builder, clients and Makefile are absent from that complete changed-path list. Root read the complete lock, README and source index (106,818 bytes). The index reports sequential executable savings of4,755 bytes and image savings of4,096 bytes within its own frozen parent; its final image is16,773,120 bytes. Behavior qualification and the cumulative capacity blocker remain false/open. These savings are not added to the separate NLL or integrated profile images.

The integrated producer and functional adapters are published ated14079 and6182314. The three complete HIA function deltas remain fixed; the pow function changes parameter and entry names while preserving the typed ABI. The actual two-job workflow at11d3efe independently builds and reads the same integrated source and final14 clients in each job, preserving the original F64 and Heaviside workloads and320/285-minute limits. Root completed1,275 F64 component checks,1,718 Heaviside component checks and1,331 combined workflow checks. A pre-publication BASE3 child-context error was corrected in the Heaviside installation reader; both complete before-images remain retained. The new jobs are queued and have their own receipts and qualification.

### Newly observed GC/Saved result on the old775ed source

The [complete retained result](../continuation/actual_collector_terminal_recovery_v1/actual-results-v677/root-complete-observed-results.json) belongs to run51689602468/job159784511683 at804ce96. Original506 and experimental86 SOURCE outputs pass, and both cold executables retain the exact9dbc7e80/12f94033 identity. Both native None-family workers reach the original complete-result comparator and fail. The complete native-a report inventories case00 through26; case27's actual comparison body remains unavailable. Both after transports complete1,622 frames and both independent inputs transports complete4,265 frames, with exit0 and clean EOF.

The complete native-a parent report records the original before2 and independent inputs35 stopped-readback passes. The detailed16,962,069-byte inputs report is indexed in this capture; native-b's full parent report is also indexed. Both dtype workers report their original finite166-domain result within168 cases; the two float-to-I64 cases remain unqualified, and each13,367,836-byte detailed dtype report is indexed. These exact producer results are retained without reconstructing unavailable bodies. The original overall native result remains failed.

Both failed-worker readers also retain a secondary error in the old source-stage clock-control comparison. The new explicit F64 profile uses its own complete producer/reader entry. This old775ed result does not execute or qualify the new2c1c candidate. The [exact terminal metadata](../continuation/actual_collector_terminal_recovery_v1/actual-results-v677/exact-terminal-metadata.json.complete-manifest.json) preserves every original integer lexeme across complete immutable parts.

## Earlier implementation increments and retained results

The explicit source profile, Python installation and public functional examples are published. The profile [build/read entry](../tools/current_operator_profile_v1/README.md) binds source775ed,53 modules,14 client files and the actual two-cold executable receipts. Its installed session factory always supplies the recorded executable SHA256.

| Commit | Delivered change | Actual execution |
| --- | --- | --- |
| [98ba44a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/98ba44af35dae26161f2ac15c8a343830569d734) | Explicit build/read CLI, private complete14 Python loader, installation and three public functional examples | Profile execution below is pending |
| [713c514](https://github.com/TrillionniumFoundation/HeptaTorch/commit/713c51499099bf5d2209ba3aa19365e7ec48bbf2) | Public I64 Tensor.heaviside and top-level heaviside, three client files,789 added bytes,11 unchanged files | Actual public-interface qualification pending |
| [8f853fc](https://github.com/TrillionniumFoundation/HeptaTorch/commit/8f853fcfaab618faceb5005a02acc8ee438b32ed) | Independent installed Heaviside client variant over the same complete base build | Actual run51696693467 succeeded; producer/readback report52/104+4, with42 complete cases independently reread |
| [90667ce](https://github.com/TrillionniumFoundation/HeptaTorch/commit/90667ce991696cf36b35d2a80a6d40995689ee57) | Complete GC53 cold success and both actual native failures retained | Three terminal jobs captured once;291 root consistency checks |
| [e088d2e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/e088d2efdb3632166eb69e0a18c58c653b656016) | Explicit build/install CI, five Makefile targets and usage documentation | [51695040023](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51695040023) /159802519830 succeeded; two cold builds,21 SOURCE controls and three installed native examples |
| [c5130ee](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c5130ee15f63e90ffa5fc48158ce035e9aaffb65) | Installed public I64 Heaviside:52 original groups,104 method/function main calls plus4 original continuations, complete metadata and cleanup comparison | Actual run51696693467 succeeded; root's complete-case scope is42/52 |
| [d0c8da9](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d0c8da938b08c36d0ff547a9e0c86bf62595d744) | Independent actual installed Heaviside workflow over one base profile build | [51696693467](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51696693467) /159807995699 succeeded; complete captured evidence is retained |
| [b20e956](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b20e956ef59bebc67a0520e0a4d0737299ae92ea) | Complete native wheel exporter and installed package reader; original three public examples adapted to the bundle factory | Actual export, offline installation and three relocated native examples passed in run51700756066; restricted to775ed |
| [28ed6c6](https://github.com/TrillionniumFoundation/HeptaTorch/commit/28ed6c610f4a87d34d034b544b1e950cd965ff95) | Whole frozen-source CPU checkout failure and stopped evidence retained | Source inventory failed before CPU compilation |
| [1a10961](https://github.com/TrillionniumFoundation/HeptaTorch/commit/1a10961ac27f73c7081cc21e97758905292563fb) | Preserve original worktree bytes and materialize exact raw Git objects before frozen-source CPU build | [51699387761](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51699387761) /159816855004 failed at dependency metadata selection after complete source materialization; successor1031cc3 published |

The [profile integration](../continuation/current_operator_profile_v1/READY-actual-profile-workflow.json) has370 root-replayed hosted checks across90 whole inputs (19,723,626 bytes), with the complete sealed finding reproduced. The workflow checks74 runtime files and preserves76 current plus68 retained checkout paths. It performs actual Python SOURCE, two cold builds, complete read, installation and three finite public examples: F32 square/sum backward, F64 square/sum backward and selected-leaf F32 backward. Hosted replay does not execute those examples.

The [Heaviside installation](../tools/current_operator_profile_v1/python/heptatorch_variants/README.md) keeps explicit source_profile and client_variant identities. Its root replay matches280 checks across84 whole inputs (19,011,194 bytes). It materializes only two facade files,14 clients and complete base receipts; it reuses the base build. Only untracked same-session I64 Tensor/Tensor calls are exposed. Actual SOURCE19 and public Heaviside producer/readback passed in run51696693467, with the independently retained scope reported above.

### Actual combined GC53 two-cold success

[Run51683401148](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51683401148), job159764032477, succeeded for exact source775ed. Root retains the [complete1,022,905-byte cold report](../continuation/actual_collector_terminal_recovery_v1/actual-results-v593/gc53/complete-cold-report.json.complete-manifest.json), both original complete build reports and the stopped reader. Both builds completed54 compiler/linker processes with exit0 and complete streams. All57 product identity pairs match; each build reports45 unchanged original objects and22,463 physical relocations.

Both images are16,232,448 bytes, Git blob9dbc7e80f844263fed71c921310b8ba962dbfa5e, SHA25612f94033793691e11d306dc612d022b6a033b2723906070bb98ed9307b15c22a. The result establishes SOURCE and compilation of775ed; this job does not execute its public numerical API. Capture availability is45 whole,21 indexed and3 missing roles.

### Actual Saved backward successor:27 complete cases, final case fails

[Run51684621468](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51684621468), job159768054347, first passes both original None-refusal cases. Complete after cases00–26 equal all four original comparison fields from the actual fixed Torch reference and each completes the existing eight-table-zero cleanup. They contain45 completed backward attempts:33 successes, eight released-graph refusals and four Saved-version refusals.

Case27, float64/shared-leaf-add-mul, reaches the original complete-result comparison and fails. Its actual comparison body was not written before that old assertion, so the specific numerical or metadata mismatch is not observable from this capture. The original reference requires x=2,z=3,y=x*z+x=8,dx=4,dz=2 and first public gradient versions0. Root retains the failure, reference and previous complete case. The after process completes1,622 of1,622 frames, exits0 with clean EOF and no cleanup errors. No complete second-image native case result is available.

The candidate repair is now published atd8bfcfd. Internal temporary F64 gradient accumulation may increment a version before first public gradient publication; the new source uses an out-of-place internal sum and preserves existing public-gradient accumulation. This explanation remains a source-derived hypothesis until the original28-case execution observes the new source. The new worker writes complete actual and expected comparison objects before retaining the original assertion.

The exact [root observed results](../continuation/actual_collector_terminal_recovery_v1/actual-results-v593/root-complete-observed-results.json) retain all three complete terminal capture descriptors. Saved availability is124 whole,14 indexed and49 missing roles; failing case27 is not reconstructed. Complete Torch reference uses actual wheel buildd0f2af8b66b20da4baa50644c0cd3f887a2eae2e; frozen source31a remains separately identified.

## Earlier published execution increments

| Commit | Change | Complete hosted review | Actual run / job |
| --- | --- | --- | --- |
| [4a96625](https://github.com/TrillionniumFoundation/HeptaTorch/commit/4a9662518b6ddef91b495ff7fdcce47b7fffc923) | Unified GC SOURCE, original506 plus new86 outputs, and two53-module cold builds | 4,223 checks;356 whole inputs | [51683401148](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51683401148) /159764032477 |
| [d76ed5a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d76ed5a918b01ece71c80b03589feb2c1cc842cd) | Unified acb9 ordinary None, selected inputs and dtype native entry; independent dtype can continue when another worker fails and admission/stop checks remain valid | 7,613 checks;538 whole inputs | [51684047578](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51684047578) /159766167295 |
| [3a4c38a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/3a4c38a1300e04fd9e7c976dd2978bbba5b28d62) | Exact Saved error-channel binding and ordinary GC successor caller | 2,802 checks;236 whole logical inputs | [51684621468](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51684621468) /159768054347 |
| [804ce96](https://github.com/TrillionniumFoundation/HeptaTorch/commit/804ce960a9cb0cce07cdc6f1fa599902dd3560de) | Unified GC plus exact Saved ordinary/inputs/dtype native workflow; original506 and experimental86 remain separate | 3,742 checks;576 whole inputs | [51689602468](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51689602468) /159784511683 |
| [804ce96](https://github.com/TrillionniumFoundation/HeptaTorch/commit/804ce960a9cb0cce07cdc6f1fa599902dd3560de) | Exact frozen31a CPU source acquisition/build/install/identity entry | 187 checks;30 whole logical inputs | [51689602483](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51689602483) /159784511507 |

The first three runs are now terminal: GC53 cold succeeds, the acb9 native entry fails during startup and the exact Saved successor fails on its final F64 case. Their complete results are recorded above. The804ce96 GC/Saved job has now completed with two preserved native-family failures; the exact current results are described in the latest section. Its frozen-source CPU companion failed during the initial whole worktree inventory; the complete observed evidence and independent successor are recorded below. Hosted reviews and actual execution results remain separately identified.

A subsequent [complete caller/input inspection](../continuation/actual_collector_terminal_recovery_v1/actual-results-v545/native-bootstrap-key-mismatch.json) found a definite startup fault in the published acb9 native entry: the runner reads `original_native_qualification_transferred`, while its complete input supplies only `original_numeric_qualification_transferred=False`. The old files stay immutable. The published GC successor corrects this binding while preserving the exact False requirement and checks137 literal field accesses against its whole fixed inputs. Run51684047578 now fails at that exact key in bootstrap line588 with exit1. Root retains the complete original traceback. Its native workload does not start; its acb9 cold stage succeeds. Capture availability is36 whole,31 indexed and844 missing roles.

## Actual unified acb9 SOURCE and cold result

[Run 51674285679](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51674285679), job 159733989011, head`1256732d6a15ddc3539870000ade6311878d3131`, completed successfully. SOURCE retains506 outputs,1,438 metadata observations,400 Owner controls,108 None observations,64 selected-input observations,12 ordering observations,277 clone observations,558 dtype observations,1,837 four-family observations, six input mutations and three ordering mutations.

The exact source`acb9c81374c381fb501c94d8c0e1ac1af58df435` is14,662,417 bytes with4,230 functions /43,415 blocks /199,420 instructions and53 modules. Each build performs54 tool processes; the stopped reader records108 stopped tools and114 complete product instances. Root compares all57 product identity pairs, both complete outer supervisor receipts and all four original stopped phases. Each build verifies46 original objects and22,398 physical relocations.

Both images are16,199,680 bytes, blob`0213778d20f051c5c9510cfc006b8a416adf25ad`, SHA256`3d863310238046b0f9f67cf768cc05b611a370567c413d27638033c489da2fff`. This differs from the earlier reachable-inputs image`86105f...`; no image qualification transfers.

The [observed result](../continuation/actual_collector_terminal_recovery_v1/actual-results-v538/root-complete-observed-results.json) binds the whole1,359,466-byte cold report, its [complete parts](../continuation/actual_collector_terminal_recovery_v1/actual-results-v538/unified-cold/cold-report.json.complete-manifest.json), and the48,170-byte stopped reader. Capture availability is35 whole /23 indexed /2 missing roles. Original build-report bodies and outer source/cold/workflow readbacks remain indexed; root does not claim to possess those missing bodies or the binary products. This is SOURCE/compilation evidence; application and Torch execution are false for this run.

## Earlier experimental GC backward result

[Run 51675292568](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51675292568), job 159737247440, head`270477bd1f55038c3b803d6b1f40c8b9ce949fc5`, executes CPython, Torch and the experimental52-module HIA image. Its whole94,081-byte before report passes both original None-refusal cases without a retained failure.

Six whole after-case files then pass the original reference comparison. Root also compares every recorded comparison field except the backend-specific status label. These are F32 implicit/explicit seed cases with default,False andNone retention arguments. Every case records an actual public audit with all eight Owner tables zero.

The first image later fails the old verifier: the original trace contains F32 `NativeError status10` for released Saved data while the old predicate required5. Overall failure remains preserved. The after transport records287 attempted/completed responses, clean EOF, exit0 and no cleanup errors. The after-report and frame-stream bodies remain unavailable; frame fields in transport are reported identities only. Six completed cases do not establish the full28-case/46-backward population. The planned second image has no complete observed case result here.

The published successor checks the original two channels exactly:

| Fixed case domain | Original response contract | Released Saved | Saved version |
| --- | --- | --- | --- |
| F32 scalar-square | opcode57; atomic nonzero status; empty response rows | 10 | 6 |
| F64 scalar-square | opcode58; transport0; one complete32-byte four-u64 payload | payload5 | payload6 |

Only the worker prefix and whole error-validation method change. Original HIA, client, reference,28/46 population, two before refusals per image, post-error state observations and eight-table-zero checks remain fixed. The caller retains all195 original dependencies plus five new files:200 files /117 Python /10,945,499 bytes. Checkout remains202 current plus68 retained paths, with187 output roles, a single2MiB console budget and all original stage limits.

The [complete observed result](../continuation/actual_collector_terminal_recovery_v1/actual-results-v538/root-complete-observed-results.json) contains140 root consistency checks across the cold and GC captures. GC availability is104 whole /13 indexed /70 missing roles. The exact original failure and all unavailable-body boundaries remain explicit. The exact Saved successor has now executed; its27 complete cases and final F64 comparison failure are recorded above.

## Source configurations and unified integration

| Configuration | Aggregate | Functions / blocks / instructions | Modules | Actual state |
| --- | --- | --- | --- | --- |
| Corrected reachable backward inputs | `71ece...` | 4,230 /43,413 /199,405 | 53 | SOURCE/two-cold pass; before/after/inputs fail Owner cleanup on both native images |
| Ordered operator/input union | `acb9c813...` | 4,230 /43,415 /199,420 | 53 | SOURCE/two-cold pass; old native entry fails before workload at a configuration key |
| Experimental empty-page baseline | `d34e2b86...` | 4,211 /43,237 /198,838 | 52 | SOURCE/two-cold pass; exact Saved successor passes before2 and after27, then final F64 shared-leaf comparison fails |
| Combined operator/input/empty-page | `775ed658...` | 4,230 /43,453 /199,759 | 53 | Actual SOURCE/two-cold, three installed examples and Heaviside producer/readback pass; original GC/Saved None-family comparison remains failed |
| F64 leaf-gradient version repair | `2c1c...` | 4,230 /43,453 /199,759 | 53 | Complete source/native/Python adapters published; both actual images fail case14 at gradient version0 versus1; complete original comparison bodies retained |
| F64 root-seed ownership candidate | `273f247f...` | 4,230 /43,453 /199,761 | 53 | Complete source and producer published; original two-image28/46 run51728858613 queued |
| I64 tensor power source | `36fe5921...` | 4,230 /43,460 /199,784 | 53 | Actual Python SOURCE and independent readback succeeded; complete observation6012/25/2730762 independently replayed |
| Integrated F64/Heaviside/power | `a2bc0a6b...` | 4,230 /43,460 /199,784 | 53 | Complete source/adapters and two actual workflows published; both jobs queued |

The combined775ed source changes only aggregate,unit28 and manifest; other4,229 functions and52 units remain exact. Its build contract requires45 original objects and22,463 external/physical relocations. Original acb9 must keep its distinct46-object/22,398 contract.

The [GC plus Saved shared admission/adapters](../continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/READY-native-admission.json) are published. The [unified caller](../continuation/current_operator_inputs_union_v1/empty-page-saved-native-workflow-v1/READY-actual-gc-saved-native-workflow.json) is now published at804ce96 in a separate namespace. They must read original506 and new86 SOURCE outputs separately, preserve actual parent job/root/scope fields and strict child BASE3 environments, and perform complete parent admission plus worker readback after each native child. Selected-input mode1 classification remains independent of ordinary57/58 Saved binding. Existing workloads remain35 selected cases /57 steps /48 backward attempts and168 dtype cases.

## Remaining full rewrite gates

| Gate | Current formal status |
| --- | --- |
| `module-abi` | IN_PROGRESS |
| `storage-lifetime` | IN_PROGRESS |
| `dtype-layout` | IN_PROGRESS |
| `native-schemas` | IN_PROGRESS |
| `views-mutation` | IN_PROGRESS |
| `autodiff-transforms` | IN_PROGRESS |
| `frontend-dispatch` | OPEN |
| `neural-networks` | IN_PROGRESS |
| `optimizers` | IN_PROGRESS |
| `rng-determinism` | IN_PROGRESS |
| `serialization` | OPEN |
| `accelerators` | OPEN |
| `distributed` | OPEN |
| `compiler-export` | OPEN |
| `data-pipelines` | OPEN |
| `platform-packaging` | IN_PROGRESS |
| `final-integration` | OPEN |

The next numerical target is complete ordinary GC backward on both images, followed by unified GC/inputs/dtype execution. Higher-order autodiff, all native and derivative declarations, complete frontend dispatch, serialization, accelerators, distributed execution, compiler/export, data pipelines and final integration remain open work. Selected passing workloads do not close these gates.

The original [exact frozen-source CPU oracle entry](../continuation/pytorch_frozen_source_oracle_v1/READY-exact-frozen-source-oracle.json), published at804ce96, completed checkout and then failed during the first whole source inventory. The [complete observed finding](../continuation/actual_collector_terminal_recovery_v1/actual-results-v638/frozen-source/root-observed-finding.json) retains the whole372,642-byte terminal, original failure,101,451-byte report and114,637-byte stopped readback. All14 subprocesses stopped; CPU compilation and Torch import had not begun. The original assertion did not record the mismatching pathname, so its precise byte difference is unknown.

The independent [canonical source successor](../continuation/pytorch_canonical_source_oracle_v1/README.md) at1a10961 first retains any differing checkout file in full, reads its exact raw Git object, materializes those bytes in the fresh pre-build checkout and re-applies the original strict tree comparison. Post-build checks never correct files. All original source identities, recursive Gitlinks, build settings and budgets remain fixed; the complete original worktree/Git/process records are independently reread. Its22-file/6-Python input includes the original12 official fixtures and the frozen `.gitattributes` as a thirteenth fixture. Run51699387761 completed38 canonical materializations and the full144,324-file/62-repository source inventory, then failed at dependency wheel metadata selection before CPU compilation or Torch execution. The explicit metadata-selector successor1031cc3 has its own queued run51718288865. The old wheel commitd0f2 and frozen source31a remain distinct.

## Default runtime and explicit profile integration

The [fixed main observation](../continuation/actual_collector_terminal_recovery_v1/actual-results-v560/main-default-source-observation.json) uses commit`9a1634e25a72a21d4c7d36a80c931d545762b58d`. Its default manifest remains `current800_public_f64_view`:800 functions /10,318 blocks /38,309 instructions in15 units. The default manifest is distinct from the larger independent candidates.

The [complete finite Saved comparison](../continuation/main_saved_release_source_comparison_v1/peer-main800-saved-release.json) reads nine whole units,42 complete functions and the relevant complete clients. Default public backward uses57, requires an exact bool for retention, has no inputs keyword and no F64-to58 route. Both default native57/58 admit dtype0 only; direct58 retains the F32 payload10/6 channel. These facts are not the unified candidate's F64 payload5/6 domain.

The explicit `operator-inputs-gc-775ed` build/install entry is now published at98ba44a and its actual CI at e088d2e. It binds the complete source,53 modules,14 client files and actual two-cold receipts. Every installed session supplies the exact expected native SHA256. The separate I64 Heaviside client variant is published at8f853fc. These original profile installations retain their repository, profile and retained-source locations. The new [portable wheel exporter and reader](../tools/current_operator_wheel_v1/README.md), published atb20e956, bundles the selected native executable, all14 unchanged clients, the original private session factory and whole build provenance. It validates the complete source profile before and after export, then reads only installed members at use time. The wheel has25 members and a CPython3.12/Linux x86_64 tag. Actual export, fresh offline installation and both original and relocated groups of three public examples passed in run51700756066; the complete observation and its exact scope are recorded above. Default800 and the independent profiles retain their own qualification.

## Earlier retained actual results

| Execution | Result and scope |
| --- | --- |
| Union [51659395819](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51659395819), `de2c789` | Two52-module builds pass:106 tool processes,112 products,56 matching pairs,48 original objects and22,179 physical relocations each. Application/numeric qualification false. |
| DType [51649593388](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51649593388), `a07fa36` | Three-cold/reference168/public candidates pass;166 finite numeric observations and42 Owners per candidate. All336 reference before/observed files retained; large public readbacks remain indexed. No target-source/wheel-equivalence or public-input-creation qualification. |
| Integer/Heaviside [51653391162](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51653391162), `8584610` | All102 whole cases /235 actions retained:215 successful logical byte strings match Torch snapshots, twenty atomic refusals retained. Public Heaviside API and Bool-clone qualification remain false. |
| Unified SOURCE [51665563505](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51665563505), `c8f0f10` | CPython SOURCE passes506 outputs,1,438 metadata checks and400 Owner controls; no HIA execution. |
| Backward reference [51665563411](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51665563411), `c8f0f10` | All35 whole cases match the original reference:48 attempts,41 successes, three Saved-version, two released-graph and two requires-grad errors. |
| Original native [51665563522](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51665563522), `c8f0f10` | Bootstrap fails after Python preflight: old core-byte constant is fifteen bytes stale. Subsequent entries and their observed results are reported separately above. |
| Original unified cold [51665563536](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51665563536), `c8f0f10` | SOURCE passes; builder refuses public_backward_inputs_v1. Whole78-byte stderr and798,188-byte cold report retained. Inner build/process reports remain indexed; no borrowed exit code/timing. |

Evidence: [v422](../continuation/actual_collector_terminal_recovery_v1/actual-results-v422/root-complete-observed-results.json), [v442](../continuation/actual_collector_terminal_recovery_v1/actual-results-v442/root-complete-observed-results.json), [v456](../continuation/actual_collector_terminal_recovery_v1/actual-results-v456/root-complete-observed-results.json). Results stay bound to their individual source and image identities.

## Recovery and evidence

The [v121 overlay](../continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v121/overlay.json) retains96 closed completed-job budgets,156 closed legacy runs,112 fixed job specifications and all27 capture descriptors. Its [self-contained bootstrap](../continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v109/bootstrap.json) restores complete-part readers, strict metadata handling and publication helpers after a hosted runtime reset. The current reset was recovered from immutable blobs and the actual branch ref without any repeated closed log or artifact GET. Read the current ref and prove checkpoint ancestry before writing; never replace a newer head with an old checkpoint head.

Original terminal and tool-wrapper streams are retained through complete immutable parts. Exact metadata preserves original JSON and decimal integer lexemes; unsafe nanosecond values must not be inferred from the older ordinary-JSON index decoder. Closed logs and artifacts must not be requested again. No periodic continuation automation is used.

## Integrated root-seed source and original workflow paths

The complete [integrated SOURCE package](../continuation/integrated_root_seed_source_v1/READY.json) is published at 77d371e. Its 86c827 aggregate combines the corrected root-seed ownership path with the existing I64 power/Heaviside source, preserving 4,230 functions, 43,460 blocks and 199,786 instructions. The entire 21-part aggregate, unit18 and manifest reconstruct exactly. Both complete predecessor inverses, all source mapping shapes, client14 identities and original builder limits remain explicit. Root's 250,013-check replay equals the sealed finding. The separate 496-check peer confirms the two changed F64 functions relative to the old integrated source; one internal call is restored to the four-argument ownership-aware path. No runtime qualification transfers from earlier source images.

The [legacy trigger-only package](../continuation/legacy_native_workflow_paths_v1/READY-trigger-only.json) is published at 8812648. Only three on.push.paths lists change. Root fully replayed 6,188 checks over 691 complete path versions/641 distinct bodies, and compared the current source graph against a338: six complete root subtrees and 77 specific paths are unchanged, covering 1,037 declared dependency paths. All original jobs, steps, branches, workflow_dispatch, concurrency, time limits and acceptance conditions remain byte-identical. Self-path triggers stay enabled. No cancellation API was called; original server concurrency behavior remains in effect.

The publication registered original broadcast run 51730739684/job 159918925463, view44 run 51730739663/job 159918925123 and dependent lazy-Adam run 51730739750/job 159918925520, all queued at the recorded read. The combined 51730739643 run is pending with no job yet. These are ordinary existing jobs, not new test populations. The old integrated 51713476124 jobs are now in progress. The new standalone F64 root-seed 51728858613, corrected CPU 51718288865 and main F32 export 51719462207 remain queued at the same recorded read.

The explicit 86c827 producer is being finalized with 118 runtime files/48 Python/24,697,305 bytes, retaining every original 111 runtime input and 68 retained descriptors. Its 839-check limited independent interface review is complete. Root has already replayed the two original functional adapters: 2,175 checks/239 whole inputs/48,188,819 bytes, equal to the sealed finding, with the original F64 28 cases/46 attempts and Heaviside 52 cases/104 attempts unchanged. Producer and adapter final publication and their two-job workflow remain pending; no CPython, HIA, Torch or native execution for 86c827 is claimed by these hosted reviews.

## Exact frozen CPU oracle integration budget

The canonical CPU job remains354 noncheckout minutes within its360-minute job cap, with original parent run/read limits18,000/1,200 seconds. The [portable exact31a consumer](../continuation/pytorch_portable_source_oracle_v1/README.md) is published ate2822e9. It admits the real successful original producer artifact and24-path source checkout, verifies the whole archive and all members/provenance, and creates a fresh offline environment. Actual source-wheel qualification remains pending the real canonical CPU job and artifact.

The consumer run/read API has nine parameters. Both require the genuine current consumer job/root and isolated CPython environment. A future pow parent must perform full portable reads in that parent domain; neither the Torch site-enabled reference child nor the BASE3 native child can impersonate it. The portable pow successor preserves37 recipes times three public forms and the original numerical, version, Owner and stop checks.

| Required phase | Original limit |
| --- | ---: |
| Integrated HIA profile preparation |4,200 seconds |
| Portable exact31a installation |4,200 seconds |
| Initial portable full READBACK |2,400 seconds |
| Pow functional parent |7,800 seconds |
| Pow complete stopped read |4,200 seconds |

The initial2,400-second read is a real prerequisite: installation does not create that complete READBACK. The completed parameterized controller uses two independent OS preparation processes, preserving HIA4200 seconds and portable installation4200 plus initial read2400 seconds, followed by original power7800 and read4200 seconds. Its guarded path is18,810 seconds; the controller uses18,900 plus30 seconds grace inside a316-minute step. Explicit checkout, parallel acquisition, preflight, emission and upload allocations give357 minutes within360. Root has now completed the original entry replay after restoring every required whole body:1,032 checks/236 whole files/44,113,363 bytes, exactly matching the sealed finding. The original package retains its old consumer. The [explicit metadata successor](../continuation/i64_tensor_power_v1/portable-metadata-workflow-v1/READY-manual-controller.json) is now published atab8d39c and binds the new fd281/d4b634 producer,9b42/b944 consumer and unchanged integrated HIA source. Its181-file/88-Python runtime retains every original163 controller dependency, plus the independent68 retained source files. Root replay passes2,605 checks over260 whole records and equals the complete sealed finding; an independent54-record interface review also passes. The [actual launcher and workflow](../continuation/i64_tensor_power_v1/portable-metadata-actions-v1/READY-actual-workflow.json) are published at153632a. Their six stages use7/24/6/316/1/5 minutes, totaling359 within360, including setup, acquisition, process stopping and full readback envelopes. Original inner installation/numerical/read caps remain unchanged; the earlier357-minute controller plan remains historical. Root's997-check/273-input replay equals the sealed finding. A successful actual CPU producer selection remains absent.
