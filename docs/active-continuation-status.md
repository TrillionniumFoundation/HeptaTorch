# HeptaTorch 持续 HIA 重写：当前实际状态

## 当前出口

分支为 `hia/continuation-20261215`，本记录之前的提交为 [4ca614b4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/4ca614b4119734ed75d8e155d54493564466b98d)。完整验收仍为 **HOLD，17门尚无PASS**。2590条native声明和688条derivative声明不作为全量兼容完成率。

已发布SOURCE为4396函数／44792块／208963指令／64单元／24239外调。聚合Git `088b1cb3d951fc93d68838833d61f07f25dc2bac`，15383901字节，SHA-256 `960ae921ceee31fa92337971c1e204b7643c096232d3e1c4b5aefeea67401ae2`。Pool rank4后继已通过作者与root完整复放：33533检查／536完整对象／79349402字节，封存结果逐字一致。本次发布包含完整生产器、所有原29件胶囊和根复核结果。

## 最新推送

| 提交 | 完成内容 |
| --- | --- |
| [b1a8f4a1](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b1a8f4a1be849ae369292712048a41052eb38ee1) | 剩余九组CFG收敛：根56295检查／453完整对象／75345560字节。 |
| [00eb59ad](https://github.com/TrillionniumFoundation/HeptaTorch/commit/00eb59adf7eefd01121137676e08975e85964149) | Conv mode→post-mode：根37616检查／502完整对象／78090332字节，完整复放逐字相等。 |
| [ce5f8ef1](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ce5f8ef1269ecc3fbf828265dd2b190729c398c2) | 同一2MiB通道的完整gzip报告：根9180接线检查＋611组件检查，同行322项接口检查。 |
| [3f3bfcf4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/3f3bfcf4dc4f216644043c80c78cd2980b1d6627) | 原combined完整失败日志、8段完整可见traceback及精确新作业登记。 |
| [6df7a467](https://github.com/TrillionniumFoundation/HeptaTorch/commit/6df7a4676c418e44a5a185efa1a9a8c16ef079c6) | 4393链接失败的完整工具源码追溯：根1492检查／29完整原件／4735657字节。 |
| [5644be61](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5644be613ab5974d246759bd6fe4991edbc94879) | Pool rank4完整SOURCE：根33533检查／536完整对象／79349402字节，完整正逆及所有原接口保持。 |
| [5929f843](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5929f843923d06ba406b0e0f705c3e3425880dfe) | 原reference进程身份诊断及469字节SOURCE记录补丁，原断言完整保留；尚未接线执行。 |
| [ea57b395](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ea57b395412e3368c4c775636e830fbec33a5513) | 五组F32胶囊的完整函数定位，根1356检查／74逻辑原件／4124030字节。 |
| [8e6e7c20](https://github.com/TrillionniumFoundation/HeptaTorch/commit/8e6e7c20667029bb34838f790e31254b8ae6cabd) | 64对象ELF布局留存SOURCE，根1346完整复放和独立有限接口复核；原执行路径未替换。 |
| [4ca614b4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/4ca614b4119734ed75d8e155d54493564466b98d) | 另三组F32候选八目标全为exact before，六完整unit／693定义；根198检查／31原件／3013988字节。 |

Conv参数链只修改原共享helper，保留36个块及全部计算；mode、post-mode分别减少598和718字节HIA。其余4395函数、63单元、旧ABI和14客户端保持。该SOURCE尚未取得新聚合的CPython、编译器、原生数值或镜像容量资格。4396两次冷构建仍固定早先Conv聚合1ec5b466，没有混入后来的remaining9、mode或Pool源码。

Pool完整SOURCE详见 [READY-source.json](../continuation/main_f32_current86_pool_rank4_v1/READY-source.json) 与 [root-complete-source-replay.json](../continuation/main_f32_current86_pool_rank4_v1/root-complete-source-replay.json)。本层只改变pool2d，完整原b0–b13、rank4 gate、三个guard及唯一caller保持；其他4395函数和63单元保持。减少1427字节HIA、11块、10条指令和3个静态调用点，不转授原独立胶囊镜像收益。该root结果晚于v128快照，恢复后直接复用完整封存结果。

## 实际失败和修复出口

**安装证据输出。** 原run51742658390五阶段成功，但49件必需报告中只有42件完整、7件只有索引。完整packet需2464500字节，超过原2097152字节预算。新发射器仅在完整gzip packet更小时选压缩，分别验证原件、编码件和解码原件的三身份；原188角色、优先序、49项成功门、进程和停止函数、14项限制保持。实际49件是否完整装入预算，继续由[新workflow](../.github/workflows/hia-installed-profile-isolated-reader-gzip.yml)的固定run51764083101判断，原7个缺失正文没有重构。

**4393链接。** 原run51747926549的64模块编译成功，cold-a linker退出2且双流完整为空。实际请求20739684字节，低于原32MiB上限；最大stack path475664加4096保留区为479760，不能用全部frame之和9101360代替路径。原image16 linker的完整HIA、九条指令正逆及filter说明容量越界也可产生exit2，但其他拒绝同样可产生2。固定canonical布局条件下推导镜像16912384字节，超原上限135168字节／33页；16份完整ELF相符，另48份正文和完整请求仍仅有索引，首实际拒绝门及完整image尚未证明。见[完整诊断](../continuation/main4393_link_failure_diagnosis_v1/READY.json)。

**64对象布局记录SOURCE。** 新builder候选只插入一个observer和原unit row保存前的一次调用；13个原定义及main整个stack/link/success/error后缀逐字保持。根1346项／21完整路径／2725241字节复放通过，原16份ELF、合计474872字节重新完整解码；peer的113项源码接口与1360项已存header编码检查也逐字复放。所有u64按十进制字符串保存，普通解析失败仅进入该项observation；原link退出与双流保持。原48缺失对象不重构。仍待builder绑定、原布局物化、增加的完整报告体积与原输出预算核对、CPython和实际64对象执行。见[根完整复核](../continuation/main64_object_layout_observation_v1/root-complete-source-replay.json)。

**原combined。** run51730739643／job159923686463／head8812648已completed/failure，73步骤均到终态，完整5511621字节终端已保存。Step47失败于首个optimizer/a native子进程严格收据门，尚未到该项reference启动；54–56分别为Sub12、Sub18、MSE binary20的reference初始化完整进程身份相等检查；66为固定27个permute的supervisor拒绝。见[可见失败正文](../continuation/actual_collector_terminal_recovery_v1/actual-original-combined-failures-v1/root-visible-failure-observation.json)。现有traceback不能确定54–56的哪一相等子式或字段不同。469字节的独立SOURCE记录补丁已通过root完整正逆复放，保存四个已计算身份对象，原两项断言和finish/read全函数保持。完整诊断192项检查／19原件／542569字节，源码112项／8原件／192233字节；独立peer的三个原caller及保存链149项／15原件／276857字节也经root复放逐字相等。实际不同字段仍未知，caller/input与证据通道尚未接线，未执行CPython或原生程序。见[完整根复核](../continuation/private_reference_process_identity_retention_v1/root-complete-source-replay.json)。

## 固定作业与下一源码

以下是本记录保留的元数据快照，状态可继续变化：

| 运行 | 工作 | 状态 |
| --- | --- | --- |
| 51749285212 | lazy Adam启动修复 | in_progress，前41步成功，当前第42步实际dtype alias检查 |
| 51753297089 | exact31a CPU私有导入修复 | in_progress，前4步成功，当前第5步精确CPU源码构建与import origins |
| 51754334443 | 4395两次冷构建 | in_progress，前5步成功，当前第6步完整SOURCE及两次cold |
| 51760064148 | 4396 Conv两次冷构建 | queued |
| 51764083101 | 原安装流程及完整gzip报告 | queued |

Pool rank4有限独立接口peer完成6179检查／45完整文件／2185842字节，完整大SOURCE的作者与root复放均已通过；Dropout／IndexedAdd后继继续准备完整组合。随后确定待接入的是Dropout／IndexedAdd CFG；原定位核过两个目标和九个scope正文，仍需当前64单元caller复核。五个旧F32容量胶囊的整函数定位显示：unit16 Shrink、pure及Gather/Concat仍有精确before；Shrink与pure重叠同一helper，不能直接串接。forward/clone已经是完整after；六前向入口已接入，但旧helper由十四前向后继替换。Pool/Dropout三目标尚未在其声明owner中定位。该定位不授caller、effect或原生资格，独立镜像节省不相加。

另三组完整定位已发布：[READY](../continuation/f32_capacity_three_preimage_review_v1/READY.json)。BatchNorm branch的1目标、closed F32 CFG的4目标、round/sign的3目标，在六个完整当前单元中全部等于原before。两个canonical alias目标完整正文也均匹配；该结果仅定位原文，没有转授当前全域caller/effect/import或native资格。Dropout／IndexedAdd作者正在完成完整组合闭环；Gather／Concat已封非执行准备，6槽bind、17参run/read，等最终父READY与大复放窗口。pure＋Shrink正在处理共享helper的精确组合。后续builder observation接线须保留原SOURCE82和输入准入，并核对完整报告预算。

另读固定main b5cb0ade的完整验收文件、runtime目录和五份容量README；其验收仍HOLD、17门无PASS。这不是该main全部源码的新一轮审计。先前实际成功的集成86镜像为4230函数／53单元／16236544字节，SHA-256 `108730aa4f4e899e5c0f3c610976f0e44ed6d0e217c634da9b77120c765bad15`。原Heaviside52例和F64原28例资格只属于该镜像；语义源31a77fc9与旧参考wheel构建d0f2af8b分别记账。

## 恢复与预算

已关闭109个job日志预算和156个旧run预算，固定规格122份，完整抓取40份。每个固定job最多一次完整日志GET，关闭的日志和制品不重取。root是唯一ref写入者，发布核对预期head。

[v129 INDEX](../continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v129/INDEX.json) 保留全部恢复对象和完成结果；Pool、进程身份候选、ELF记录候选及两组源码定位的root复放均已完成，恢复后不重复。大SOURCE窗口当前由Dropout／IndexedAdd作者持有，随后依次为root根复放、Gather组合。所有剩余完整子系统门继续以原验收文件为准。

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
