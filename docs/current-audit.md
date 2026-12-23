# 当前 HIA 重写审计

最新合并候选、实际源码结果、容量修复及原生执行阻塞项见[当前推进状态](active-continuation-status.md)。以下阶段记录保留各自原始快照和验收范围。

## 当前联合增量：单侧 Sub 与 MSE 二元贡献队列

本轮完整源快照为 [0f65949](https://github.com/TrillionniumFoundation/HeptaTorch/commit/0f65949fafdec90976b30d1bce92a4d6ad5b9f9d)。此前 [ca61dbc](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ca61dbc8a34f55d7d74361aac4f7f3756a986797) 已发布86个新增组件、诊断及证据路径。本轮把两组HIA函数实际合入64单元，并将S、N、公共包、原有执行用例和全部诊断绑定到同一源快照。完整SOURCE合成通过；新的CPython、编译、安装和数值资格仍须实际工作流取得。

| 项目 | 当前结果 |
| --- | --- |
| 完整HIA源 | 13,317,010字节，SHA256 043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb |
| 规模 | 4,005 core，4,033 native definitions，4,016 exports，64 units |
| 主图／Owner探针 | 45,255／45,263次调用；32,570／32,577次跨单元调用 |
| 原外调上限 | 严格小于32,768，未提高 |
| 相对b11/fcf完整正文 | 仅48、49、52改变；61个完整单元相同 |
| 累计逆 | 12 replacements、26 exact edits、0 additions、1个历史whole-body move |
| 当前绑定 | S c94d35bc、N 5ad4ca6c、P d467ce43、SourceMap ec3cb582 |

单侧Sub保持F64、同形状、rank0–4且元素数不超过256的现有有限域，支持恰有一个追踪操作数。右侧梯度对复制的seed翻转符号位；常量不产生梯度，也不修改捕获的requires-grad标志。MSE的operand/check/edges/apply完整函数接入受支持的add/sub/mul节点，分别提交左右贡献，保留共享父节点的两条边及Saved/Version/Owner义务。本轮覆盖leaf或原permutation view构成的二元父节点；任意嵌套二元DAG仍待实现。见[Sub包](../continuation/f64_sub_one_sided_v1/source-v1/READY.json)、[MSE包](../continuation/mse_f64_binary_queue_v1/READY.json)及[联合SOURCE包](../continuation/f64_sub_mse_joint_v1/source-composition-v2/READY.json)。

fcf08b7的实际Python运行50951510488成功编译165份源码，公共SOURCE运行50951510441也成功。独立原生50951510530和组合50951510527已越过前一轮消费者计数故障，但在SOURCE plan重建时拒绝旧physical-parts schema，未进入编译和数值执行。静态读取还发现旧plan计数字段集合与严格六字段谓词不一致。本轮按原读取器生成严格view44 schema、7个完整物理片和六字段plan counts，没有放宽谓词。保留[独立原生完整终态](../continuation/f64_mse_scalar_view44_v1/actual-ci-fcf08b7/complete-native-source-failure.json)、[组合完整终态](../continuation/f64_sub_v1/actual-fcf08b-combined60/complete-terminal-review.json)、[Python结果](../continuation/f64_mse_scalar_view44_v1/actual-ci-fcf08b7/complete-python-result.json)和[公共SOURCE结果](../continuation/f64_mse_scalar_view44_v1/actual-ci-fcf08b7/complete-public-source-result.json)。

原270/252/32/38/122比较及独立Saved2、view5-10、Sub12-24保持。Sub12通过完整7处逆编辑保留旧四函数义务和原12用例；新增Sub18的36比较及MSE20的40比较分别使用固定Torch和两冷原生进程。MSE20 reader中人口摘要18→20已单点修正并更新完整绑定；原18项模块控制保持。Saved拒绝必须先保存实际叶梯度变化，再判断原期望。

最终组合工作流有64步骤、377个SOURCE输入、387个归档根；最长run scalar为20,886字节，原21,000上限保持。新增诊断在同镜像安装成功后独立执行，全部观察、Owner和失败输出进入既有公共PAX父目录。原Sub12日志程序全文保持。独立SOURCE工作流由8步增至10步；独立低层原生工作流仍保留14步。见[当前完整绑定表](../continuation/f64_sub_mse_binary_joint_v1/downstream/complete-current-interface.json)、[公共后继](../continuation/f64_sub_mse_joint_v1/public-identity-successor-v1/READY.json)和[原生后继](../continuation/f64_sub_mse_binary_joint_v1/native-consumer-v1/READY.json)。

可选FMA15→27迁移在完整模块图中形成环路，已从当前源码移除，原15/27正文保持；完整拒绝及移除逆保存在联合SOURCE包。下一轮独立验证纯数学函数分组布局，并推进嵌套算术图和原生permute。完整PyTorch的2590原生声明、688导数声明、17子系统及空的完整验证器注册表仍按原验收合同评估。源码生成、工作流绑定和祖先镜像成功不能关闭这些完整目标。

## 前阶段执行：消费者逆向计数修复与 eeba590 实际终态

[eeba590](https://github.com/TrillionniumFoundation/HeptaTorch/commit/eeba590b21b2badd9a9a4910f705be001a18fa6e) 的 [Python 运行50946535934](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50946535934) 已完成 SUCCESS：165 个完整源文件编译，0 失败。[公共 SOURCE 运行50946535971](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50946535971) 也已完成 SUCCESS，包含原公共安装及人口检查、真实 Root19/scalar61/Saved/view5 加载分支，以及修复后的 Sub12 SOURCE 入口。该入口执行18项独立模块检查、原6项声明拒绝和两个真实 worker SOURCE 分支。见 [完整 SOURCE 终态](../continuation/f64_mse_scalar_view44_v1/actual-ci-eeba590/complete-public-source-result.json)。

[独立原生50946535902](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50946535902) 与 [组合50946535958](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50946535958) 均在 check_consumers.run 的有限源码检查失败。新增 forward/Parameter 修复已使真实累计 placement 成为8个替换、12处编辑、0新增函数、1个完整函数迁移；消费者仍断言旧6/10。其余组件及父版本身份一致。组合步骤9–52因此跳过，未执行新完整 HIA SOURCE、编译、公共安装或数值人口。旧严格归档步骤另报告24个缺失根，后续 transport 保存成功；这两类结果均保留在 [完整组合终态](../continuation/f64_sub_v1/actual-eeba590b-combined60/complete-terminal-review.json)。

本次仅修正这个精确计数谓词，并同步 source-native map、独立与工作区工具链配置、公共包身份链、E/T/B、各诊断和工作流绑定。公共 Runtime 仅更新 _SPEC 身份；数值方法、六份 Sub12 Python、所有 HIA 数值正文、S4880/N1e947及真实源码快照 [b11e8d3](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b11e8d39617f984c315b982740a847a0bcb55af1) 均保持。主图外部调用32531、probe32538以及原32768上限保持。六个公共后继文件经完整字面正向/逆向核对，原公共 checker 不变，无新增历史层。详见 [计数修复](../continuation/f64_mse_scalar_view44_v1/consumer-inverse-census-fix-v1/complete-counter-correction.json) 和 [公共同层后继](../continuation/f64_mse_scalar_view44_v1/public-consumer-census-map-fix-v1/READY.json)。

原270/252/32/38/122次比较及独立 Saved2、view5-10、Sub12-24继续保留；组合仍60步骤、353份固定 SOURCE 输入、363个归档根。新提交需要重新执行实际 SOURCE、三条新工具链、两次冷构建与所有公共数值检查。旧镜像与本轮源码级构造不给新提交数值资格。

并行下一批工作是单侧追踪F64 Sub、MSE 对现有 add/sub/mul 节点的贡献队列接线，以及保持完整函数体的模块布局改进。它们仍需共同组成源码、通过完整调用图与真实数值运行。完整验收的2590个声明、688个导数及17个子系统按原合同继续评估；当前完整验证器注册表为空。见 [按真实入口核查的剩余实现阻塞](../continuation/acceptance_eeba_v1/complete-next-native-blocker.json)。全量 PyTorch 重写维持 HOLD。

## 前阶段记录：view44发布与参考环境修复

新view44 HIA源码和独立原生流程已在 [dc6b790](https://github.com/TrillionniumFoundation/HeptaTorch/commit/dc6b7908d7c5c3dcd552ddaa2bf1f96f26b4a25e) 发布。64单元中只改动50、51；完整SGD函数移到51后，50单元保持256签名上限，32768外部调用上限不变。新主源码13,274,560字节、4005核心函数、32480外部调用；这是源码规模，不是全PyTorch API完成率。独立原生运行 [50926683530](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50926683530) 已完成SUCCESS：三条新工具链、原unit49预编译及两个独立冷镜像均通过。两镜像都是14,852,096字节，SHA256为257f1ab65e385318c9490f0be9d86d925522ec173b1402ce24be7a2f895e093f；每冷55个底层用例、17个owned进程、41个固定参考用例及82次比较通过。完整日志和元数据在 [native低层实际结果](../continuation/f64_mse_scalar_view44_v1/actual-ci-dc6b790/complete-native-result.json)。该运行没有执行公共135／126／MSE／19／61或非零view5／Saved诊断。

同一提交的 [实际Python运行50926683449](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50926683449) 成功：158个完整源文件编译、0失败，原有Saved、adapter、typed、19和61准备检查及view5的16项SOURCE检查、5项NON_NATIVE拒绝通过。完整日志、元数据和原输出在 [actual-ci-dc6b790](../continuation/f64_mse_scalar_view44_v1/actual-ci-dc6b790/)。该运行没有执行原生数值或Torch比较。

此前f66649f的独立原生运行50920220002实际通过；组合运行50920220288越过原归档根故障后，在4608组dtype参考步骤的环境复核中失败，尚未进入该步骤的C++配置、编译或观察。原verify拒绝普通单链接文件谓词；源码显示先前prepare的absent-target分支会硬链接私人wheel，与nlink==1要求冲突。旧日志未记录具体失败文件和inode。完整首因见 [失败日志](../continuation/f64_mse_scalar_broadcast_v1/actual-ci-f66649f/combined-private-reference-failure.log)，源码分析及独立peer见 [修复包](../continuation/private_reference_single_link_v1/AUTHOR_READY.json)。

aa3d0da 的 [公共SOURCE运行50928745342](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50928745342) 已实际通过新公共安装声明、原人口声明，以及Root19／scalar61四个、Saved两个、view5两个真实SOURCE加载分支；[Python运行50928745148](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50928745148) 再次完成158源文件编译、0失败。两份完整日志与元数据保存在 [actual-ci-aa3d0da](../continuation/f64_mse_scalar_view44_v1/actual-ci-aa3d0da/)。综合运行50928745169继续实际执行新wheel修复和所有数值前置门。

本轮公共包、原135／126／MSE／19／61以及Saved和非零view5诊断统一绑定dc6b790。57阶段组合工作流保留原270／252／32／38／122比较义务，Saved另外2次、view5另外10次；两诊断在同一镜像安装成功后独立执行。339份SOURCE输入与本次文件及已发布祖先逐项一致。公共SOURCE工作流会实际运行Root19、scalar61、Saved和view5的对应加载分支。

wheel修复先独立流式复制完整文件，再调用完全未改的原prepare，最后再次执行完整原verify并核对两个文件全部字节及7个稳定物理字段。5项真实临时文件系统控制覆盖独立复制、已有目标、已有硬链接、符号链接和实际写入失败清理；实际通过与否以新CI为准。严格校验、原数值人口和失败状态均保留。

下一步处理新镜像实际编译和综合回归的首个真实失败。retained MSE root在Saved错误前保留梯度的HIA修复仍是待验证候选。全量原生算子、导数和系统验收继续HOLD，源码生成及前序镜像成功没有关闭全量PyTorch重写目标。

## 前阶段执行：4005标量广播、公共安装与真实入口验证

完整4005函数、64单元的HIA标量广播源码及独立原生流程已在 [effa45f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/effa45fc8434b7552eea261d5bb4b6bccc38dcff) 发布。公共包、typed执行配置、原135／126／MSE门、独立19例和scalar61执行配置已在 [f66649f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f66649f2f58458eeae5ba88a20eab66a3e035a93) 原子绑定到同一4005源码。

该提交的 [实际Python运行50920220139](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50920220139) 已成功编译152个Python源文件，失败数为0。原23项Saved拒绝、31项adapter控制、126项SOURCE声明、19例准备，以及完整61例准备和13项独立SOURCE控制均通过。完整终态日志见 [python-source-success.log](../continuation/f64_mse_scalar_broadcast_v1/actual-ci-f66649f/python-source-success.log)。

同一提交的 [公共SOURCE运行50920219997](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50920219997) 也已实际成功：公共安装声明、原人口执行声明和九项拒绝控制全部通过；真实Root19／scalar61 worker的四个SOURCE加载分支通过；独立retained-root Saved worker的两个SOURCE加载分支通过。两份完整运行元数据、终态日志和实际输出记录保存在 [actual-ci-f66649f](../continuation/f64_mse_scalar_broadcast_v1/actual-ci-f66649f/)。这些入口核验实际Python模块、完整声明和SOURCE文件，尚不构造Owner或执行Torch／原生数值。

原270／252／32／38次比较继续是新61例122次比较的前置条件，原数值程序和61个构造器保持不变。独立审阅发现scalar执行配置曾选用读取旧公共合同路径的历史helper；已改用当前安装helper并增加真实函数路径断言，且上述四分支实际加载通过。完整错误、前后程序和修复返回保存在 [complete-installation-loader-correction.json](../continuation/f64_mse_scalar_broadcast_v1/scalar61-execution/complete-installation-loader-correction.json)。

原组合运行 [50908990061](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50908990061) 的完整终态日志表明：3997两冷镜像、低层原生门和原30186 ZIP下载、完整哈希、元数据核验通过，但原读取器在子目录运行后，其workspace根与原档案记录不一致，严格根谓词拒绝。修复保留原读取器和档案谓词，将原固定legacy checkout放在canonical workspace；新active和immutable public checkout从构建开始即绑定各自固定子根。原失败全文见 [combined-native-and-original-reference-failure.log](../continuation/f64_mse_scalar_broadcast_v1/actual-ci-7f9f3ba/combined-native-and-original-reference-failure.log)。当前组合流程继续运行这条完整原dtype链。

4005独立原生运行 [50915518019](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50915518019) 已实际成功：单元49编译、三阶段新工具链与两轮冷构建均通过；两套镜像同为14848000字节，SHA256为 `f37c99f35bcf89b0bb530902a2e0bac3bff96a4d0f5ebebe7e59c061d9f1a363`。每轮55个原生案例、17个owned进程、固定41参考案例与82次比较通过，终态为 `PASS_UNIFIED4005_LOWLEVEL_NATIVE_GATE_ONLY`。完整日志见 [native-lowlevel-success.log](../continuation/f64_mse_scalar_broadcast_v1/actual-ci-effa45f/native-lowlevel-success.log)。该任务未执行公共135／126／MSE／19／61数值链。

[独立Saved诊断流程e13e564](https://github.com/TrillionniumFoundation/HeptaTorch/commit/e13e564614d0889760972b68733216a3d750c2fc) 已发布。原61例保持原样；同镜像安装成功后，即使后续数值人口失败，独立诊断仍会执行并分别保存固定Torch与两轮原生的完整观察。语义差异保留为诊断差异，不转换为数值通过。实际运行结果仍待取得。

tracked F64 view的kind44构造已完成新64单元SOURCE组合，保留原kind16 fallback、Storage／Version引用和根生命周期。最初单元50达到257个签名，被固定256上限拒绝；后继将完整4236字节的tosgd_try_previous_drop从50迁到51，原文不变，新50／51分别为256／254个签名。根端独立核对两单位的148个完整函数，只有view正文按已固定的inline组件改变，核心函数数仍为4005；实际新镜像编译仍待完成。原始拒绝与后继源记录分别保留。

独立view5包已在 [843a906](https://github.com/TrillionniumFoundation/HeptaTorch/commit/843a906e15ba7eef7fd1ebfb65f6e10fe0fe4aa8) 发布，覆盖四个非零view反向案例和一个empty案例；原61例46／47保持原样，它们的等值MSE零梯度不能替代非零VJP验证。[实际运行50922810423](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50922810423) 已成功编译157个Python源文件，失败数为0，并通过新view5的16项SOURCE检查及五项明确NON_NATIVE拒绝控制。完整终态日志和运行记录见 [actual-ci-843a906](../continuation/f64_mse_scalar_broadcast_v1/actual-ci-843a906/)。五例的十次原生／固定Torch比较仍待新C/E、完整view单位与新镜像绑定。

Saved失败状态路径的源码审阅已定位：当前F64 MSE在根Saved检查后才写入梯度；现Owner的Saved6前缀提交专用于F32高rank matmul，不能直接复用为F64 retained-root机制。完整30函数、Owner模块和Python调用顺序见 [complete-native-saved-retain-path-review.json](../continuation/f64_mse_scalar_broadcast_v1/retained-root-diagnostic-v1/complete-native-saved-retain-path-review.json)。后继设计保持原Saved拒绝与普通错误回滚，待独立实际诊断后确定生产补丁。

全量验收继续依据 [full-acceptance.json](../compatibility/full-acceptance.json)：2590个原生合同、688个导数合同和17个系统合同的闭合数仍为0，状态HOLD。函数数量与SOURCE检查通过数不作为PyTorch操作覆盖率。

## 已完成的3997基础与历史运行


修复后的3997函数HIA源码、64单元计划和原生构建流程已发布于 [7a02a8e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/7a02a8e12248969e89dcd9c299305b0a61311364)。私有MSE反向运行函数将两个指向同一可变缓冲区的参数合并为一个；公共反向入口、原数值运算顺序和另外63个完整单元保持原内容。固定编译器与借用检查继续执行。

当前执行入口是 [.github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml](../.github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml)。流程先执行完整SOURCE和工具链构建，再单独编译修复后的单元49，随后运行原有两轮冷构建和低层回归。首轮修复版实际运行 [50899771985](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50899771985) 已成功完成。修复后的单元49实际编译通过；两轮完整冷构建得到同一14827520字节镜像，SHA256为 `fa4e60968281562ce7b2773aaf130467a50d892a3332fd6bc2bcec2b9467fcca`。每轮55个原生用例、原17个owned进程、固定参考41用例及82次比较通过，最终状态为 `PASS_UNIFIED3997_LOWLEVEL_NATIVE_GATE_ONLY`。完整控制台日志、运行元数据和范围说明见 [actual-loan7a02-native-v1](../continuation/f64_mse_none_sum_v1/actual-loan7a02-native-v1/)。

旧版41107c9的实际失败已经保留完整日志和九份诊断文件：旧单元49的编译器退出码为2，两条输出流均为空。源码分析定位出的借用拒绝条件单独记录。对应原始记录位于 [actual-41107-native-v1](../continuation/f64_mse_none_sum_v1/actual-41107-native-v1/)。

公共包的新源码身份已发布于 [9d1523e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9d1523ee81142fb96f44a8320f7294f856cb20cc)。该版随后发现安装器仍读取旧native合同路径；当前安装器已改为读取修复版合同，SOURCE检查直接核对实际安装函数中的路径赋值，并包含旧路径拒绝检查。公共配置同步更新；typed和完整执行配置继续绑定同一源码。独立的安装路径反证与修复记录保留在对应continuation目录。

同镜像公共执行必须依次保留原135用例的270次比较、typed126的252次比较，以及固定21参考用例中15个MSE和1个共享训练用例的32次比较。新增19个reduction用例在原门通过后执行两轮原生与固定参考的38次比较；每轮21次MSE调用、20次反向调用及3个Saved拒绝都由完整原观察器核验。

最终公共安装SOURCE和原人口执行配置的SOURCE检查、9个拒绝控制，已在exact head `fda24fb68db211d991500247b533fe67ad0c3045` 的实际运行 [50905706673](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50905706673) 全部通过。完整日志见 [public-and-original-populations-source-success.log](../continuation/f64_mse_none_sum_v1/actual-ci-fda24fb-v1/public-and-original-populations-source-success.log)。此前Python编译与合成控制的实际成功日志继续保留在 [actual-ci-9d1523e-v1](../continuation/f64_mse_none_sum_v1/actual-ci-9d1523e-v1/)。

同镜像组合流程已发布：原64单元冷构建和低层门、原dtype完整准备与资格、公共安装、原135/typed126/MSE/shared及独立19依次执行。公共输出在RUNNER_TEMP的独立兄弟目录。首次组合运行 `50907251342` 在创建作业前失败，完整原始记录已保留。源码核查发现job.env使用了该层不支持的runner上下文；修复将输出路径初始化放入首个执行步骤，原53个步骤逐字保留，并显式授予下载固定Actions参考产物所需的actions:read。修复提交 [54aeabf](https://github.com/TrillionniumFoundation/HeptaTorch/commit/54aeabfbd1fda9ee8af23c2384d8f74f30e3089b) 的 [50907858672](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50907858672) 已被GitHub接受并进入排队；此记录尚未取得组合公共数值结果，后续继续跟踪各精确提交的实际运行。完整前后内容和有限审阅见 [loan-public-workflow-v1](../continuation/f64_mse_none_sum_v1/loan-public-workflow-v1/)。

标量广播扩展的首批源码位于 [main3908_f64_mse_scalar_broadcast_v1](../tools/current_runtime/main3908_f64_mse_scalar_broadcast_v1/) 与 [public_tensor_mse_scalar_broadcast_v1](../tools/public_tensor_mse_scalar_broadcast_v1/)。该候选新增8个HIA辅助函数、替换5个原函数，支持任一侧rank0 F64 Tensor与rank0至4连续Tensor的none/mean/sum及双父梯度；公共适配保留原Owner、清理和F32路径。完整64单元合成、新镜像编译、独立固定Torch人口和公共不可变loader绑定仍在推进。候选SOURCE与27例NON_NATIVE模型控制不授予新镜像资格；原19/135/126/21人口未改。

当前镜像的低层原生及固定参考门已通过；公共135、typed126、MSE/shared与新增19用例仍须完成各自实际执行。源码、Python编译、各人口的原生数值结果分别记录。

完整目标继续按 [full-acceptance.json](../compatibility/full-acceptance.json) 核验：2590个原生声明、688个导数声明和17个完整系统合同的闭合数仍为0，状态为HOLD。3997是当前组合源码的核心函数数。下一阶段同时推进通用Tensor/Storage及dispatch、完整dtype/layout和AD、Module/optimizer/serialization、加速器与分布式能力；本轮有限CPU/F64 MSE进展保留其明确范围。

## 3435阶段记录（历史）

ordinary57 共享叶子修复已经通过完整原 case5 轨迹：106 个公共命令、107 次入口调用、54 份完整 Owner 和23组 Tensor 观测。对照原实际固定 Torch 记录，322项原始字段全部一致，原先四处 Version=1 已变为对应的0。根端独立重建全部54份 Owner、核对全部322项字段；最终空 Owner 与14项原子拒绝也通过。完整源码和执行证据已推送到 [742fa06](https://github.com/TrillionniumFoundation/HeptaTorch/commit/742fa060b5bf4fe75d682eb994d96ba4f0c768bb)。这项结果限定于源码执行的原case5。

Bool3435 与 ordinary57 已合成为同一3435函数源码，SHA256为 `598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a`。完整源码及62单元计划在 [eeddfc9](https://github.com/TrillionniumFoundation/HeptaTorch/commit/eeddfc9ab57e190247628332983673262e93f944)，原生构建合同在 [9cf013b](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9cf013b150bb545310224fc3d0d838994e37c078)。60个单元逐字不变；unit09只调整原依赖顺序，unit49修改已批准的调用并移除88字节未使用外部声明。所有函数分组、原Owner、两次冷编译、126个编译/链接子进程及原有预算保持。完整22用例正在接到这组固定输入，原524490字节 fixtures 原样保留。

根端执行完整组合复核时发生共享托管环境替换，未取得完整结果，该次不计为通过。恢复后，根端独立复核两份完整变化单元与62单元计划，共1271项源码检查，并完整重跑原生gate的255项生成器与接口复核，加27项已发布源码绑定。作者此前完整62单元生成、解析及201413项源码检查保留原始记录；源码检查计数不代表原生测试数量。

保留根梯度3438候选的[前三次完整执行](../reports/retained_freed57_v1/literal-owner-source-v1/README.md)已发布到 [dddd816](https://github.com/TrillionniumFoundation/HeptaTorch/commit/dddd816fdd18a1d222b2897bb75641137443bd9c)。首次止于夹具遗漏80字节临时geometry的分配顺序；第二次已经实际提交2g，随后保存检查点失败，旧工具原始返回未保存，原因未知；第三次达到78帧、44份完整状态、124组Tensor观测，并实际提交2g、3g、4g。第三轮先遇到真实容量错误3，再从同一原提交状态重试扩容，最终只累加一次。其他五个绑定、旧持有梯度及原完整Owner检查均通过。该次最终停在错误形状种子的状态码断言，实际2与测试误填7不符，清理阶段尚未完成。

原始fixture与八个完整HIA函数共同确定：种子shape校验先于freed/Saved校验，错误种子应返回2，合法种子遇到已释放图才返回7。V3只将该处期望改为原fixture字段。根端复现6598项完整诊断，并独立核对10项整runner正逆变换与Owner不变关系。新执行从空Owner继续，先前所有FAIL与环境中断保留，候选仍为HOLD。它尚未加入Bool/ordinary57组合映像。

原161命令应用已通过固定Torch、双原生映像、完整回读和最终资格检查；active122及normal99原有限结果继续有效。独立Bool25任务50411623228仍排队。原current22与retained报告准备器的两处嵌套identity读取修复已推61e1452，唯一后继任务50412297854排队，严格host-v3固定其head/run/attempt及31项完整源码，尚未调用实际报告接收。原当前22具体不一致字段、retained六绑定原值仍待取得。

原17中case15的expected7/actual9失败继续保留；当前22已有的positive case15属于另一份已发布fixture，两套原始记录分别保存。默认800构建与历史profile维持原来源。此continuation的全量闭合仍为0/2590原生声明、0/688导数、0/17完整系统；前端、加速器、分布式、序列化、高阶AD和最终消费者迁移继续开放。同仓main仍有并行开发，正在只读核对其新增实现和集成依赖。

详见[当前README](../README.md)、[V76检查点](../reports/continuation-state/checkpoint-v76.json)、[组合原生gate](../tools/current_runtime/bool_ordinary57_affinity_native3435_v1/README.md)及[保留图完整原始执行](../reports/retained_freed57_v1/literal-owner-source-v1/README.md)。

## Genuine-view gather sharing and lifetime qualification (2026-12-13)

The exact standalone1660 image now passes a new **1,312-case** genuine-view
interoperability population, with freshly collected fixed Torch references:
**5,248 gather calls**, **7,872 fill_ calls**, **3,520 real view creations** and
**11,376 stale-public refusals with complete rollback**. The actual run covers
**42,082 frames**, **53,376 Owner observations**, and **128,560 eleven-field
Tensor snapshots** (**1,414,160 field comparisons**) in 82 native children.

Source-only, index-only and both-input views retain their actual roots after
public-parent releases. Later mutations must affect subsequent gathers while
all four earlier outputs retain independent Storage and Version state. Sixteen
I64 cases make source and indices share the same root. The fixed population
includes 682 index-mutation-sensitive and 820 source-mutation-sensitive cases.
All native traffic and whole Owner evidence are physically replayed.

The unchanged environment verifier checks 12,567 official wheel members and
8,399 Python/support files before and after actual Torch collection under the
same private installation lock. All four stages passed with one unchanged
source freeze; no production HIA change was required. The numerical oracle is
the independently executed fixed Torch run. The physical replayer shares the
event semantic checker and is not claimed as another numerical oracle.

See `tests/rankn_gather_view_interop_v1/README.md` and
`tests/rankn_gather_view_interop_v1/qualification.json`. This finite CPU/noAD
scope does not qualify invalid index domains, OOM, autograd, accelerators,
out variants, original35, or the full public API. The full rewrite remains
**HOLD**; canonical800/default1409, registry23 and full closure counters remain
unchanged.

## All ten original float families reexecuted on runtime1660 (2026-12-13)

All **37 original float native/reference/replay stages** now pass on the exact
standalone 1,660-function image: **7,850 recipes**, **31,434 selected calls**,
**65,342 total frames**, **65,328 Owner observations**, and **522 native children**.
The ten matrices retain their full original numerical populations. Six control
groups include **792 refusal transactions**, **two cross-dtype rollbacks**,
**320 retained-view calls**, and **62 real allocation failures with recovery**.
No predecessor native acceptance is transferred.

Only strict build selection, source inventory and provenance functions are
delegated. All original numerical, physical Owner, lifecycle and allocation
predicates execute unchanged, with 174 fixed source files checked before and
after. Exact original Torch collections and their original readers are reused;
this run does not recollect Torch or broaden historical environment provenance.
Independent wire/physical replay is qualified, without claiming a second
independent numerical oracle where semantic checkers or literals are shared.

See `tests/rankn_half_unary_regression_v1/README.md` and
`tests/rankn_half_unary_regression_v1/reports/qualification.json`. The package
retains complete original reports, process/provenance receipts, source pins and
authoritative terminal logs; raw traffic, Owner CAS, reference and cold-build
trees remain at the exact external paths recorded there.

The 23-profile registry, canonical800/default1409 targets, and full public
closure counters (**0/2,590 declarations, 0/688 derivative contracts, 0/17
subsystems**) remain unchanged. Full PyTorch rewrite status remains **HOLD**.
Genuine-view gather interoperability, remaining current-image regressions,
the original35 gate, and new half arithmetic have separate acceptance work.

## Complete original integer regressions on runtime1660 (2026-12-13)

Ten original integer populations now pass on the same standalone 1,660-function
native image. All 30 native/control/reader stages completed successfully, with
**18,760 recipe executions, 208,541 selected operations and 81,075 native
frames**. This includes the previously unexecuted all-axis reduction gate.

| Original population | Recipes | Selected operations |
| --- | ---: | ---: |
| All-axis I64 reduction | 1,263 | 5,052 |
| I64 unary | 1,295 | 5,180 |
| I64 bitwise | 2,559 | 7,677 |
| Explicit-layout I64 binary | 2,401 | 7,203 |
| Default-layout I64 binary | 2,559 | 7,677 |
| I64 comparison | 2,566 | 15,396 |
| Index select and its original supplement | 4,294 | 4,294 |
| Single-axis I64 reduction | 1,334 | 108,368 |
| Dimension-list I64 reduction | 489 | 47,694 |

The programs retain another 1,140 invalid-axis selections. Their 80,816
matrix frames and 259 separate control frames are replayed with the original
independent readers. Physical coverage preserves each historical archive's
scope; these suites do not retain a complete Owner for every numerical case.
The all-axis gate alone verifies 250 rejected transactions, 15 read-only
transactions and 174,756,000 rollback bytes.

[Exact qualification, source inverses and reproduction](../tests/rankn_integer_half_unary_v1/README.md)
bind all 91 original Git source blobs, frozen admission/custody helpers, the
complete 31-object build and all original reference collections. Full-controller
inverse checks preserve numerical, resource, lifecycle and ownership predicates.
These are fresh executions on runtime1660; earlier runtime1646 acceptance is
not transferred. The historical1396 and separate runtime1646 focused empty
gates retain their own image scope and verdicts. Whole-PyTorch closure remains
HOLD.

## Fresh gather qualification on runtime1660 (2026-12-13)

The new 1,660-function image independently passes all **4,710 original
six-dtype gather cases**, followed by complete physical replay of **23,624
frames and 28,260 Owner observations across 74 native children**. The
original numerical, ownership, storage and lifetime predicates are unchanged;
the standalone complete build reader binds the exact source and all 31 objects.

[Source bindings, actual receipts and reproduction](../tests/rankn_gather_half_unary_v1/README.md)
retain the seven original actual Torch reference files byte-for-byte.
Their original reader checks the official wheel and three loaded-member
identities; no new Torch sampling or complete historical dependency-inventory
claim is made. This matrix uses detached input roots. Genuine view inputs,
additional OOM coverage and autograd remain separate contracts, and the
runtime1646 qualification is not inherited by this run.

## Native F16/BF16 unary operations on runtime1660 (2026-12-13)

A new complete native HIA image adds same-dtype CPU `neg`, `abs` and
`sign` for F16 and BF16. Fourteen functions are appended; the outer
dispatcher retains its entire predecessor as a fallback, and all other
1,645 parent functions are byte-identical. The complete parent byte inverse
and default reconstruction of the entire source ancestry pass.

Actual fixed Torch and native execution agree on **1,136 recipes,
3,408 calls and 958,440 half-width values**, including all 65,536 encodings
of each dtype through both vector and scalar paths, ranks 0–64, non-contiguous
layouts and extreme empty shapes. The eleven literal output snapshot fields
match. The independent integer value oracle uses actual observed output
strides for geometry; independent output-layout prediction is not claimed.

The full matrix and separate controls pass **8,233 frames and 8,190 complete
Owner observations from 75 native children**, including 76 refusals, 30
retained-view calls and six real allocation failures with same-process
recoveries. Every original frame and Owner block is replayed. The separate
wire decoder shares the native semantic checker, so this is not represented
as a second independent numerical oracle.

Two standard cold builds compile all 31 objects independently and produce
the identical 6,647,808-byte ELF. The unchanged cold-pair reader verifies
100 identical files and 32 separate compiler/linker process records. An
earlier cold1/cold2 pairing failed its original-source-directory check;
that failure remains recorded, and cold2/cold3 provide the successful pair.

[Implementation, exact scope and reproduction](../tools/current_runtime/rankn_half_unary_v1/README.md)
and [test qualification](../tests/rankn_half_unary_v1/README.md) record all
actual process receipts. The fixed AVX2, single-thread Torch collector verifies
the complete wheel and copied Python/support installation before and after
while holding its existing exclusive lock.

This 1,660-function count is not a public-API completion count. Other operator
qualifications on runtime1646 are not transferred to this new image.
Canonical800, default integrated1409 and the existing 23-profile registry
remain unchanged; runtime1660 currently has a standalone build entry point.
Full PyTorch closure remains HOLD.

### Separate runtime1646 constructor-domain closure

The new [explicit constructor-domain gate](../tests/rankn_integer_extended_v1/focused_empty/domain_v2/README.md)
passes 92 frames, all 153 archived Owners and 362 physical Tensor observations.
Cases A–E preserve their original arithmetic and ownership predicates.
Case F now explicitly requires the constructor rejection observed in fixed
Torch, verifies all 699,024 committed Owner bytes remain unchanged and issues
no arithmetic after the refusal. The historical1396 111-frame gate remains
FAIL; its original 78-file package and verdict are unchanged.

## Extended integer populations on runtime1646 (2026-12-13)

Seven more original numerical populations now pass on the same fixed
1,646-function HIA image, together with their original independent replayers
and separate resource, lifecycle, protocol and reader controls.

| Original population | Recipe executions | Selected operations |
| --- | ---: | ---: |
| I64 C-layout binary | 2,401 | 7,203 |
| I64 default-layout binary | 2,559 | 7,677 |
| I64 comparisons | 2,566 | 15,396 |
| Index select | 3,948 | 3,948 |
| Index-select supplement | 346 | 346 |
| Single-axis reductions | 1,334 | 108,368 |
| Multi-axis reductions | 489 | 47,694 |
| Total | 13,643 | 190,632 |

All 24 original execution/reader stages pass. The matrices also retain 1,140
additional invalid-axis selections. Their 64,515 native frames and 259 separate
resource/protocol frames total 64,774 passed frames. Every original retained
frame and archived Owner scope is replayed; these older suites do not archive
a complete Owner for every matrix case, and no broader physical coverage is
claimed. Full-controller inverse checks preserve the original numerical,
resource and ownership predicates.

[Exact qualification and reproduction](../tests/rankn_integer_extended_v1/README.md)
retain original archived references and the freshly recollected 3,948 + 346
index-select reference populations. The new collection verifies the complete
private wheel/Python installation before and after under its sole lock.

A separately attempted historical 1396 huge-empty gate remains **FAIL**:
case F's constructor now returns status 2, matching the fixed Torch rejection,
while that old gate requires the historical native acceptance. Its failed
streams and observations are retained separately; its intended 111 frames and
unexecuted replay add no PASS credit. The separately named constructor-domain gate is now qualified as described
above, without editing that historical predicate. The recovered
all-reduce1353 reference alone is also not counted as a native execution.

Canonical800, default integrated1409 and the 23-profile registry are unchanged.
These results apply to the stated populations on runtime1646; full original35,
public F64 and whole-PyTorch acceptance remain separate gates.

## Indexing and shape operations on runtime1646 (2026-12-13)

The same 1,646-function HIA image now passes all three original indexing
populations with their unchanged numerical, ownership and replay predicates.

| Original population | Inputs | Primary calls |
| --- | ---: | ---: |
| Six-dtype fill | 168 | 672 |
| Six-dtype gather | 4,710 | 4,710 |
| Shape and view operations | 1,642 | 159,598 |
| Total | 6,520 | 164,980 |

The shape population includes 136,966 successful calls and 22,632 original
domain refusals; another 1,642 stale-handle refusals remain separate controls.
Fill additionally performs 336 retained-view calls. Complete independent wire
and physical replay consumes all 56,764 frames and 85,560 Owner observations
from 188 native children. A separate direct join checks 1,680 fill snapshots,
including all 18,480 literal output fields, against the original actual Torch
records.

[Exact source bindings, reports and reproduction](../tests/rankn_indexing_float_v1/README.md)
preserve all eight successful execution stages and all 27 exact original
reference/producer files. The original reference readers verify the fixed
official wheel and their three loaded-member anchors; this does not claim a
complete historical installed-dependency inventory. The complete source inverse
recovers indexing1511 by removing 135 floating additions and restoring only the
dispatcher and two repaired empty-geometry helpers. Its other 1,508 original
function bodies are unchanged.

This qualifies the stated finite CPU/no-AD populations on runtime1646. Gather's
original population uses detached roots; genuine-view input interoperation is
being tested separately. These original suites contain no separate OOM gate.
Full original35/F64, canonical promotion and the complete PyTorch contracts
continue to require their own acceptance.

## I64 unary and bitwise on runtime1646 (2026-12-13)

Both original integer populations now pass fresh execution on the same
1,646-function HIA image: 1,295 unary inputs / 5,180 requested operations and
2,559 bitwise pairs / 7,677 requested operations. Expected-error cases remain
in the original populations. The unchanged independent replayers consume all
12,115 frames and 1,800 retained Owner observations from 125 native children,
including 470 refused transactions and seven actual allocation failures with
same-process recovery. Structural physical checks retain the original 80 unary
and 172 bitwise matrix cases and 12 additional bitwise alias lifetimes.

The unchanged Torch producers were recollected under one private lock, with
all 12,567 immutable wheel members and 8,399 Python/support files verified
before and after. [Exact bindings, original reports and reproduction](../tests/rankn_integer_complete_v1/README.md)
retain the full source identities and finite qualification. The unary gate
delegates its build reader; the bitwise gate changes only two build-admission
spans and proves the entire original controller byte inverse. HIA code,
canonical800 and the default profile remain unchanged.

## Combined floating and half runtime1646: actual finite acceptance (2026-12-13)

The same complete 1,646-function / 31-object HIA image now passes the seven
original floating families and all three new copysign/half families. Two
independent cold builds emit the exact same ELF.

| Same-image numerical population | Inputs | Established calls | Output values |
| --- | ---: | ---: | ---: |
| F32/F64 arithmetic, unary, comparison and classification | 4,212 | 14,756 | 128,948 |
| F32/F64 copysign; F16/BF16 comparison and classification | 3,638 | 16,678 | 23,682,280 |
| Total declared finite populations | 7,850 | 31,434 | 23,811,228 |

All original fixed-Torch snapshot fields agree. Complete physical replay of
the numerical matrices and six control groups consumes 65,342 frames and
65,328 Owner observations from 522 native children. Controls retain 794 refused
transactions including the two mixed-dtype rollbacks, 320 retained-view calls,
and 62 real allocation failures with subsequent same-process recovery. The six
previously excluded huge-empty constructors and their 18 unary calls pass as
explicit additional controls; they are not silently added to the table.

The original empty150 gate separately passes 90 accepted constructions, 60
refusals, 84 retained views, 523 frames and 666 complete Owner observations.
Finite legacy comparison across the fixed 1317 baseline and the two 1646
contexts passes 423 frames, 1,494 original assertions and 85 independent whole
Owner rollback observations. All 23 registered source profiles and their
original negative controls also pass the source-only CLI gate.

[Complete HIA source](../tools/current_runtime/rankn_float_half_complete_v1/README.md),
[new-family qualification](../tests/rankn_float_half_complete_v1/README.md),
[old-family and legacy qualification](../tests/rankn_float_half_regression_v1/README.md), and
[original source/empty records](../validation/rankn-float-half-complete1646/processes.json) retain the exact inputs and results.
The old classification bridge changes only two registry-identity literals and
has a complete four-file inverse. Original numerical and ownership predicates
remain unchanged. Remaining integer/indexing populations, full original35/F64, canonical
promotion and the complete PyTorch contracts continue to require their own
acceptance. Canonical800 and default integrated1409 remain unchanged.

## Native F16/BF16 comparisons1613 (2026-12-13)

The complete 1,613-function HIA image now passes all six comparisons for both
16-bit floating dtypes. The actual fixed-Torch matrix covers 1,894 input pairs,
11,364 calls and 22,849,896 Bool values; all eleven output fields agree. Every
16-bit encoding appears on both sides in the stated sweeps, including all NaN
encodings. This does not claim the entire Cartesian pair product.

Two independent 30-object cold builds emit the same ELF. All 19,059 frames
and 18,940 complete Owner observations from 119 native children are replayed.
Additional controls pass 172 atomic refusals, 60 retained-view calls and
12 actual OOM failures with 12 smaller same-process recoveries; their 346
frames and 474 Owner observations also pass complete replay.

[HIA implementation](../tools/current_runtime/rankn_half_compare_v1/README.md) and [exact finite qualification](../tests/rankn_half_compare_v1/README.md)
retain the complete source identities, original small reports and durable
execution receipts. The 20 added functions preserve 1,592 other parent bodies
and use the correct two-byte layout ordering. These results qualify the stated
operations on image1613. Combined-image regressions and full original35/F64
acceptance are separate gates; canonical800 and default integrated1409 remain
unchanged.

## Native F16/BF16 classifications1616 (2026-12-13)

The new 1,616-function HIA image passes all six classifications for both
16-bit floating dtypes: 714 inputs / 4,284 calls / 819,048 Bool values, including
every scalar bit pattern per dtype and rank 0–64 layouts. Actual fixed Torch
matches all eleven output fields. Two fresh 31-object cold builds agree, and
all 7,185 frames / 7,140 Owner observations from 45 native children are replayed.
Controls pass 106 refusals, 60 retained-view calls and 12 real OOM failures with
12 smaller same-process recoveries, including full control replay.

[Complete HIA implementation](../tools/current_runtime/rankn_half_classify_v1/README.md)
and [exact finite qualification](../tests/rankn_half_classify_v1/README.md)
retain the source, build and execution evidence. The 23 added functions use
native 16-bit classification and two-byte stride ordering; 1,592 other parent
bodies are unchanged. This is acceptance of the stated operations on image1616.
Combined-image, full original35/F64 and whole-PyTorch contracts remain separate.

## Native copysign1603: actual finite acceptance (2026-12-13)

The complete floating/empty1593 HIA source now has a separately qualified
F32/F64 tensor/tensor copysign successor. Commands 175/176 support same-dtype
rank-N broadcasting and independent output ownership. The native leaf copies
only the sign bit, preserving the left operand's complete exponent and payload.

The complete source contains 1,603 functions: ten additions, a new outer
dispatcher and 1,592 other parent functions unchanged. Two actual independent
cold builds each compile 30 objects and emit the same ELF. The new image passes
1,030 input pairs / 13,336 elements, including 18 huge-empty broadcasts, with
all eleven fixed-Torch output fields and full 5,215-frame / 5,150-Owner replay.
Additional controls pass 94 refused transactions, 40 retained-view calls and
six actual allocation failures followed by six smaller same-process successes;
all 280 control frames and 324 Owner observations are replayed.

[Complete HIA implementation](../tools/current_runtime/rankn_float_copysign_v1/README.md)
and [actual qualification and retained failures](../tests/rankn_float_copysign_v1/README.md)
record the exact source, native image, fixed reference and durable execution
identities. The reference uses an independent fixed-wheel installation whose
complete immutable members, installed modes and Python/support files are
verified before and after collection. These results apply to copysign1603;
parent-image qualification is not transferred. Other operators on this image,
full original35/F64, canonical promotion and the complete PyTorch contracts
continue to require their own acceptance.

## Combined floating runtime1593: actual finite acceptance (2026-12-13)

F32/F64 arithmetic, unary, comparison and classification operations now pass
fresh execution on the same 1,593-function / 30-object HIA image, including the
two-function empty-geometry repair. Two independent cold builds emitted the
same native executable. Source: 33b011029198fe8d4101315839be541b3e21343d5e3315472c4220249f5ce3cf.
ELF: 80a620e5c8270e3d5577106617f619f1b82f5b62bce4c269c436e2833af5024c.

| Same-image population | Actual result |
| --- | --- |
| F32/F64 add/sub/mul/div and neg/abs/sign | 2,732 recipes / 5,876 calls; all eleven fixed-Torch output fields and complete physical replay PASS |
| Six F32/F64 comparisons | 916 pairs / 5,496 calls / 43,368 Bool values; full comparison and replay PASS |
| Six F32/F64 classifications | 564 inputs / 3,384 calls / 32,616 Bool values; full comparison and replay PASS |
| Empty construction | 150 cases: 90 accepted, 60 transaction refusals, 84 retained-root views; the six original huge-empty differences and 18 unary calls PASS |
| Finite legacy coexistence | 423 frames / 1,494 checks / 3 sessions and complete independent rollback replay PASS |
| Registered source profiles | All 19 complete source profiles and existing-output, unknown-profile and wrong-tool controls PASS |

The three floating rows total 14,756 established calls. Their ordinary matrices
and additional controls consume 32,969 frames and 32,954 complete Owner
observations across 281 native processes. Controls retain 420 original refusals,
two additional mixed-dtype rollback transactions, 160 retained-view calls and
32 actual allocation failures with later smaller same-process successes.
The empty150 controller separately checks all complete Owner observations;
no extra independent empty-replay program is claimed.

[Same-image adapters and reports](../tests/rankn_float_complete_v1/README.md),
[classification qualification](../tests/rankn_float_complete_classify_v1/README.md),
and [combined identity and remaining gates](../tools/current_runtime/rankn_float_complete_v1/README.md)
retain the exact populations, source pins, durable exits and replay records.
Interrupted local attempts remain unverified; the results above are new ai395
executions with retained evidence. Full original35 (35 groups / 16,365 cases)
and separate public F64 (1,124 cases / 1,175 sessions) require their own actual
successor acceptance. Preparations are in progress and are not counted as PASS.
Canonical800 and default integrated1409 remain unchanged. The fixed complete
PyTorch target remains 2,590 native declarations / 688 derivative declarations /
17 subsystem contracts, with full-contract closure 0 / 0 / 0.

## Native floating comparisons and empty geometry (2026-12-13)

The comparison1577 successor implements F32/F64 eq/ne/lt/le/gt/ge with native
IEEE bit comparisons and independent Bool outputs. Its own two 30-object cold
builds, 916 input pairs, 5,496 calls and 43,368 results pass fixed actual Torch
comparison of all output fields. Complete native replay covers 9,218 frames and
9,160 Owner observations; 172 refusals, 60 retained-view comparisons and
12 actual allocation failures with same-process recovery also pass.

The separate two-function empty-geometry repair passes 150 boundary cases on
its core1563 parent: 90 accepted constructions, 60 complete transaction
refusals, 84 retained-root views and the original six large-empty inputs'
18 unary operations. Its geometry scan preserves left-to-right unsigned64
numel-prefix overflow behavior and the existing nonempty resource limits.
18 other fixed-Torch/native resource-domain differences remain explicit.

These are independently tested increments. Their final combined image and the
full original35/F64 acceptance gates require their own actual executions.

[Comparison source and actual results](../tools/current_runtime/rankn_float_compare_v1/README.md); [empty-geometry repair](../tools/current_runtime/rankn_empty_tensor_v1/README.md).

## Shared floating core1563 (2026-12-13, America/New_York)

F32/F64 add, sub, mul, true division, neg, abs and sign now execute on the same
complete 1,563-function / 30-object HIA image. Both full parent byte inverses and
two independent cold builds pass. All five unchanged families pass 2,732 inputs,
5,876 calls, 52,964 result words and the fixed actual Torch comparison of all
eleven output fields; 16,976 native frames and 16,804 complete Owner observations
were independently replayed. Mixed dispatch, protocol refusal, retained views
and real allocation failure/recovery controls also pass.

The unchanged finite legacy scenarios separately pass 423 frames / 1,494 checks
and complete independent rollback replay against the fixed 1317 baseline. This
finite regression does not replace original35 or the mandatory public-F64 gate.
The six large-empty unary construction differences, general promotion, AD,
out/in-place, accelerators and complete upstream contracts remain open.

[Complete HIA implementation and actual qualification](../tools/current_runtime/rankn_float_core_v1/README.md).

### Shared arithmetic1551 actual integration (2026-12-12, America/New_York)

Both F32/F64 binary and true-division families now execute on one newly cold-built image. The four unchanged populations pass 2,168 cases / 4,184 calls / 36,656 words, actual fixed-Torch comparison of all eleven output fields, and complete 12,992-frame / 12,856-Owner replay. Both parent source inverses, two independent builds, mixed dispatch, original refusals/views/OOM recovery and reader corruption controls pass. [Complete source and retained records](../tools/current_runtime/rankn_float_arithmetic_v1/README.md). Canonical promotion, original35/F64 and full contracts remain open; closure stays 0/0/0. Float unary and comparison siblings require their own final integrated-image execution before any combined claim.


审计更新：2026-12-12（America/New_York）。完整目标仍由 [full-acceptance.json](../compatibility/full-acceptance.json) 固定；当前 canonical 源码仍是 800 函数／15 单元。

## 最新后继：F32 binary1525 与共同 indexing1511

最新已执行算术后继为 **1,525 个 HIA 函数／29 个全新对象**，源码
`d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593`，
ELF `eb641af04e5249e0816d5ff6fca2f3558613e0ff8864ba0b414e3b307386413d`。
Opcode164 实现 CPU F32、rank 0–64、无梯度的 tensor/tensor add、sub、mul，
包含广播、普通 stride、默认输出布局和独立输出 Storage／Version。
完整源逆像恢复共同 1511 父源码；只替换 outer dispatcher，另外 1,510 个父函数体不变。
源码逆像证明变更边界，不把父映像的数值资格迁移给新 ELF。

实际原生矩阵通过 **496 组／1,488 次运算**，31 子进程、3,503 帧、3,472 份完整 Owner，
并完成原始传输和物理字节回读。检查包括输入不变、输出独立性、释放输入后输出存活和最终回收。
累计 2,427,011,328 Owner 字节以 2,976 个完整 Owner、8,028 个压缩块无损保留。
全冷构建与执行共 **11,613 个原始文件／68,947,547 原始字节**已发布；压缩分片合计 17,271,405 字节，
独立归档读取器已核对每个文件的原始字节、权限和完整成员集合。

实际 PyTorch 参考生产者已完成 496 组／1,488 调用，严格独立参考读取与最终输出布局联比另行验收。
原生回读使用独立 wire 解码器，但与原生控制器共享语义 checker；它不是第二份独立数学 oracle。
完整范围、真实进程和原件见 [F32 binary1525](../evidence/rankn-f32-binary1525-native-20261212/README.md)。
NaN／Inf 全域、dtype promotion、任意 scalar alpha、AD、设备和完整上游 API 未由这个有限矩阵覆盖。

### 同期索引、视图与填充

| 映像 | 实际完成 | 仍独立验收 |
| --- | --- | --- |
| shape1498 | 1,642 输入／159,598 请求；136,966 成功、22,632 既定错误；103 子进程、30,945 帧、55,116 完整 Owner 和全部回读通过 | [源码与小检查点](../evidence/rankn-shape-views1498-native-20261212/checkpoint/README.md)已发布，完整大体积原件另存 |
| gather1505 | 4,710 成功输出与实际 Torch 完全一致；74 子进程、23,624 帧、28,260 完整 Owner 与全部新输出生命周期回读通过 | [固定范围和小报告](../tools/current_runtime/rankn_gather_v1/README.md)已发布，完整大体积原件另存 |
| fill1504 | 168 组／672 fills／336 views；共享 Version、原身份、别名变化及最终释放通过；实际 Torch 七原件和独立参考读取通过 | [当前检查点](../evidence/rankn-fill1504-native-20261212/README.md)已发布，冷构建／原生大体积原件另存 |
| indexing1511 | 完整合并 shape1498、gather1505、fill1504；双父源逆像、29 对象、30 编译链接进程与固定 ELF 已核验 | [共同源检查点](../tools/current_runtime/rankn_indexing1511_v1/README.md)已发布，同一 ELF 上三个普通成功域的组合执行单独进行 |

较早 index-views1488 的大体积原件归档发布未完成，不能将远端保存或字节核验写作已随 Git 提交。
各候选的已公开档案与外部依赖分别记录，不能把不同 ELF 的有限成功数相加成共同映像验收。

### Original35 的原失败与 V10 修正

1466 的 V9 全 35 组实际为 **32 PASS／3 FAIL**：Sum32、F64、Half。独立必需的
F64 view **1,124 例／1,175 会话**及全部 33 source gates 在那次执行通过；它们不改变三个入口组的失败。
V10 完整准备已通过三阶段，六 adapter 完整源逆像已重核；Sum32 针对性执行通过 32 例／626 事件，
后续原 qualifier 纯读通过。F64／Half 的新成功查询条件错误要求 Owner 地址不变，
而成功事务允许 clone/commit 后迁移地址；三个原始查询保持全部 699,024 Owner 字节不变。
修正仅移除成功查询地址等式，保留完整字节、19 项元数据／Storage／Version 检查及全部失败条件。

[49 文件源码与针对性证据](../evidence/kernels1466-original35-v10-source-focused-20261212/README.md)已发布。
完整 V10 的 33 source gates、独立 F64 和全 35 组仍按实际后继执行另行验收；针对性结果不合成全 35 组 PASS。
1525 原域接入保留所有原判定、源码逆像和两次真实冷编译条件；恢复副本不算第二次编译。

完整目标仍为 **2,590／688／17**，完整合同闭合 **0／0／0**，整体 **HOLD**。
默认 canonical800 不变；旧源码、许可证和原失败只在活动消费者实际迁移后退休。
下方 canonical 和历史候选保留各自源码、映像与实际验收范围。

## 已完成的 canonical 800 原生资格与独立读回

原 GitHub [运行 47665805461](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/47665805461) 实际执行并通过了完整 **35 组／16,365 例**，以及独立必需的 **F64 view 1,124 例／1,175 会话**。实际 checkout 为 `4f5cbea88450a680cdca568356ad85b97abd7c19`；workflow head 为 `844ac490983468e0d6e3c436cd877f5ad1552af0`。这两个身份分别保留。

完整原始 artifact 为 1,380,868,840 字节，SHA-256 `6b80560cbf98155b051d1f595927540e8c711eee5d8a7e214a9c364d14d85c12`。独立审核逐项核对内层归档的 346,786 个成员、字节哈希及模式、701,358 项输入声明、单一 XZ 流与 TAR EOF，以及所有原始生产进程退出状态、原判定、数值和资源分母。详见[独立审计及完整原件身份](../validation/current-runtime800/native-execution-20261208/README.md)。发布的小包保存审计脚本、结果、输入映射与原账本快照；它不冒充 1.38 GB 的完整原件。

| 已实际验收的 canonical 身份 | SHA-256 |
| --- | --- |
| 800 函数 HIA 源码 | `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c` |
| 15 单元主 ELF | `083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5` |
| 原完整 35 组报告 | `8902034222a31bd71cddc1c4af37f13747db85a2af57efacc4ae8e094f0917ef` |
| 原严格 F64 view 报告 | `c5135d0c98f5941f22a01f03f207fa310589bfe708f210e5b75ccc2d38977c3f` |

F64 view 严格运行包含 852 个接受案例、272 个预期错误、55,530 帧、391,786 项检查，以及三个真实分配失败和同请求恢复。原 35 组的所有分母、来源检查、单独链接的 Generator 探针及显式旧请求后继全部保留；额外 view 案例没有加进 16,365 的分母。

独立读回时，541 个原跟踪输入与活动提交的字节一致：479 个直接读取工作区，62 个读取实际 Git blob。当前两个状态账本随后按已发生的原生执行更新；原执行时的账本及资格计划完整保存在审计包中。因此这里不声称更新后的全部 541 个文件仍逐字相同，也不把状态更新算作新的数值执行。数值源码、观察器、原比较器、固定工具和 oracle 身份没有因状态更新改变；原资格计划保留其预声明字节。

## 后继集成与仍开放的工作

独立扩展映像 919 函数／17 对象已经在同一映像上通过全 30 组；GitHub [运行 48146296405](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/48146296405) 也完成实际原生执行及证据上传检查。完整 hosted 原件尚未做独立全量读回，不与 ai395 的已完成原件审核混同。

参数化 F32 Hardtanh 的 927 函数映像已通过独立双冷构建、3,160 例组件资格，以及**完整 31 组共享映像回归**。原生运行 job `1a25761c837-e37d-1e1a3` 和独立第二次读回 job `1a25779267d-e37d-1e327` 均权威退出 0；完整 run.json 的 SHA-256 为 `9efed8f296af950616b0671b278d9c7e58a8b423af77f0655d3c8e5106e3a5e9`。第二次读回核对 314 个外层输入、291 个参数化组件输入、282 个固定 clamp 输入、58 对子进程双流及同一组 17 对象。见[全 31 组原始结果](../tools/current_runtime/parameterized_hardtanh_integration/evidence/native-execution-20261208/README.md)。

参数化组件的八个完整原始执行目录、9,539 个文件、独立附加见证和实际通过的离线验证器已在 `4526402a690e94e6bba12e8bbdb7751afc390028` 发布，见[完整组件证据](../tools/current_runtime/parameterized_hardtanh_f32/evidence/native-execution-20261208/README.md)。全 31 组大型归档已完成封存和严格离线读回，分片发布尚在进行；小型结果文件不冒充完整归档。

927 的原始严格 F64 view 迁移已实际通过全部 1,124 个张量案例，但总体仍为失败：旧 Half/BF16 拒绝请求现在成功，旧未知 opcode 125 现在注册为卷积。为四项建立显式继任检查后，活 Half 视图的完整 Owner 审计又发现真实原生缺陷：旧 half_dtype_audit 错误要求合法视图字段为零。原始失败及完整现场保留；一函数独立修复已冷编译，正在接受严格合法视图与字段破坏检查。新的 binary64 LeakyReLU 和修复后的 933 函数共享候选仍待完整数值资格，不接替已验收的 800 canonical。上述扩展结果不转移为 canonical 35 组或 F64 view 的资格；后继仍需真实执行这些矩阵。

独立 F64 packet 消费者的原严格 sqrt 比较仍为 **4／55 失败，1,984 处位差**。精确有理数审核显示这 1,984 个 native 结果落在正确 RNE 区间，Torch 参考不在该区间；这解释了差异，没有改变原 bitwise 失败。该独立函数不是公开 Tensor F64 sqrt，通用兼容性和消费者迁移仍未完成。

全目标仍包含 **2,590 条原生声明、688 条导数声明和 17 项完整系统合同**。生产完整合同验证器注册表为空，完整声明／导数／系统闭合数仍为 **0／0／0**，整体 **HOLD**。当前完成的是有明确源码与映像身份的有限 CPU 资格。

## 2026-11-21 原始过程记录

以下保留当时的构建、探索、失败与待验条件。关于 canonical 800 尚待严格运行的旧时态，由上方 2026-12-08 原件审核结果更新；历史探索报告本身没有改标。

审计日期：2026-11-21。当前源码与映像由 [manifest](../tools/current_runtime/source/manifest.json) 固定，完整目标由 [full-acceptance.json](../compatibility/full-acceptance.json) 固定。

## 当前状态

历史主线775提交 `e9444902df9878060ab389a70ee957c1b7f4a887` 的29组／13,851例完整运行，现保留[原件绑定的精确主线读回记录](../validation/current-runtime775/EXACT-MAIN-REVIEW.md)。该记录属于原775映像，不能转移为当前800或任一合成候选的验收。

当前候选有 **800 个 HIA 核心函数、15 个编译单元**。原统一入口的 **35 组、16,365 个有限案例**全部保留，新增独立必需的 **F64 视图 1,124 例／1,175 会话**。800 已有本地探索执行和完整物理读回；严格参考、完整原 35 组、最终 800 CI 和原件独立验收仍待实际完成。局部结果、源码准入和语法检查均不授予候选整树资格。

稳定主线已合入 [PR55](https://github.com/TrillionniumFoundation/HeptaTorch/pull/55)，合并提交为 `e9444902df9878060ab389a70ee957c1b7f4a887`。该提交与实际测试合并树一致；六个工作流、16项检查成功，包含29组13,851例的完整当前运行。原始Current及Native产物已独立读取。本文形成时，797 前驱 [PR56](https://github.com/TrillionniumFoundation/HeptaTorch/pull/56) 的 Current 工作流仍运行；其候选提交 `d01b4ba4763f01c3853ba50dcf32b3644e5c972a` 不写成已验收合并。800 后继必须接受自己的完整验收，不能沿用前驱结果。

全量目标仍是 PyTorch v2.15.0 提交 `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` 的 **2,590 条原生声明、688 条导数声明、17 项完整系统合同**。10项系统进行中、7项开放，三类完整闭合数均为 **0**，整体 **HOLD**。当前实现面向 Linux x86-64 CPU、rank0–4及选定类型／布局；完整前端、设备与高阶 AD 等要求继续开放。

| 当前800身份 | SHA-256 |
| --- | --- |
| 完整 HIA 源码 | `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c` |
| 主 ELF | `083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5` |
| Manifest | `a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85` |

## 800 的公开 F64 视图与实际局部证据

本轮只扩展有界无梯度公开 F64 `as_strided`，保留 rank0–4、原始请求字节、Storage/Version 别名和根对象生命周期。新增空视图助手保留实际 Torch 接受的有符号空形状及至 `INT64_MAX` 的空视图元素偏移；原非 F64 构造路径、普通偏移所有权边界、原 AD 与反向函数继续保留。高位标记仅表示空 F64 视图的元素偏移，不能当成数据地址或存储跨度；所有权核验要求真实零维度、13 个原无梯度字段、完整 84 字描述符及全部 8 张 Owner 表。详见[视图合同](native-public-f64-views.md)。

完整 800→797 源码逆变换恢复固定 `c73a7cb4…` 前驱的所有字节：修改 `bind_alias`、`so_tensor_live`、`to_command`、`to_strided_view`、`f64_dtype_audit` 五个函数，追加三个空视图／偏移核验函数，其余 **792 个原函数逐字不变**。两次独立冷构建重新生成全部 15 个对象，得到表中相同 ELF；本地实际 `build.json` SHA 为 `42dba19e56de656b5546dfc8cb756f157764318aa8b6e17b82253dd265485bf9`。这些是构建和源码证据，见[800 源码摘要](../validation/current-runtime800/source-review.json)。

| 800 本地探索范围 | 张量案例 | 接受 | 错误 |
| --- | ---: | ---: | ---: |
| 原始视图集（含原 case187 的显式成功后继） | 188 | 178 | 10 |
| 有符号空形状家族 | 841 | 606 | 235 |
| 宽维度边界 | 20 | 13 | 7 |
| 空视图元素偏移边界 | 75 | 55 | 20 |
| **合计** | **1,124** | **852** | **272** |

实际 1,175 会话由上述 1,124 例、3 条别名链、3 个分配恢复家族、1 个含 19 项协议控制的会话和 44 项 Owner 控制组成。完整局部执行和独立物理回放得到 **55,530 帧、391,786 项断言、30,180 次 Owner 读取、10 次映射读取**；三个分配家族分别核对真实失败及同请求恢复 256 个别名。合并后的最终比较器也完整回放了这 1,175 会话。它们使用本地实际 Torch 观察，但**未取得严格安装来源资格**；新的严格 `run.py` 正向完整执行尚待 CI，不能把这些探索报告改标为严格 PASS。[800 原生摘要](../validation/current-runtime800/native-review.json)固定原始记录摘要及适用范围。

原 F64 87 个入口请求分为 **61 个保留拒绝＋24 个既有数值后继＋2 个视图后继**，原请求和原 48 例分母不变。对 797 与 800 执行同样两条原请求、相同 setup/teardown，并纯回放完整原帧、Owner、模式和 EOF：总数由 15 帧／34 项断言变为 41 帧／180 项，差分为 **＋26 帧／＋146 项断言**。原 Owner blob 从 5 个增至 10 个，完整单 gzip 流均已读取。因此完整 `f64_48` 的新**待验预期**为 **3,285 帧／18,069 项断言／631 个 Owner blob**；完整 87 请求、48 例和 35 组未在这次差分测量中执行。`public_f64_logical192` 保留 192 数值例和所有控制，仅一条原无梯度视图 scope 请求改走完整成功后继，另一条 AD 拒绝保留。

800 的第四次源码准入实际通过 22 项检查，绑定 224 份合同源文件、56 个完整 HIA 函数及 16 模块／33 项身份；26 项原 F64/Half Owner guard 控制通过；14 项源码准入反例及19 项 F64 封存反例重新通过。独立实际800构建读取器控制确认旧缓存不再代替已绑定源码：原73项输入、15对象、16份编译／链接收据全部读取，仍不执行原生或Torch数值。16 份 Python 源文件、22 个 workflow shell 步骤、7 个内嵌 Python 块及 Make 调用顺序的检查仅证明语法和启动配线。最终文档、源绑定或树发生变化后，须在精确最终树重新执行相应准入及所有严格门。上述检查不运行完整 35 组，也不计入数值案例。

## 保留的797前驱修复

| 原生路径 | 原行为 | 当前 HIA 修复 |
| --- | --- | --- |
| 无梯度 `matmul`／`linear` | 有效矩阵输入导致 SIGILL | 直接传入活输入的能力和几何；保留原 AD 数值助手 |
| 无梯度 `softmax`／`log_softmax` | 有效输入被拒绝 | 直接传入操作种类、axis及输入，无须临时写入 AD 边 |
| 无梯度卷积／池化／按轴归约 | 错误拒绝或错误结果；继而影响 layernorm、cross_entropy | 新前向助手读取实际输入和输出几何，输出需要梯度时仍走原助手 |
| 无梯度 `cat`／`stack` | cat 覆盖前半输出，stack 导致 SIGILL | 原生布局与元素复制使用完整输入列表、axis和实际输出 |
| `layer_norm`／`batch_norm` | 24个转置输入案例的输出步长错误 | 用原生连续复制及原 AD17 保证结果布局；batchnorm保留实际要求的channels-last |
| 非连续 `linear` | 3个有效案例的输出 Version为0，实际Torch为1 | 按固定参考的融合／非融合条件设置新输出版本；保留之后的实际变更检查 |
| 单例维度 `batch_norm` | `[2,3,1,1]`、`[2,1,2,2]` 的channels-last输出虽被判连续，步长仍与Torch不符；有梯度和无梯度共4个实测失败 | 在新输出的连续分支调用已有 `incoming_contiguous_layout`，规范化单例维度步长；其余796个函数、输入、Version及分配行为保持原字节 |

线性层版本规则另外由固定上游 [Linear.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Linear.cpp) 和324次实际Torch观察核对。矩阵乘法的vector×matrix版本差异也保留独立观察。它们是实现依据，不能代替当前完整门。

797 前驱相对固定781源码修改 `linear`、`reduce_axis`、`softmax`、`layernorm`、`batchnorm_eval`、`conv2d`、`pool2d`、`matmul`、`tensor_join` 九个原函数，追加16个函数；其余 **772 个原函数逐字保留**。相对775的完整合成逆链则为15个修改、22个新增、760个原函数不变。全部原反向函数、record和原AD数值助手保持原字节。两次新冷构建重新编译15个单元、分别执行16个编译／链接进程，得到相同ELF；源码逆链和编译结果各保留自己的资格范围，见[源码审阅](../validation/current-runtime797/source-review.json)。

## 保留的797分版本探索验证

| 映像及范围 | 案例 | 原生会话 | 帧 | 断言 | 完整Owner |
| --- | ---: | ---: | ---: | ---: | ---: |
| 冻结前身797：`forward_nograd` | 462 | 465 | 12,108 | 48,630 | 3,609 |
| 冻结前身797：`join_forward` | 414 | 416 | 14,256 | 53,638 | 4,050 |
| 冻结前身797：原 `spatial_forward` | 320 | 323 | 10,513 | 57,082 | 3,201 |
| 797修复映像：原320＋24个空间回归 | 344 | 347 | 11,545 | 62,006 | 3,477 |
| 797修复映像：独立布局／版本探针 | 212 | 212 | 10,030 | 43,463 | 2,638 |

冻结前身的完整来源与观察保留在提交 `9262b4e77b06c1f05d70eb4d8df28a1df01d1b32`；其源码为 `0061acfa…`、映像为 `955ffc99…`。其中三组保留691个实际反向对照、join中的194个未定义梯度检查、123项协议控制、8次成功及31次失败同帧事务、8次实际分配失败与相同请求恢复。该前身还实际执行signbit97、typed_index_select866及indexed_f32 331。

797 的 `1ea247df…` 映像重新执行全部344个空间案例及3次真实OOM／相同请求恢复，包含186个反向案例、258个梯度张量及原28项协议控制；原320个案例记录逐项不变。独立212个布局探针在前身产生4个步长失败，在该797映像全部通过。原失败、完整响应、Owner及EOF均按原结果读回。原生修复只增加7条指令，没有新增分配。其他组仍须在最终精确树上完整执行，冻结前身结果保留自己的源码与执行身份。

本机参考缺少原始pip安装报告和direct_url元数据，因此这些结果都是**探索验证**。新的默认严格入口必须拒绝它们，不得通过改报告标记或移用旧源码的PASS取得生产资格。[原生观察记录](../validation/current-runtime797/native-review.json)保留各版本真实报告、源码／ELF和来源范围。这些前驱结果不转移到800；其完整35组仍需在同一新冷构建和精确Git树上执行。

797 的该映像还实际通过Generator的原native11、entry59及dispatch37共107个案例，产生1,738个持久会话帧。纯读取复用27条原生产读取器语句，重核356份执行输入、18,487份物理输入和全部15个当前对象及独立链接映像。原局部驱动器在随后读回阶段的NameError保留为失败；单独完成的纯读回只授予这107例范围，剩余oracle24及完整131例仍要求严格CI。

## 参考来源与独立验收

独立复核实际复现了旧来源检查的缺口：同时改 `_C` 或 `torch/__init__.py`、安装RECORD及收据摘要，原11项缓存检查可以继续为真。新来源核验保留原11个表达式，并增加固定官方wheel的完整原字节和独立成员锚。官方wheel固定SHA为 `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`，209,530,490字节、13,337成员；完整CRC、原RECORD和文件身份已独立读取。

每个新参考在实际数值执行前后核对12,567份不可变安装文件，共751,277,549字节，包含12个共享库；这些原始安装字节和wheel只保存一份共享快照。纯读取器重读完整快照、安装／PEP610／pip实体、实际进程意图、代码映射与双流EOF。原安装RECORD的自报摘要不能替代官方成员锚。映射中的外来或已删除库、无执行权限的代码段和非法地址范围必须拒绝。所有原数值容差、错误、资源和Owner比较保持不变。

[800活动计划](../validation/current-runtime800/qualification-plan.json)、协调器、工作流和封存器的原35组／16,365例与独立 F64 视图门必须一致。前驱14项准入拒绝控制、4套AsStrided、3套资源准备及完整参考来源反例继续保留；800新树须实际执行对应准备和读取。官方wheel准备先于需要绑定它的源码准入，完整原安装、来源和准入步骤的检查条件均保留。

最终来源读取器的14个完整输入篡改反例、16个映射解析反例及1个完整读取器下合法排序的外来已删除库反例全部被拒绝。实际完整wheel／安装快照及搬移读取通过，原683严格参考的15份实体／11个原条件也保持可读。来源反例只验证读取器拒绝具体篡改，不是新的数值案例或完整CI资格。

## 前驱证据及失败保留

PR55原29组／13,851例的完整Current包、277,502个成员、349,065项输入绑定和587,749对物理帧已独立核对；它不能授予797或800资格。683前驱的Native门已成功，14份原ZIP共27,049成员、7,137个压缩流及23份历史143恢复收据已独立读取。Native整作业日志仍有工具检索缺口，不能用状态摘要补充声称读过的内容。

PR52、PR53、PR54及778／781准备失败保持原始状态。683候选的最终Current运行有30／32组通过，Generator131和Half47在原生执行前失败。此次定位并修复Generator manifest中的旧778标签、独立读取器的4处旧标签，以及Half后继误用历史源码常量的问题；新的早期检查实际进入对应来源绑定语句。数值、Owner、来源及EOF比较保持原判定。完整新树仍需实际执行这两组。

683 RNG的185个实际案例和原11项来源条件通过，但最终读取器发现Torch导入后的cache环境变化而失败；新实现事先明确该输出目录下的cache路径，继续要求完整环境相等。旧独立F64组件仍保留严格sqrt的4／55失败；早先的1,984处差异记录及683原诊断中标为AVX512的4,008处差异不改写为PASS。该旧sqrt没有接入当前公开F64 unary。

## 清理和仍需迁移的消费者

当前生产目录保留800完整源码与15个活动单元。未发布799候选过程计划已从候选目录移除，是本轮唯一新增清理项，**7,804字节**；[800清理摘要](../validation/current-runtime800/retirement.json)固定原字节与模式，并记录从既存checkpoint逐字、逐模式恢复的验证。未删除远端文件或已发布历史证据。797计划及原始审阅继续保留历史范围。以下18份退休记录属于此前797清理，不再次计入800删除量。13份781分区、4份被替代元数据及1份无活动读取的重复RNG交接摘要，共 **18份、2,654,116字节**，按固定提交 `683adf048bf083d4f1116a5ef711d18a36f39e24` 退休；[逐项清单](../validation/current-runtime797/retirement.json)保留路径、Git blob、SHA和模式。源码逆变换、独立参考、原失败及许可证继续保留。

RNG packet消费者使用本次完整冷构建的 `rng03.o`，只另编译5个原入口／字节／错误处理函数，保留原74／76／10／25共185项，不恢复旧143应用。其最终严格新树CI与原件验收仍是迁移完成条件。Native、旧独立F64工作流和显式历史Make目标仍从固定历史恢复143源码；旧实现的完整语义迁移尚未完成，见[实际依赖](runtime-dependencies.md)。

新的 [F64当前对象消费者](../tools/current_f64_consumer/README.md) 已接入当前工作流，编译3个仅改符号名的原入口／字节写入／sqrt函数，另外11个原函数逐字复用当前对象；实际链接全部15个对象，不恢复143源码。797前驱消费端映像的CPython55例、5组sqrt诊断、原RNE55例和18个整数边界控制经过155次原生进程、123批参考及独立物理读取。这些局部结果不授予800消费端资格，严格PyTorch及当前对象消费者仍须由各自新树CI核验；原sqrt严格差异继续为FAIL，组件RNE资格单独报告PARTIAL。19项封存拒绝控制全部通过；新纯读作用域重核1,021个最终root路径输入及完整CPython原始数据。旧F64工作流在本候选继续保留；其退休须另有替代路径的严格执行和完整原件验收。全树清理审计也未把重复文件自动判作垃圾：Native和显式Make仍依赖的旧来源、动态读取输入、原比较器、许可证与历史失败不删除。

生产完整合同验证器注册表仍为空。删除过程文件、局部案例通过和来源补强都不增加完整声明或系统闭合数。

## 17 项完整系统要求

| 系统 | 状态 | 主要剩余实现 |
| --- | --- | --- |
| 模块 ABI | 进行中 | 完整公共 Tensor ABI、签名／效果、外部资源来源及资源图 |
| Storage 生命周期 | 进行中 | 外部／设备分配、custom deleter、并发强弱引用、持久恢复 |
| dtype/layout | 进行中 | 全类型提升／转换、任意 rank、complex/sparse/nested/quantized、设备语义 |
| 原生声明 | 进行中 | 2,590 条完整合同、生成变体及 backend/dtype/layout 组合，关联 688 条导数 |
| 视图与 mutation | 进行中 | 全索引／overlap／stride／out/inplace 与别名、Version、错误行为 |
| AD 与 transforms | 进行中 | 前向／高阶 AD、create_graph、hooks、custom function、checkpoint、vmap |
| 前端与 dispatcher | 开放 | Python/C++ 公共对象／异常、schema/meta、override、context 和扩展注册 |
| NN | 进行中 | Module/Parameter/buffer 树、train/eval、attention/recurrent 及完整 functional |
| 优化器 | 进行中 | 全优化器／scheduler、参数组、state_dict、可微／capturable／设备模式 |
| RNG 与确定性 | 进行中 | 全分布、设备 Generator、并发状态及确定性控制 |
| 序列化 | 开放 | checkpoint 格式、alias、map_location、兼容、中断及分布式恢复 |
| 加速器 | 开放 | CUDA/ROCm/MPS/XPU 分配、传输、stream/event、kernel、同步和错误 |
| 分布式 | 开放 | rendezvous、process group、collective、异步失败、DDP/FSDP/DTensor |
| compiler/export | 开放 | 图捕获、符号形状、分解、AOT/compile/export、fusion 与产物兼容 |
| 数据管线 | 开放 | Dataset/DataLoader、worker、多进程、pinning、采样、重放与取消 |
| 平台与打包 | 进行中 | 其他平台／架构、安装、扩展及 profiling 接口 |
| 最终集成 | 开放 | 全上游／应用／性能／资源／错误验收及最终替代路径清理 |

下一阶段的依赖顺序见[执行计划](continuation-plan.md)。`make acceptance-status` 验证账本及源码注册的完整契约证据；`make full-acceptance` 当前返回 2／HOLD，因为各项完整原生合同及其完整验收运行器尚待实现。
