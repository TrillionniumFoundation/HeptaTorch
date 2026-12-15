# HeptaTorch

HeptaTorch 使用 HIA 实现张量、存储、视图、梯度、随机数和参数更新，直接生成 Linux x86-64 原生可执行文件。Python 用于构建和独立验证；独立 PyTorch 参考用于检查结果。

**完整 PyTorch 重写尚未完成。** 仓库固定目标为 PyTorch 2.15.0，包含 **2,590 条原生声明、688 条导数声明和 17 项完整系统要求**。当前完整合同闭合数仍为 **0／2,590、0／688、0／17**。内部 HIA 函数数和有限案例数不计入这些闭合数。

## 当前实现和实际验证

| 路径 | 已完成的实际工作 | 尚待完成 |
| --- | --- | --- |
| [原F64第65帧完整诊断](evidence/f64-original-packet65-full-diagnosis-v1/README.md) | 原只读恢复实际0，27角色、65帧／53 Owner／12完整正文8388288字节；ROOT核完整491部分及53 dispatch／139块源码路由。原125响应确为7／零records、完整Owner回滚一致。 | 原测试期望4的FAIL保留，失败后maps及后续factory未观察；其它1174项仅原报告声明。独立两处125→999后继仍需自身完整1124／1175验证。 |
| [原public-SGD五组／283差异完整恢复](.github/workflows/public-sgd283-recovery.yml) | [八份固定只读恢复源](evidence/public-sgd283-original-recovery-source-v1/README.md)及14输入／158667字节已核；原checker实际0，26 AST／2 shell、五组288步合成解析、15负向控制；20原controller体和完整正逆保持。 | 固定原49446551338／artifact16836126791，先核整ZIP／TAR／39074成员，再恢复所有五组原wire／Owner／观测；原UNKNOWN不重试，原283保持OPEN。新push原件下载待结果，不执行产品。 |
| [SavedOriginal2115同次原16完整集成](.github/workflows/typed-saved-original2115-native16.yml) | [十一源／完整原件](evidence/typed-saved-original2115-native16-source-v1/README.md)已核；静态checker实际0，60固定输入／25生成／6整逆／9原helper／19 shell／24步骤。ROOT当前62输入／25032448字节、原18父体及18487字节16例计划通过。 | 自身SOURCE＋双39／80／123之后才绑定ELF；计划16例／776帧／2472 Owner／336控制，392×17快照、160×4关系、128 Saved／80 unpack／32 Version拒绝。新CI实际待结果，完整合同仍开放。 |
| [SavedOriginal2115正式SOURCE＋双冷构建入口](.github/workflows/typed-saved-original2115-source-cold.yml) | [九份正式源及完整证据](evidence/typed-saved-original2115-formal-source-v1/README.md)已核；原SOURCE实际0，2115函数／23137块／91728指令、39单元；checker实际0，33输入／9整逆／29原helper。ROOT核35输入／22056531字节并补齐只读冻结draft依赖。 | 新push同次SOURCE＋双39／80工具进程／123产物与后续原16例验证待结果；未来ELF和pair身份未绑定。默认800／15、完整合同0／2590、0／688、0／17保持。 |
| [2090同次构建原270入口](.github/workflows/inherited270-saved2090.yml) | [十源／538798字节](evidence/inherited270-saved2090-source-v1/README.md)和77输入／41589475字节已核；静态checker及真实只读argv子进程实际0，39＋5 AST／20步骤／16 shell。ROOT全部800 ABI、四Owner原体及完整正逆通过。 | 同次SOURCE＋双38／120后生成十源并重绑87输入，执行原270／284帧／14拒绝／11来源条件。新实际待push CI，其他34组、F64和283保持独立。 |
| [SavedOriginal220官方16完整原件](evidence/typed-saved-original220-reference-complete-v1/README.md) | 原49506904238实际SUCCESS；整3079431字节ZIP／124成员／94正文20407159字节全读，原reader558eb0及ROOT064952均0。16例／304检查点／392×17／160×4关系／128 Saved／80 unpack／32 Version异常完整保留，16原行与job日志逐字一致。 | 仅原官方参考及只读证据；私有12567安装正文和909MB primary未本地读取，不计HIA/native比较。2115同次完整比较仍待自身结果。 |
| [Owned-SGD2090完整16＋5入口](.github/workflows/owned-sgd2090-original16-long5.yml) | [八份新执行源](evidence/owned-sgd2090-source-v1/README.md)及127完整输入／42132925字节当前树绑定通过；原checker实际0，78 AST／19 shell／23步骤。2044→2090完整正逆、5替换／46新增、31 optimizer体不变、15处verifier整逆均核验。 | 同次正式SOURCE＋双38／78进程／120产物后生成45份实际绑定源，执行原16例与5组288步、3736查询；零Version例外，历史283仍OPEN。[原run49504298857](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49504298857)在SOURCE启动前因formal父目录缺失失败，后续均未执行；[单行独占mkdir修复](evidence/owned-sgd2090-formal-parent-fix-v1/README.md)已完成完整逆像及原路径准入实测；新push执行待结果。 |
| [Saved2090原36严格集成入口](.github/workflows/typed-saved2090-native36.yml) | [十一份完整执行源](evidence/typed-saved2090-native36-source-v1/README.md)及57完整输入／24080023字节绑定通过；独立原checker实际0，10618字节报告逐字一致，28 AST／19 shell／24步骤及全部整逆保持。 | 同次运行先正式SOURCE、双38／78进程／120产物，再生成21份仅绑定实际ELF的执行源，运行36原生／纯读／官方全17字段与396四向关系比较；原49503631640的SOURCE到完整比较／postcheck均SUCCESS，归档参数错误令全run失败且无artifact。[两块归档修复](evidence/typed-saved2090-native36-archive-fix-v1/README.md)真实CLI夹具通过，等待新push全流程与原件。 |
| [保留原Tensor身份的Saved220／2115 HIA](tools/current_runtime/typed_saved_original220_v1/README.md) | [完整HIA源码](evidence/typed-saved-original220-source-v1/README.md)：25新增／7替换／2083旧体不变；[自身39对象／123产物冷构建](evidence/typed-saved-original220-cold-local-v1/README.md)通过。[原生16及ROOT完整回放](evidence/typed-saved-original220-native16-local-v1/README.md)实际0：776帧／2472 Owner／336控制／392×17快照／160关系，全部441原件恢复与420正文／190134528解码字节重放通过。 | 已覆盖Saved-only保活、同节点／UID重新公开、Version拒绝、两次晚失败回滚与两释放序；仅noAD／无历史／非view根域。官方原始身份参考与同次正式双冷构建配对继续；默认800／15保持。 |
| [Saved2090正式SOURCE与双冷构建](.github/workflows/typed-saved2090-source-cold.yml) | [原49495352864完整验证](evidence/typed-saved2090-original215-full-custody-v1/README.md)通过：2090函数／22845块／90104指令，双38对象＋两链接／78进程／120产物逐字一致，ELF8056832字节／f1d2815b…。全513正文／179480007字节、428＋240物理记录及1193重复绑定核验；原120读取器独立实际0。 | 此资格限于原2090 SOURCE与双冷构建；Saved36、Owned-SGD、270既有例和F64仍需各自同次执行及数值／Owner／Version比较。默认800／15保持。 |
| [Saved219官方独立36入口](.github/workflows/typed-saved219-reference.yml) | [原49490207168成功及ROOT完整闭合](evidence/typed-saved219-reference49490207168-v1/README.md)：36例／468检查点／756×17字段／396四向关系／288Saved事件全部通过；原716190字节JSONL与完整日志及compact逐字绑定。ROOT原checker全文结果一致，125成员／95文件及原23记录接收回放实际0。 | 公开unpack显式detach，仅授已声明219有限参考；严格native配对、原始220身份和autograd恢复独立继续。compact未含12567安装正文；默认800／15不变。 |
| [F64原失败帧恢复入口](.github/workflows/f64-view2077-original-diagnostics.yml) | [七份完整GET-only源及ROOT核验](evidence/f64-view2077-original-diagnostics-source-v1/README.md)：原21748字节ZIP/PAX reader不变，11处controller整逆；ROOT原checker实际0，5573字节结果逐字相同，完整6311087字节传输／132帧／六拒绝控制通过。已绑定原失败job的真实REST字段。 | 仅恢复固定788981579字节原归档的完整packet-controls与原report；125已是有效卷积opcode，真实原响应／Owner待恢复。999仅为未执行草案，原1124／1175失败保留。 |
| [2077原F64完整1124／1175入口](.github/workflows/f64-view2077-original1124.yml) | [完整15源码](evidence/f64-view2077-formal-source-v1/README.md)及静态门通过；[原49486911778实际失败](evidence/f64-view2077-original1124-failure-v1/README.md)中SOURCE、双38／120及安装完成，原报告55551帧／391954检查。ROOT完整API和127100字节原日志已核。 | 唯一报告失败为packet-controls的wire111视图＋suffix125状态拒绝；完整1124／1175尚未通过，原请求／响应／Owner正文及因果修复继续。默认800／15不变。 |
| [Typed Saved219／2090 HIA](tools/current_runtime/typed_saved219_v1/VALIDATION.md) | [源码](evidence/typed-saved219-source-v1/README.md)新增13函数、两处限定修改，2075旧体逐字保持；ROOT原composer三输出逐字一致。[自身38对象冷构建](evidence/typed-saved219-cold-local-v1/README.md)实际成功，ROOT182成员及原120读取器复核通过。[36原生快照生命周期](evidence/typed-saved219-native36-local-v1/README.md)完成1332帧、4032 Owner、540拒绝／回滚、756×17字段；ROOT全原件复核报告逐字一致。 [额外13＋独立6控制](evidence/typed-saved219-controls19-local-v1/README.md)及ROOT完整297文件／150帧／472 Owner回放已通过；首轮第14失败原样保留。 | [官方Saved36参考已成功](evidence/typed-saved219-reference49490207168-v1/README.md)，严格native配对待正式运行；原始Tensor身份、带梯度Saved／autograd元数据恢复独立继续。默认800／15保持。 |
| [Owned-SGD独立参考](.github/workflows/successor2044-owned-sgd-reference.yml) | [原210实际49479776759](evidence/owned-sgd210-actual-success-v1/README.md)已SUCCESS：24完整观察、五组288步、原十一来源及12567前后安装custody通过。ROOT完整API与63629字节原日志已核。原两次失败、具体旧环境变化键UNKNOWN及declared-cache修复证据保留。 | [双原compact完整恢复](evidence/owned-sgd210-original-compact-custody-v1/README.md)已完成；参考222成员／168文件／77635794字节及30源逐件核验，ROOT原重组报告逐字一致。独立参考未执行原生比较；历史283公开state差异OPEN。 |
| [Owned-SGD原生16＋5](.github/workflows/successor2044-owned-sgd-native.yml) | [原210实际49479776857](evidence/owned-sgd210-actual-success-v1/README.md)已SUCCESS：自身2044／37／117，21子进程、16138帧、33099全Owner、288步完整pure与官方对照；3736查询／10632值、失败0、Version例外0。ROOT完整API和116628字节日志已核。 | [82995008字节compact及完整报告](evidence/owned-sgd210-original-compact-custody-v1/README.md)已恢复：5312成员／5160文件／673899179字节和99源完整核验，ROOT从57载体重组通过。full安装正文仍未回收；2044资格不转给2077／2090／原35，旧283保持OPEN。 |
| [2075正式SOURCE与双冷构建](.github/workflows/typed-chain2075-metadata-v2-source-cold.yml) | 2075函数／22686块／89067指令／38单元的正式来源、完整逆像及解析已实际通过；[完整60成员包与ROOT原记录](evidence/typed-chain2075-metadata-v2-source-cold-v1/README.md)已链接。该源码本地44与42记录中的可见12字段对照均为零差异。 | [完整17字段回查](evidence/typed-chain2075-v2-full17-forward-layout-v1/README.md)发现119处前向sum布局差异：99 strides、20 contiguous；保留失败并继续HIA修复。新CI独立运行SOURCE与两组38对象／120产物，正式数值资格未通过。 |
| [2075原30／44正式完整入口](.github/workflows/typed-chain2075-metadata-v2-native.yml) | 接入独立SOURCE、双cold、原30参考、44原生子进程与全17字段回放；ROOT新70文件快照上的37模块、11模块整逆、真实六组四值关系与四类负控制通过。[完整源码](evidence/typed-chain2075-metadata-v2-native-source-v1/README.md)保留。 | 新CI运行结果待实测。2075原源码的119处sum布局差异仍失败，比较器不降低条件。 |
| [2077 HIA加法布局修复](tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/README.md) | 两个新HIA helper和一处Add分配调用修改，2074旧函数保持；自身38对象冷构建生成7999488字节／93f4d052…映像。ROOT[完整17字段回放](evidence/typed-chain2077-add-layout-native-v1/full17/README.md)核验30022字段和2920组关系，零差异；另[完整回放原44及独立42记录](evidence/typed-chain2077-add-layout-native-v1/native-records-v1/README.md)，所有请求、八类Owner、释放和回滚通过。 | 原26支持场景的119处布局差异已消除；独立42仍仅12字段参考。正式30／44入口已实际通过；ROOT完整CI产物回收、独立42全17对照及其他PyTorch合同继续。 |
| [2077正式SOURCE与双冷构建入口](.github/workflows/typed-chain2077-add-layout-v1-source-cold.yml) | [正式12生产源码](evidence/typed-chain2077-add-layout-formal-source-cold-v1/README.md)及ROOT33来源／11整逆已核。[实际49472579650](evidence/typed-chain2077-add-layout-cold-actual49472579650-v1/README.md)成功：2077函数／22721块／89254指令，双38对象及链接、78工具过程，120全产物逐字一致；ELF7999488字节／93f4d052…。 | ROOT已完整核对原API、日志和完整pair结果；37MB产物仍待ROOT完整回收／回放。此工作流没有执行ELF或Torch，数值验收由独立30／44入口继续，默认800／15保持。 |
| [2077原30／44正式完整入口](.github/workflows/typed-chain2077-add-layout-native.yml) | [原49476072020成功](evidence/typed-chain2077-native-actual49476072020-v1/README.md)：自身SOURCE、双38／120、官方30、十二绑定、44原生及17字段pure／after通过。随后[ROOT完整compact回放](evidence/typed-chain2077-native209-compact-root-v1/README.md)通过：192 TAR成员／158文件／34929277字节、原30例／31858字段；119745字节完整结果与原件逐字一致。 | 948346005字节full及原native Owner／12567安装正文仍待完整回收；compact只重放官方原记录及原完整报告，不把此有限2077资格转给2090／F64／SGD或完整autograd。 |
| [单条空view独立六例](.github/workflows/typed-view-chain218-single-empty-probe.yml) | [实际官方6例](evidence/typed-view-chain218-single-empty6-actual49465581026-v1/README.md)全部成功；ROOT原接收器完整报告逐字一致。随后[2077原生6例](evidence/typed-view-chain218-single-empty6-native2077-local-v1/README.md)实际通过：4386字段、354组四值关系零差异，六例Owner／释放／回滚均通过；ROOT完整207文件和原回放通过。首次梯度Version1、重复2、重建1为实际观察。 | 此六例的原生行为已有实测；仍不替代正式CI绑定、12567安装正文custody或通用autograd合同。原30／42计划保持。 |
| [原2073完整基线入口](.github/workflows/typed-chain2073-native-baseline.yml) | 原202运行完成SOURCE、双冷构建和完整30参考；[后继49459310054](evidence/typed-chain2073-native-actual49459310054-v1/README.md)实际走过全部12项绑定。 | 后继在first-backward关系方向断言失败，pure跳过；原失败保持。2075独立入口仅修内层Owner变量遮蔽与关系方向，继续严格四值比较。 |
| [多级view与双路径梯度汇合](tools/current_runtime/typed_view_chain218_v1/README.md) | 新2073候选实现逐边VJP、共同祖先typed汇合及私有中间view保留；完整源码重建与逆像通过。[实际双冷构建49444718663](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49444718663)已通过：两组38对象／78工具过程／120产物逐字一致，新ELF为7974912字节／d6d59384…。[ROOT完整ZIP与原读取器回放](evidence/typed-chain2073-cold-actual49444718663-v1/README.md)核对578成员、511文件及全部过程流。 | [30场景独立参考CI](.github/workflows/typed-view-chain218-reference.yml)保留26支持域与4域外观察；[实际30场景参考](evidence/typed-view-chain218-reference-actual49445420012-v1/README.md)已成功，发现6例Version／singleton布局与2例空汇合布局待对照修复；[42独立边界探针](.github/workflows/typed-view-chain218-leaf-fanin-probe.yml)已接入30空／12非空完整交叉，原30保持；新映像原生Owner与梯度语义仍独立验收。 |
| [原35生命周期后继入口](.github/workflows/successor2044-original35.yml) | [实际49446551338](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49446551338)通过原35例／6344帧／2590274比较、4正18反控制、11官方来源及117产物前后绑定。[完整原日志与ROOT复算](evidence/successor2044-original35-actual49446551338-v1/README.md)已封存。 | 原比较器保留的283处显式优化器state Version差异与Saved语义仍OPEN；真正owned-SGD独立对照继续，不计为完全语义吻合。此35是一个生命周期组。 |
| [原Cat4后继入口](.github/workflows/successor2044-cat4.yml) | 12源码／70输入、原4请求与完整响应、20个不变HIA kernel和全部整逆已复核；[完整源码与独立peer](evidence/successor2044-cat4-source-v1/README.md)保留。 | [实际49452637741](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49452637741)已通过同061d新37对象、4子进程、8Owner／8EOF及117产物回读；3份成功响应与1份容量扩展控制分开。ROOT已回收完整23MB ZIP与412正规文件。 |
| [原270后继回归入口](.github/workflows/successor2044-original270.yml) | 完整13源、47来源、800→2044全部声明和正逆已复核；原270数值／拒绝／Owner与11项官方参考条件保留。[接入及发布前路径修复](evidence/successor2044-original270-source-v1/README.md)已封存。 | [实际49440788231](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49440788231)已全部通过：270例／284帧／13,076数值比较、14拒绝对、11官方来源及117产物回读；[完整原件](evidence/successor2044-original270-actual49440788231-v1/README.md)已封存。三组原有限门现已实际执行309例（含独立容量扩展控制）；其余32组／16,056例和额外F64视图1,124例继续迁移。 |
| [Bool转置复制HIA修复](tools/current_runtime/transpose_copy168_bool2044_v1/README.md) | 当前c068自动梯度父源码上只修改一个dense函数，其余2,043函数逐字不变；新输出Bool规范为00／01。原72配方、144生命周期及严格17字段比较器保留。[双冷构建](.github/workflows/transpose2044-bool-copy-cold.yml)与[完整源码复核](evidence/transpose2044-bool-copy-source-v1/README.md)已接入。 | [实际双冷构建49430117073](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49430117073)通过：两组37对象／76工具过程／117产物逐字相同，新ELF为7864320字节／061d6502…。[统一新映像CI](.github/workflows/transpose2044-bool-integrated.yml)接入转置144次、原4例及独立12例，分别严格比较168,912／7,922／9,588字段；[实际运行49435429432](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49435429432)已全部通过：三族字段零差异，117产物／78来源／35派生源执行前后绑定通过；[完整原日志与ROOT复算](evidence/transpose-bool2044-integrated-actual49435429432-v1/README.md)已封存。原35组与F64视图继承、完整系统仍需完成。 |
| [自动梯度 Version／布局修复](tools/current_runtime/typed_autograd217_version_layout_v1/README.md) | 一个 HIA caller 修复保留其余 2,043 函数；[双冷构建49417399671](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49417399671)得到新 ELF `97fa28c1…`。[实际原四例49422299094](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49422299094)完成118帧／384 Owner，独立官方参考98检查点／466快照／7,922字段比较零差异，108个梯度Version对直接相等；全部117产物和38源码执行后回绑通过。[原日志与复核](evidence/typed-autograd217-version-layout-actual49422299094-v1/README.md)已读回。 | [修后独立12例49430378184](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49430378184)已实际通过：原生与完整回放各为168帧／588 Owner／564快照／9,588字段，零差异；[原件与ROOT复核](evidence/typed-autograd217-boundary12-actual49430378184-v1/README.md)已封存。原AST失败保留；新Bool映像上的4+12也已由49435429432实际通过。一般AD与完整系统合同仍开放。 |
| [2044 合并候选](tools/current_runtime/combined_transpose_autograd2044_v1/README.md) | 转置复制与 Half/BF16 自动梯度累加已合并；37 个新对象和一次链接成功。**同一新映像**重新通过转置 144 次生命周期及自动梯度 4 组原生检查。[完整原件](evidence/combined2044-native-v1/README.md)已封存并完整读回。[统一 CI](.github/workflows/combined2044-native.yml)现接入两套独立官方 Torch 参考与完整比较。 | [CI 49404769628](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49404769628)在转置 17 字段对照失败，后续 AD 跳过；原差异和完整系统工作仍开放。 |
| [2026 转置候选](tools/current_runtime/transpose_copy168_common2019_v1/README.md) | 原独立冷构建和 144 次生命周期检查通过；[独立 CI](.github/workflows/transpose2026-native.yml)保留原候选身份与官方参考。[分支过滤修复](evidence/transpose2026-ci-trigger-repair-v1/README.md)已真实触发 [49397953010](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49397953010)。 | 官方 144 组参考和原生 144 次生命周期均成功，随后的 168,912 字段比较失败；[完整原失败回收](evidence/transpose2026-original-recovery-v1/README.md)确认480处差异只在10个非空Bool配方的输出字节，非零原字节应规范为01；最小HIA修复已写入新Bool候选，原失败保持；新映像49435429432已在同原72计划、144生命周期／168,912字段比较中零差异。 |
| [自动梯度独立官方参考](.github/workflows/typed-autograd217-reference.yml) | [实际 CI 49412348185](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49412348185)成功，原 4 例与独立 12 例均无错误；真实新梯度 Version 为 1，空视图也如此。[原日志和观察](evidence/typed-autograd217-reference-actual49412348185-v1/README.md)已完整读回。 | c068／97fa和新Bool映像7658／061d上的独立12例均已实际通过；本次061d原四例重新运行独立Torch参考，12例沿用已固定的完整官方观察。大ZIP实体尚未另行回收。 |
| [正式 SOURCE／cold 的 EOF 修复](tools/ci/own1565_source_cold_v3_eof_v1/README.md) | [CI 49388401217](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49388401217)实际成功。完整 42,451,920 字节 ZIP 已核验：1,049 个成员、261 源文件、30 个新对象、31 个工具过程和完整环境闭合；ROOT 独立复算结果逐字相同。 | 这是该固定 1565 候选的源码与冷构建结果；没有执行其产出 ELF，也不授予数值资格。 |
| [默认应用](tools/current_runtime/source/manifest.json) | 保持原 800 函数／15 单元的默认源码和独立验收范围。 | 原35组16,365例与额外F64视图1,124例正在迁移到后继映像，须重新实际执行后再评估默认应用替换；完整系统合同仍开放。 |

### 新增转置和自动梯度

转置入口对 rank 5–64 的 F32、Bool、I64、F64、Half 和 BF16 无梯度张量生成独立的连续输出。有限测试覆盖连续、跨步、重叠、零步长和空张量，正负轴与相同轴，以及输入和输出的两种释放顺序。

自动梯度入口沿已有可微视图的图边找到 Half/BF16 连续叶子，调用原 VJP 并维护持久梯度。重复反向累加到同一梯度张量；获取公开梯度、清空私有绑定、保留仍存活的公开梯度、再次创建和最终释放均有原生检查。已实际验收的范围是明确的 view-of-leaf 路径；2073候选新增有界多级view与单Add汇合，正在接入自己的冷构建、官方参考和原生验收。任意DAG、高阶AD及完整自动遍历仍需实现。

2044 候选完整保留 2037 父实现的 2,036 个非 dispatcher 函数及六个转置 kernel 的原字节。完整两父逆像、来源绑定和重新执行记录见其源码与证据目录。

## 构建与验证入口

默认构建继续使用 [当前构建说明](docs/current-runtime.md)中的固定工具：

```sh
make HEPTA_SOURCE_ROOT=/absolute/path/to/fixed-hepta-source HEPTA_STACK_BUILD=/absolute/path/to/stack-budget-tools HEPTA_ENTROPY_BUILD=/absolute/path/to/current-entropy-tools

make test HEPTA_SOURCE_ROOT=/absolute/path/to/fixed-hepta-source HEPTA_STACK_BUILD=/absolute/path/to/stack-budget-tools HEPTA_ENTROPY_BUILD=/absolute/path/to/current-entropy-tools HEPTA_TORCH_PYTHON=/absolute/path/to/pinned-env/bin/python
```

默认产物为 `build/current-runtime/heptatorch`。新 2044 候选的完整源码、组合器和独立重建入口位于 [combined_transpose_autograd2044_v1](tools/current_runtime/combined_transpose_autograd2044_v1/README.md)，与默认应用的构建身份分别记录。每次源码或映像变化都需要新的实际运行。

`make acceptance-status` 检查目标账本和已注册的完整合同证据。`make full-acceptance` 只在所有声明和系统合同完成独立验收后成功；当前仍返回 HOLD。详见 [完整合同验收机制](docs/full-contract-qualification.md)。

## 剩余系统工作

完整前端与 dispatcher、通用 Storage 生命周期、完整 dtype/layout 和类型提升、任意图及高阶 AD、NN／优化器、序列化、加速器、分布式、compile/export、数据管线、跨平台和最终集成仍需完成。现有有限原生结果不覆盖这些系统的完整合同。

[当前审计](docs/current-audit.md)给出全部 17 项系统要求、实际结果和边界；[继续执行计划](docs/continuation-plan.md)记录实现依赖。新结果必须绑定自己的完整源码、映像、实际构建、原生执行和独立参考，不能移用旧候选的 PASS。

## 主要目录

| 目录或文档 | 内容 |
| --- | --- |
| [tools/current_runtime/source](tools/current_runtime/source/) | 默认 800 应用 |
| [combined_transpose_autograd2044_v1](tools/current_runtime/combined_transpose_autograd2044_v1/) | 当前转置与自动梯度合并候选 |
| [typed_autograd217_v1](tools/current_runtime/typed_autograd217_v1/) | 2037 父源码、完整 HIA 生成器、原模型及两份 native gate |
| [tests/transpose_copy168_common2044_v1](tests/transpose_copy168_common2044_v1/) | 合并映像的转置生命周期与协议检查 |
| [compatibility/capabilities.json](compatibility/capabilities.json) | 实现范围和能力清单 |
| [docs/current-audit.md](docs/current-audit.md) | 完整进度、实际证据与系统要求 |
| [docs/runtime-dependencies.md](docs/runtime-dependencies.md) | 当前消费者、历史来源及迁移依赖 |
| [docs/history.md](docs/history.md) | 退休源码和历史记录 |

README 保留当前入口和主要状态；此前逐轮说明仍可在 [固定历史 README](https://github.com/TrillionniumFoundation/HeptaTorch/blob/39c659fee2008851eb4bda1057c3ca0be7809249/README.md)及当前审计中查阅。仍被实际构建、比较器或来源检查读取的历史输入保留到替代路径完成。

许可证和上游通知见 [LICENSE](LICENSE)、[NOTICE](NOTICE) 和 [third_party/pytorch](third_party/pytorch/)。
