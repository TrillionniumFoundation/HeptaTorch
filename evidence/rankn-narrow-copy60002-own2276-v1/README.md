# narrow_copy60002：独立2276函数HIA实现及真实有限验证

本批发布[33份原生产源](../../tools/current_runtime/rankn_narrow_copy60002_v1/README.md)、完整HIA聚合和[独立测试入口](../../tests/rankn_narrow_copy60002_v1/)。明确父端点是固定main7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88的2269聚合。其自身结果与2296 Saved整合、后续共同2303版本分开。

## 实现

普通CPU noAD forward支持F32／Bool／I64／F64／Half／BF16，rank1–64。输出有独立连续Storage、几何和Version，源不变；空输出不读源数据。正／负dim越界的错误合同、start先于负length的检查顺序，以及原Owner分配／整帧回滚保持。无临时公共view，无新分配器。

Bool按固定上游路径区分连续源的原字节复制和非连续源转连续时的逻辑0／1；其他dtype直接保持位表示。官方reader不归一化Bool字节、Version或stride。AD、out、符号维、sparse和加速器未实现；导数声明仅保留来源，不计完成。

候选7105735字节／SHA256 `bac325283d202f6c1f65a5fdcce14d8ee56ba09c630028fcb9e5215dca0d8125`。2268非dispatcher父函数逐字不变，新增七函数；完整原command只改头名成为委托。完整2269父聚合逆成立。源码规模为2276函数／24379块／98739指令／41单元。

## 实际执行

| 阶段 | 原实际结果 |
| --- | --- |
| 自身cold | 41新对象＋link，共42工具；无对象复用 |
| 新ELF | 8691712字节／`f9e30ae680006faf89d022bb5bc7284002a1f00fd6ad8eb1d1c845c88c426583` |
| 原cold完整reader | 129产物＋2工具副本，131完整文件；49原构建输入 |
| 有限native | 72配方×两释放顺序＝144生命周期；2160帧／3168完整Owner |
| 快照 | 1152快照／19584字段，保留独立Storage、mutation、错误、回滚及最终回收 |
| 独立纯读取 | 全2030输出文件、全部帧和Owner块；未执行产品 |
| 官方参考源码 | 原14文件真实staging／12 AST实际0；原完整physical报告未运输后丢失 |
| 官方Torch与严格比较 | 均尚未执行 |

41对象使用独立固定main image16工具，不转旧image8资格。原全native父工具输出展示曾被截断，不能重建成完整stdout；144个子进程原协议／Owner记录完整。ROOT逐项核144个exit0、三流EOF、无额外stdout及其2160帧／3168Owner总和，核42个编译／链接终态及原pure结果。

两次旧reader失败保留：第一版把完全空初态的sentinel／page数量写错，第二版把真实fill后的query Version预期为0。完整前后源码与原失败均在native_history归档，HIA在三轮中未改。

## ROOT独立核验

ROOT执行原6356字节V8检查器，33生产源551384字节、25固定依赖2507713字节、14完整证据逐体核对，1项cold、20项参考worker、12项artifact-reader完整逆成立；返回994字节结果与原结果payload逐字相同。25依赖经完整Git直接树绑定到固定main。

ROOT全文取回全部33实际生产Git正文、18归档运输片和原source-model载体，并重组两个完整压缩包。随后实际使用未修改的restore_archives.py读取两份完整原归档，session89368→ee259f退出0：

| 原归档 | 全成员 | 普通文件 | 完整普通文件字节 |
| --- | ---: | ---: | ---: |
| cold | 199 | 189 | 71070102 |
| native_history，含旧失败 | 2593 | 2259 | 6429680 |

所有区间、整包和普通成员均全文核，四个关键原执行报告与归档成员身份一致。ROOT恢复读取未执行HIA或Torch，不声称重建历史inode，也未重跑原native／pure。

ROOT第一次后验比较误把原执行元数据envelope当作检查器返回payload；检查器本身已成功。修正为比较原result，并分别绑定所有原输入，历史19753ms不冒称ROOT耗时；原错误完整记载。

## 可复核入口

- [master.json](master.json)、[complete-review.json](complete-review.json)：33源、25依赖、14原证据和全部完整逆。
- [root-review.json](root-review.json)、[root-static-result.json](root-static-result.json)、[root-fixed-main-binding.json](root-fixed-main-binding.json)：ROOT源检查和固定main路径。
- [parents/fixed-main2269.hepta](parents/fixed-main2269.hepta)：完整父聚合。
- [cold-archive-index.json](cold-archive-index.json)、[native-history-archive-index.json](native-history-archive-index.json)、archive-parts目录：全部实际Git运输片。
- [root-archive-report.json](root-archive-report.json)、[root-archive-reader.py](root-archive-reader.py)、[root-archive-original-sdks.json](root-archive-original-sdks.json)：ROOT实际完整读回。
- original-evidence目录：14个完整原报告、原源码和修正前体；original-source-sdks.json保留原本地35个SDK及其边界。
- [production-manifest.json](production-manifest.json)：33原生产源；另加的aggregate.hepta为实际固定生成物。
- source-model-carrier.json保存6059个源码模型案例的完整载体，仅作源码层证据。

参考入口保留原900秒进程树监督、独立官方CPython／wheel、全部12567安装文件的before／after与原strict lock。比较器要求原完整custody、所有原native／pure记录，直接比较19584字段，Version例外为0。真正运行后才能判定官方一致性。

同2296组合的2303源码、cold、ELF及共存验证独立进行；不得从这份2276有限成功转移资格。默认800／15、原283和64866 UNKNOWN不变；完整合同仍0/2590原生、0/688导数、0/17系统。
