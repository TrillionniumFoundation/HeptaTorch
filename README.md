# HeptaTorch

HeptaTorch 使用 **HIA 原生源码**实现张量数值、对象分配、梯度传播、随机数和参数更新，直接生成 Linux x86-64 静态可执行文件。唯一默认应用源码位于 [`tools/current_runtime/source/`](tools/current_runtime/source/)；[manifest](tools/current_runtime/source/manifest.json)给出完整源码、编译分区和映像身份。

**整个 PyTorch 的全量重写尚未完成。** 固定目标为 PyTorch **2.15.0**：**2,590 条原生声明、688 条导数声明、17 项完整系统验收要求**。完整声明和整项系统验收的闭合数均为 0。有限案例的实际结果及剩余实现见[当前审计](docs/current-audit.md)。

## 当前实现与验证状态

下面按实际候选身份记录最新结果；文件名中的日期保留各证据原有的 UTC 命名。内部 HIA 函数数只描述源码规模，不计入完整声明闭合数。

| 实现或候选 | 已完成的实际工作 | 剩余验收 |
| --- | --- | --- |
| Wide `.data` candidate SOURCE14589 | Actual independent source preparation: 1,445 functions, 1,444 unchanged bodies, 28 units, 23 variants / 46 identity refusals; eight complete physical files and 57 input paths verified. | Own cold and native parity remain pending; fixed3 reference144e2 failed before observations. [Evidence](evidence/wide-data-alias14589-source/README.md); default800 unchanged. |
| Wide `.data` fixed-reference SOURCE | Three exact dense2 input recipes; six source files, 18 whole inputs, 12 identity refusals closed in original14497 | SOURCE-only; independent fixed-wheel observations and own candidate build/native gates remain pending |
| Wide `.data` alias source | 1445 functions; only `data_alias` dtype guard changed; independent Version over shared Storage for dtypes 4/5/6 | Inactive source only; own reference, parser, build and native gates pending; default800 unchanged |
| Selected Half/F64 detach native result | Actual Half14159 and F6414167 passed 239/87 original requests plus 2/1 independent dense lifecycles; all 33,873,999 original report bytes and 15,007 exact comparisons independently verified. | Selected scope only; old full47/full48 FAIL and default runtime unchanged. |
| Rank-N fill163 inactive source | Six HIA functions extend encoded-word fill to the existing CPU noAD rank-N descriptor domain; full 1,493-function text and all 40 source files independently reconstructed. | Static source only; fixed-wheel observations, SOURCE, cold build and native parity remain open; default runtime unchanged. |
| where 162 promoted 1487 SOURCE | Actual SOURCE13ff0 succeeded: 156 source files, 583 inputs, 28 units, 15 variants, 30 identity refusals and 16 complete diagnostics; whole source and lossless original H verified. | New own1487 cold and fixed48 numerical qualification remain pending; 164 parent diagnostics are historical only. |
| masked_scatter 161 complete replay metadata | Complete 11,755,150-byte index, 38,580 rows and six full Git text parts independently verified; original read-only transport history retained. | Metadata transport closure only; prior 38,472-case replay unchanged. No new numerical, upstream, OOM or default-runtime qualification. |
| Dense detach producer census v3 | Exact 13-path provenance replaces the incorrect 14-entry guard; actual SOURCE14057 passed all 90 refusals and 19 positives. | [Full source/H evidence](evidence/default-runtime1445-producer-census-v3/README.md); selected Half/F64 native validation remains pending. |
| [masked_scatter 独立复算13d08完成](evidence/masked-scatter161-proxy195-independent-pure-v2/README.md) | 全部38472固定案例复算成功；35计数字段、15共享字段及102条顺序进度均与原始证据一致；1382024次快照比较 | 11.75MB完整证据索引的根侧正文复核继续；OOM、AD、out及整项上游验收未授予；默认800不变 |
| [where 1487 两条类型提升路径](tools/current_runtime/tensor_where_promotion1487_v1/README.md) | 124份完整来源与根审记录；F32/F64、I64/F32 转换已实现；4873464字节候选的整源逆变换及93节点数据路径已复核 | 新候选的 SOURCE、独立构建与固定48例验证待执行；仍为未激活源码，不转授1486结果 |
| [masked_scatter 独立读取器与 SOURCE195](evidence/masked-scatter161-proxy195-independent-pure-v2/README.md) | 完整20份读取器来源；13bd7实际419项拒绝检查（含38项代理计数）；1603组与38472既有原生案例的来源已核 | 全部原始记录的独立数值复算待完成；默认800与完整合同计数不变 |
| [dense detach 完整 53 文件与原 SOURCE 失败](tools/current_runtime/default_runtime1445_dense_detach_v1/README.md) | 完整接线源码已安装；90 项拒绝与 19 项正向源码控制通过；1381b 完整失败原件已保存 | 旧参考安装缺失，先恢复固定文件；239 Half、87 F64 与 3 个独立生命周期检查仍待实际通过；不计入全量闭合 |
| [masked_scatter 1475 原生136c5](evidence/masked-scatter1475-native136c5-v2/README.md) | 38,472固定案例；1,382,024快照；85协议拒绝；原生任务成功且完整原H/物理报告已核 | 全部原始记录的独立读取器复核仍待完成；默认800与完整合同计数未变 |
| [where 1486 完整来源与独立冷构建](evidence/where1486-source-and-own-cold-v1/README.md) | 74件完整来源；SOURCE13330成功；独立28对象／29编译链接成功，ELF `0a1700ee4049` | 新ELF的where张量比较待执行；未增加完整PyTorch合同闭合数 |
| Masked scatter195 SOURCE completed | Original135e5 PASS:700 controls,45 arena refusals,39 growth refusals; full fixed native comparison separately specified | [Actual SOURCE result](evidence/masked-scatter1475-qualification195-proxy-v2/SOURCE_RESULT.md) |
| Masked scatter195 legal proxy sources | Complete195 files; preparation131eb PASS; original SOURCE1321e FAILED during admission; new SOURCE/native pending | [Source and complete evidence](evidence/masked-scatter1475-qualification195-proxy-v2/) |
| [Half/F64 detach 后继组件](tools/current_runtime/default_runtime1445_dense_detach_v1/README.md) | 五个整组件、八张 Owner 表／84词描述符、双向修改及释放存活检查；整模块逆像与语法检查通过 | **INACTIVE**：完整入口、SOURCE 和选定原生入口验证待完成；原47／48整组失败保留 |
| 原 Half47／F64_48 detach 输入 | 新固定参考通过 2＋1 个原输入、36 快照／504 字段、双向 Version 与释放存活；两 SOURCE 各 12 拒绝控制 | [完整来源与观察](evidence/default1445-dense-detach-reference3-v1/README.md)；原生47／48后继待验收 |
| 1445 原 live32／Generator native11 | 实际后继分别通过 32／11 例；2,132／1,715 帧及完整两门报告已核 | [完整数值记录](evidence/default1445-selected-native43-v1/README.md)；旧35失败、默认800及完整合同计数不变 |
| default1445 selected-source repairs | live32 producer/owner identities and Generator private compiler TMPDIR | [Two actual SOURCE preparations; original numerical failures retained](evidence/default1445-selected-source-repairs-v1/README.md) |
| [当前1445 cat4 身份修复](evidence/default1445-cat4-fixture-identity-v1/README.md) | **独立回读 PASS**：4原子进程、8份Owner观察、227全输入重核；一处fixture身份字面量修复，全部原断言保留 | 其他4组集成阻塞继续处理；原35组整体失败记录、默认800与完整声明闭合数不变 |
| [masked_scatter161 完整180文件验证源码](evidence/masked-scatter161-qualification180-source-v1/README.md) | **SOURCE PASS**：585项拒绝检查、135个既有Owner观察、45项arena检查、39项增长拒绝与3个正例；原H及3个子进程完整核验 | 自有native数值验证与独立回放待完成；默认800及完整声明闭合数不变 |
| where162 complete HIA source | INACTIVE SOURCE ONLY | 49 complete files; 11 added functions; 1486-function candidate; full parent inverses and 36 parser-valid variants; fixed48 reference pending; canonical default800 unchanged. |
| masked_scatter1475 own cold v4 | **COLD BUILD PASS**: 28 new objects, 29 complete tool processes; exact SOURCE and ELF bound | [complete actual cold evidence](evidence/masked-scatter1475-complete-cold-v4/README.md); numerical qualification pending; default800 unchanged |
| masked_scatter1475 complete SOURCE v4 | **SOURCE PASS**: 80 frozen source files, 28 actual units, 127 full diagnostics; original limits unchanged | [actual source and complete evidence](evidence/masked-scatter1475-complete-source-v4/README.md); cold/native qualification separate; default800 unchanged |
| masked_scatter fixed CPU reference + complete census | **REFERENCE ONLY**: 38,472 cases; 30,464 successes / 8,008 refusals; all 747,375,996 bytes and 1,114,288 snapshots checked | [complete actual evidence](evidence/masked-scatter161-fixed-reference-census-v1/README.md); native comparison pending; default800 unchanged |
| [默认1445 Generator / public192 源码修复](evidence/default1445-generator-public192-source-repair-v2/README.md) | 完整27份源码；实际SOURCE通过25+33项拒绝检查及2项public192检查；原33阶段已独立全部通过；约47 MB原件无损核验 | 原33完整报告及4项结果已归档，另外28份正文保留原pins；后续数值与默认接入仍待完成；默认800和完整声明闭合数不变 |
| [masked_scatter161 full reference SOURCE](evidence/masked-scatter161-full-reference-source-v2/README.md) | Complete 33 reference sources and presealed contract; all 38,472 fixed inputs, 58 refusal controls and 10 positives passed actual SOURCE preparation | Full source and original H evidence retained; fixed-wheel numerical observation and native qualification remain separate; no full-schema credit |
| [masked_scatter161 fixed48 semantics](evidence/masked-scatter161-fixed48-semantic-diagnostic-v1/README.md) | Fixed wheel: all 48 constructions; 40 successful byte-exact observations, 8 operator rejections; initial Version 0 and canonical raw Bool outputs, 120 Version witnesses | Complete original job, 805,974-byte observations and root review; finite reference observations only, native161 and full-schema qualification pending |
| CPU masked_scatter161 HIA source | Eight new HIA functions; complete 1,475-function reconstruction and full inverse verified; all 1,466 other parent functions unchanged | [Complete inactive source](evidence/masked-scatter161-inactive-source-v1/README.md); raw Bool/Version semantics, SOURCE, cold build, native and replay verification pending |
| CPU masked_select160 independent physical replay | Complete 20-source reader, 370 SOURCE refusals, and all 20,640 native cases replayed: 861 processes, 28,411 frames, 87,071 Owner observations and 16,273 record files; all counters and full native report agree. | [Complete reader and actual replay](evidence/masked-select160-independent-pure-source-v1/README.md); original unknown launch history and its future-execution fence retained; full schema and canonical promotion remain open |
| CPU masked_select160 own1467 native run | All 20,640 fixed cases passed: 15,540 outputs and 5,100 expected refusals; 861 children, 28,411 frames and 66 protocol refusals including eight late rollback controls. Independent replay of all 20,640 cases and the complete physical record is verified. | [Complete actual native evidence](evidence/masked160-first-complete-native-v1/README.md); full schema and canonical promotion remain open |
| Complete masked_select qualifier SOURCE | All 163 frozen files; actual 218 source refusals, six dtype positives, 135 recorded Owner observations / 45 arena refusals, 39 growth refusals / three positives. The own1467 native run is verified in the separate results package below. | [Source and actual controls](evidence/masked160-complete163-source-v1/README.md) |
| Combined1457 CPU I64 count_nonzero158 / nonzero159 independent replay | All 40 reader sources; full 82,274 and 6,756 case replays match every native count and complete physical record; 283 and 259 new SOURCE controls verified | [Complete sources and final replay evidence](evidence/combined1457-count158-nonzero159-independent-pure-v1/README.md); full schema, OOM, nonzero post-result mutation and canonical promotion remain open |
| Default1445 actual builder identity repair | All 17 repair source files; independent nine-file metadata reconstruction; actual 12 source and eight build-reader refusal controls; both existing cold builds admitted | [Complete repair and actual SOURCE results](evidence/default1445-build-identity-source-repair-v1/README.md); post206 continuation and numerical/regression admission remain open; canonical800 unchanged |
| CPU masked_select160 HIA runtime | All 31 production files, complete 1,467-function aggregate, source controls and own 28-object cold build verified | [Complete source and cold evidence](evidence/masked-select1467-own-source-cold-v1/README.md); 20,640 fixed reference cases passed own1467 native qualification and independent replay; full schema and canonical promotion remain open |
| Combined1457 CPU I64 count_nonzero158 / nonzero159 native evidence | All 82,274 count_nonzero and 6,756 nonzero cases verified on own cold ELF; all 327 producer sources published | [Complete sources and actual evidence](evidence/rankn-i64-zero1457-qualification-v1/README.md); both independent pure replays are now complete in the separate replay package; full schema coverage and default promotion remain open |
| Combined CPU I64 count_nonzero158 / nonzero159 HIA runtime | Complete 1,457-function aggregate, all 32 production files, three whole-source inverses, and own 28-object cold build verified | [Complete source and cold evidence](evidence/rankn-i64-zero1457-source-cold-v1/README.md); own combined native cases and both independent replays are now verified in separate evidence packages; full API coverage and canonical promotion remain open |
| CPU I64 nonzero159 independent replay | All 20 pure-reader sources; the actual 6,756-case replay matched the complete native counts; 259 new source rejection controls passed | [Source and actual replay](evidence/nonzero159-independent-pure-v2/README.md); finite CPU I64 scope, with whole API coverage and canonical promotion still open |
| CPU I64 nonzero159 product source, fixed reference and independent cold build | All 26 product files and 39 reference files; 6,756 fixed Torch cases; own 28-object, 1,451-function build verified | [Complete implementation, reference and cold evidence](evidence/nonzero159-product-reference-cold-v1/README.md); finite scope, with native and independent replay results recorded separately; whole API coverage and default promotion remain open |
| CPU I64 count_nonzero158 independent replay | All 20 pure-reader sources; the actual 82,274-case replay matched the complete native counts; 242 new source rejection controls passed | [Source and actual replay](evidence/count-nonzero158-independent-pure-v1/README.md); finite CPU I64 scope, with whole API coverage and canonical promotion still open |
| CPU I64 nonzero159 HIA aggregate, complete producer source and native run | Complete 1,451-function HIA aggregate and all 162 qualifier files; actual 6,756-case native producer run passed | [Source and native evidence](evidence/rankn-i64-nonzero1451-producer-native-v1/README.md); [independent replay completed](evidence/nonzero159-independent-pure-v2/README.md); full API coverage and canonical promotion remain open |
| CPU I64 count_nonzero158 complete producer source and native run | All 148 qualifier files; actual 82,274-case producer run passed (55,382 outputs, 26,892 refusals) | [Complete source and native evidence](evidence/rankn-i64-count-nonzero1451-producer-native-v1/README.md); the subsequent independent replay row records the completed finite replay; whole API coverage and canonical promotion remain open |
| CPU I64 count_nonzero158 HIA source, fixed reference and independent cold build | Complete 1,451-function candidate; all 82,274 fixed Torch observations and own 28-object build verified | [Implementation, reference and cold-build evidence](evidence/rankn-i64-count-nonzero1451-source-reference-cold-v1/README.md); source/reference/cold-build evidence; see the subsequent producer-native row for current execution status |
| CPU I64 cumextrema157 complete native producer | All 161 validator sources; actual 43,264-case paired native pass on the own 1,443-function image; 254 selected originals restored | [Complete source and original execution evidence](evidence/rankn-i64-cumextrema1443-producer-native-20261212/README.md); 139 protocol refusals include 8 late failures; raw numerical artifacts remain external, with full schema and both allocation-failure points open |
| CPU I64 cumextrema157 independent replay | All 20 reader sources; 43,264 fixed cases and 137,290 record files independently reconstructed; 258,051 frames and 679,548 complete Owner observations | [Complete source, original H and reports](evidence/rankn-i64-cumextrema157-independent-pure-v1/README.md); raw numerical artifacts remain external; full schema and both allocation-failure points remain open |
| CPU I64 cummin/cummax source1443 | Complete 1443-function HIA source, 43,264-case fixed reference and own 28-unit cold build PASS | [Source, reference and cold build](evidence/rankn-i64-cumextrema1443-source-reference-cold-v1/README.md); native and independent replay qualification remain separate; no full schema credit |
| Singleton-copy1433 original96 plus independent3 | Own1433 native and independent replay PASS for 99 fixed cases; all 534 frames, 515 complete Owners and 13 source files | [Complete native and replay results](evidence/rankn152-singleton1433-finite99-native-pure-20261212/README.md); 117 protocol refusals include eight late failures; full135318 and other resource roles remain open |
| Singleton-copy1433 original resource role 7 | Own1433 native 128 MiB pressure rollback/recovery and independent replay PASS; 28 current source files, all 25 frames and nine complete Owners | [Complete source and results](evidence/rankn152-singleton1433-role7-native-pure-20261212/README.md); other resource roles and full135318 remain open; canonical800 unchanged |
| CPU I64 cumprod156 independent replay | All 20 reader sources; 21,422 fixed cases independently reconstructed; 18,360 record identities and all nine replay outputs preserved | [Complete independent replay results](evidence/rankn-i64-cumprod1437-independent-pure-20261212/README.md); 219 new source controls, finite CPU I64 scope |
| CPU I64 cumprod156 own1437 native matrix | All 147 producer sources; 21,422 fixed cases; 1,667 processes; full snapshots and Owner records; independent protocol controls passed | [Complete producer and native results](evidence/rankn-i64-cumprod1437-producer-native-20261212/README.md); finite scope, raw-record archive boundary explicit |
| Singleton-copy1433 complete source and own cold build | 12 source files; 27 fresh objects plus link; complete 489-file byte/mode restore; original unknown and failed attempts retained | [Source and cold evidence](evidence/rankn152-singleton1433-source-cold-20261212/README.md); behavior qualification pending; canonical800 unchanged |
| I64 cumprod: rank 0..64 HIA implementation | Complete 1437-function source, 31 fixed-reference source files, 21,422 reference cases and own 27-object cold build PASS | Required signed axis, CPU I64 only; dtype/out/AD and full API remain open |
| I64 singleton copy: original resource role 7 | Native 128 MiB pressure rollback/recovery and independent replay PASS; complete 25 frames, 9 Owners and 22+27 source files | Original limits preserved; other roles, full135318 matrix and candidate1433 remain open |
| Cumsum155 CPU Int64 independent pure replay | [Complete reader and actual replay](evidence/rankn-i64-cumsum1431-pure-20261212/README.md) | All 21,422 frozen cases and 18,360 physical records independently reconstructed, including 13,489 frames and 51,969 complete Owner observations. Complete 20-file reader and 188 new SOURCE controls; no Torch, native, or interpreter execution by the reader. Full schema and OOM remain open. |
| Cumsum155 CPU Int64 native results | [Complete producer and actual native evidence](evidence/rankn-i64-cumsum1431-native-20261212/README.md) | 133 complete producer files; all 21,422 frozen cases (14,758 successful outputs and 6,664 expected refusals), 1,667 children, 13,489 frames and 51,969 complete Owner observations. 73/45/39 SOURCE refusals plus 3 growth positives. Raw records remain external; full schema and OOM stay open. |
| Product154 CPU Int64 independent pure replay | [Complete implementation, actual replay, and recovery history](evidence/rankn-i64-prod1425-independent-pure-complete-v1/README.md) | All 43,100 frozen cases and 19,550 physical records independently reconstructed; 1,493 children, 22,675 frames, 88,859 complete Owner observations. 231 new SOURCE controls; no native, Torch, or interpreter execution by the reader. Full upstream schema and OOM remain open. |
| Cumsum155 CPU Int64 source and own cold build | [Complete source and cold evidence](evidence/cumsum1431-source-cold-20261212/README.md) | 22 HIA production files, 23 fixed-reference files, complete 1,431-function source, and 27 fresh objects linked successfully. 21,422 frozen reference cases; native qualification and pure replay pending. |
| Singleton-axis copy optimization over 1409 | [Complete HIA source, model and own cold build](evidence/rankn152-singleton-copy1411-source-model-cold-v1/README.md) | 96 prior positives independently re-read, 3 new fixed-reference positives and 8 semantic controls passed; 27 fresh objects linked. Original 128 MiB native resource qualification remains open. |
| Product154 CPU Int64 native qualification | [Complete producer and actual native result](evidence/rankn-i64-prod1425-qualification-source-v2/NATIVE-RESULTS.md) | 43,100 frozen cases: 29,672 successes and 13,428 expected refusals; 154 protocol controls and 8 late-failure rollbacks passed. Pure replay and complete upstream schema remain open. |
| Exact1247 historical three-group continuation | [Complete code and original results](evidence/original35-selected1247-three-groups-v1/README.md) | Original76 + Sum32 + resource7 passed: 112 new cases and three prior resource readbacks. 16,365 cases are a composite history, not one fresh 35-group run; no qualification transfers to 1425. |
| CPU I64 `argmin` / `argmax`: independent pure replay | [Complete reader and actual results](evidence/rankn-i64-argextrema153-independent-pure-v2/README.md) | 80 complete source files; 302 format/source controls; 85,072 cases and all 37,711 frames independently replayed. Original failed reader preserved; OOM/full upstream remain open. |
| CPU I64 `prod`: HIA 1425 source and own cold build | [Complete source and actual build records](evidence/rankn-i64-prod1425-code-source-cold-20261212/README.md) | 22 production files; 1,418 parent bodies unchanged; 27 fresh objects and link passed. Fixed reference has 43,100 cases; native numerical qualification remains pending. |
| [Earlier 1347-function runtime: full 17-group source/native/pure originals](evidence/rankn1347-legacy17-native-pure-20261212/README.md) | All 7,854 originals / 2,439,266,624 bytes restored exactly; 872 complete CAS objects; all original frames and Owner records archived in 3 volumes. | Completes delivery of the already measured 17-group qualification; no new candidate execution or full-upstream claim. |
| [I64 argmin/argmax: complete 101-file qualifier and actual 85,072-case native results](evidence/rankn-i64-argextrema1419-code-native-v1/CODE-RESULTS-INCREMENT.md) | 56,076 successes / 28,996 reference rejections; 1,463 native children; 150 protocol refusals and 8 late rollback controls. | Independent pure v1 stopped before numerical replay at an envelope-schema mismatch; original failure retained, repair pending. Full API and OOM not qualified. |
| [I64 prod: all frozen reference sources and actual 43,100-case measurements](evidence/rankn-i64-prod43100-fixed-reference-20261212/README.md) | 29,672 success / 13,428 actual exceptions; 1,492 geometries; whole 128,575,472-byte observation census; all successful output versions 0. | Reference qualification only; HIA native implementation/comparison pending. Original unknown census launch and formal fence preserved. |
| [1409-function dims-list I64: all 112 validation source files and actual native/pure results](evidence/rankn-i64-dims1409-complete-code-and-qualification-20261212/README.md) | All 135,318 frozen cases: 83,672 success / 51,646 rejection; 1,046 native children; independent complete physical replay passed. | CPU I64 bounded subset; separate 128 MiB resource recovery timeout remains open; native raw archive pending. Full upstream 0 / 2590, 0 / 688, 0 / 17. |
| [1409-function source/cold/fixed-reference originals](evidence/rankn-i64-dims1409-source-cold-archive-split-20261212/README.md) | All 529 original files / 503,954,724 bytes restored exactly from 297 CAS objects and two ordered volumes; 9 corruption controls rejected. | Archive delivery only; full 135,318-case native/pure qualification is separate. Original failed single-blob upload retained. Full API closure stays 0 / 2590. |
| [HIA I64 argmin / argmax implementation](evidence/rankn-i64-argextrema1419-implementation-20261212/README.md) | Complete 33-file implementation/reference source; 1,419-function source admission and 27-object fresh cold build passed; 85,072 fixed PyTorch reference cases observed | New-image native numerical, replay, resource and regression gates remain pending; no parent qualification transfer or default-runtime promotion. |
| Own 1347 resource8 | **8 native + pure replay PASS**: six OS OOM refusals, eight same-process recoveries, maximum 64 MiB copy, 2,094 full frames / 794 full Owners | Complete source and selected actual results: [evidence](evidence/rankn1347-resource8-native-pure-20261212/README.md); full raw archive pending; no transfer to 1409 or default runtime. |
| [Rank-N legacy interface compatibility](evidence/rankn1347-legacy17-verified-increment-20261212/README.md) | Original 1,347-function image; all 17 frozen legacy interface families | Actual native and pure record replay passed: 40 fixtures, 112 interface refusals, 86 positives, 41 stale-handle checks, 1,086 frames and 243 complete Owner objects. Full archive transfer pending; resource and upstream closure remain open. |
| [HIA I64 dimension-list implementation](evidence/rankn-i64-dims1409-implementation-20261212/README.md) | sum / amin / amax, negative dimensions and keepdim; 1,409-function runtime | Complete source and 27-unit cold build passed; independent reference completed all 135,318 cases. First native run stopped at a descriptor-arena ownership audit after 54 cases. Full native and resource qualification remain open. |
| [Unified HIA rank-N core source](evidence/rankn-unified1396-source-20261212/README.md) | Reconciled both complete runtime parents; 1,396 functions | Complete source inverses, SSA/ABI validation, 26 source refusals and 27 partition units passed. Full source evidence and the original unresolved-callee failure are preserved. This source increment alone has no native numerical qualification. |
| [HIA broadcast shape source and cold build](evidence/broadcast-shape-native-source-cold-20261212/README.md) | Complete HIA module, native ELF and strict-reader source admission | 119,182 original cases + 61 controls; all 119,243 result schemas and 25 damaged-reader controls verified in source-only checks. Original native launch is retired_unobserved; native numerical qualification and Tensor integration remain open. |
| [Rank-N candidate original 143–146 regressions](evidence/rankn1347-original143-146-code-native-20261212/README.md) | Four original native gates and complete independent replay on exact b89a/5817 | 1,190 clone; 2,730 is_contiguous; 1,428 contiguous; 4,717 is_set_to cases. All 170 validation sources and selected reference/index archive published; large native/Owner payloads remain external dependencies. |
| HIA huge-empty output layout / 1396 | 修复超大空张量的 6 次默认输出布局差异；固定 Torch 对照、完整 2,559 对布局／1,334 个单轴输入／1,656 个 Tensor 及旧功能回归通过；实际 OOM／恢复和独立回放通过 | [完整 HIA 修复与原始记录](tools/current_runtime/rankn_i64_empty_layout_v1/README.md)；保留 1 项已明确的输入构造边界差异；全量 PyTorch 合同继续推进 |
| HIA rank-N I64 single-axis reductions / 1394 | 两次完整冷构建一致；1,334 个固定 Torch 输入、108,368 次归约选择及 480 次非法轴请求通过；11,052 帧独立回放、16 次真实 OOM／64 次恢复与原 Tensor／有限旧功能回归通过 | [完整实现、原件与复现](tests/rankn_i64_dim_reduce/README.md)；15,423 份原件完整归档并恢复校验；仅闭合所列 CPU I64 单轴接口，完整 API 与系统合同继续推进 |
| [Rank-N Tensor first execution](evidence/scope-rankn1347-first-execution-code-results-20261212/README.md) | Native core, alias and protocol gates plus independent complete replay | Exact b89a/5817 candidate: 1,998 core + 2,268 alias + 115 protocol cases, 276,312 native frames; 38 complete source files and results. Owner33 is HIA-model-only; full raw archive publication, legacy/resource and full PyTorch qualification remain open. |
| [HIA broadcast offset native gate](evidence/broadcast-offset-native-and-pure-20261212/README.md) | Direct machine-code execution and strict fixed-case readback | 109,076 frozen cases + 49 controls; all 109,125 frames independently read back; all 837 originals restored. Standalone helper only; Tensor and full PyTorch qualification remain open. |
| [Rank-N broadcast shape reference](evidence/scope-broadcast-shapes-reference119182-20261212/README.md) | Complete fixed PyTorch shape comparison | 119,182 original cases; 119,178 comparable cases agree, four rank ABI boundaries retained; all 191 originals restored. Shape arithmetic only; Tensor and full PyTorch qualification remain open. |
| HIA rank-N I64 default output layout / 1383 actual native | 2,559 对真实 PyTorch 输入、7,677 次请求；7,485 个成功输出的默认 shape／stride／物理字节一致；8,109 帧独立回放及完整归档恢复通过；新映像通过原 Tensor 与旧功能共存回归 | [完整实现、原件和回归](evidence/rankn-i64-default-native-20261212/README.md)；超大空张量仍有 6 次操作接受域差异及 1 项输入构造差异，完整保留并继续闭合 |
| [Rank-N geometry 1347 source](tools/current_runtime/tensor_rankn_geometry_v1/PROTOCOL.md) | Complete source and one independent cold build | Wire 147 v1, CPU dtype 0/1/2/4/5/6, rank 0..64; 53 production files, 26 compiled units and one link; 933 originals fully restored. Runtime and full PyTorch qualification remain separate. |
| HIA rank-N I64 broadcast add/sub/mul / 1365 actual native | 2,401 对真实 PyTorch 输入、7,203 次请求及实际 OOM／恢复通过；新映像另行通过原 1,656 个 Tensor 案例和旧功能共存 | [完整实现、独立回放和回归](evidence/rankn-i64-binary-native-20261212/README.md)；149 明确输出 C-contiguous，4,602 项默认 Torch stride 差异完整保留；默认布局由 150 后继独立验证 |
| HIA rank-N I64 sum/prod/amin/amax / 1353 actual native | 新增四个 rank 0–64 全轴归约；1,263 个真实 PyTorch 输入、5,052 次请求通过；新映像另行通过原 1,656 个 Tensor 案例与旧功能共存回归 | [实现、独立回放及新映像回归](evidence/rankn-i64-reduce-native-20261212/README.md)；限定 I64／CPU／无梯度，全 API 和按轴归约仍另行实现 |
| HIA checked rank-N broadcast iterator / native | 原 109,076 个算术案例和 43 个协议控制全部机器码通过；109,119 帧、54,247,105 原始传输字节独立回放通过 | [可重建源码、完整原件及恢复回放](evidence/rankn-broadcast-native-20261212/README.md)；广播 Tensor 算子另行接入 |
| HIA checked rank-N broadcast shape planning | New source; 119,182 guarded arithmetic cases and 20 semantic mutation controls passed; refusals preserve all memory; complete original results archived; native integration pending | [`evidence/rankn-checked-broadcast-shape-model-20261212`](evidence/rankn-checked-broadcast-shape-model-20261212) |
| HIA rank-N Tensor / 1347 actual native | 修复真实编译失败；两次完整 26-object 冷构建逐字节一致；1,656 个 PyTorch 对照案例、实际 OOM／释放恢复、旧算子共存和完整回滚通过 | [完整实现与实际证据](evidence/rankn-native-tensor-20261212/README.md)；覆盖 rank 0–64 的六 dtype 存储／几何／生命周期，高维通用算子、AD 和完整原 35 组仍独立验收 |
| HIA checked rank-N iterator / native | 原 42,218 个算术案例及 29 个协议控制全部通过机器码执行；完整 42,247 帧独立回放通过 | [可重建源码与完整原件](evidence/rankn-native-iterator-20261212/README.md)；此项为独立迭代器验证，Tensor ABI 另行验收 |
| HIA checked rank-N broadcast iterator | New source; 109,076 independent arithmetic cases and 15 semantic mutation controls passed; all original model records archived; native Tensor integration pending | [`evidence/rankn-checked-broadcast-iterator-model-20261212`](evidence/rankn-checked-broadcast-iterator-model-20261212) |
| HIA `is_contiguous(memory_format)` / 1317 actual native | All 2,730 cases / 5,460 queries plus 20 extra queries and 32 packet refusals passed native and complete replay; 44,183 frames / 96,577 Owner observations | [`evidence/is-contiguous144-is-set-to1317-code-native-20261212`](evidence/is-contiguous144-is-set-to1317-code-native-20261212) |
| HIA `contiguous(memory_format)` / 1317 actual native | All 1,428 cases / 214 backward cases passed native, full replay and HIA model; 36,630 frames / 87,725 Owner observations; selected archive restored | [`evidence/contiguous145-is-set-to1317-code-native-20261212`](evidence/contiguous145-is-set-to1317-code-native-20261212) |
| HIA checked rank-N strided iterator | New source; 42,218 independent arithmetic model cases and 12 semantic mutation controls passed; complete original model records archived; native Tensor integration pending | [`evidence/rankn-checked-iterator-model-20261212`](evidence/rankn-checked-iterator-model-20261212) |
| HIA `clone(memory_format)` / 1317 actual native | Original 1,190 cases + 10 protocol controls; 240 backward calls; all 26,097 frames / 8,382 Owner records passed complete replay | [`evidence/clone143-is-set-to1317-native-pure-20261212`](evidence/clone143-is-set-to1317-native-pure-20261212) |
| Final 1300 mathematical gates: selected archive complete | All three actual Git volumes available; 2,380 originals / 165,352,458 bytes restored with original modes; large Owner corpus remains external | [`evidence/softmin-final1300-original-native-pure-20261211/archive`](evidence/softmin-final1300-original-native-pure-20261211/archive) |
| HIA `Tensor.is_set_to` / 1317 actual native | 4,717 cases / 18,868 queries; native, full physical replay and HIA predicate model passed; 15 fields per Tensor, 259,168 Owner observations | [`evidence/is-set-to1317-code-native-20261212`](evidence/is-set-to1317-code-native-20261212) |
| HIA `Tensor.is_set_to` / 1317 | Complete source admission and own 26-object cold build passed; relocated objects and full image match; runtime qualification separate | [`evidence/is-set-to1317-source-cold-portable-20261212`](evidence/is-set-to1317-source-cold-portable-20261212) |
| Original 35-group preparation / v2 | Original declaration gate preserved; 24 declarations; 47 contract and 43 source refusals passed; numerical tail separate | [`evidence/original35-declaration-domain-source-20261212`](evidence/original35-declaration-domain-source-20261212) |
| `contiguous(memory_format)` / combined 1313 | 1,428 cases passed model, native and pure; 214 backward observations; 36,630 native frames | [`evidence/contiguous145-composed1313-code-native-20261212`](evidence/contiguous145-composed1313-code-native-20261212) |
| `clone(memory_format)` / combined 1313 | 1,190 original cases retained; 10 protocol controls and complete 26,101-frame replay passed; original failure preserved | [`evidence/clone143-combined1313-native-pure-20261212`](evidence/clone143-combined1313-native-pure-20261212) |
| [Typed detach and is_contiguous native/pure](evidence/typed-detach-is-contiguous-20261212/ROOT_REVIEW.md) | Typed21 +21 lifecycle on506b; query2730 /5460 original queries on95b; all actual records replayed | 30 production/reference/reader files and small results included; three large archive volumes and external raw index remain pending. |
| [Combined HIA memory formats: 1,313 functions](tools/current_runtime/integrated_memory_formats1313_v1/README.md) | Complete source plus own and relocated native builds | 143/144/145 kernels and typed detach; 26 full objects and executable reproduce exactly; numerical qualifications remain separate. |
| Final1300 original mathematical native and pure gates | [Actual completed 1,576 main +40 Saved-alias +110 lifecycle cases](evidence/softmin-final1300-original-native-pure-20261211/ROOT_REVIEW.md); two fresh original800 source admissions and complete 73,099-frame replay | Exact 3b747a45 source /1d2a9172 image. Code and small reports included; three selected archive volumes and larger raw frames remain external. Full API/system closure is unchanged. |
| Completed Expm1 exact1247 / LogSoftmax1257 replay | [Full execution source and actual results](evidence/expm1247-and-log1257-complete-native-pure-20261211/README.md): Expm1 original6394 +42 lifecycle +4 resources; LogSoftmax462 /465 sessions complete post-native pure | Candidate-specific results. Original failed LogSoftmax integrated gate remains failed; all selected large reports restored from included metadata archive. Raw frame/Owner contents remain external. |
| Relocatable final1300 build + own second cold | [Portable build commands](tools/current_runtime/integrated_retaintrue_math1300_v1/BUILD.md) and [actual complete evidence](evidence/final1300-portable-build-and-second-cold-20261211/README.md) | Fresh directory reproduces all 26 object files and full ELF byte for byte; separate second cold also passed. Build-only scope; compiler/linker supplied separately. |
| Integrated retained-gradient + exact math1300 | [Complete HIA and actual original250/new60 native](evidence/integrated-retaintrue-math1300-code-native-20261211/ROOT_REVIEW.md): 310 native processes; 15,820 frames; own 26-unit cold image | Complete original models/Owners match. Full800, mathematical pure qualification, further cold builds and raw supplement are separate records. |
| Exact Softmax/Softmin backward1300 | [Complete HIA source and original1576 main](evidence/softmax-backward1300-code-native-main-20261211/README.md) | Own image passes all 1,576 original main cases / 2,592 backward calls; historical171/428 failures preserved. Full raw archive external; pure/full800/two-cold and later composition remain separate. |
| Exact1247 fixed36 axis native and pure | 36 original Softmax/Softmin forwards; 603 frames; 308 complete Owners; independent physical archive restoration. Main backward/alias/lifecycle and full contracts remain separate. | [Code](tools/current_runtime/softmax_axis36_qualification_exact1247_v1) · [Actual evidence](evidence/softmax-axis36-exact1247-native-and-pure-20261211/README.md) |
| Scoped input verification for unchanged 1257 HIA functions | Two complete source profiles passed in 837.095s; 117 refusals + 3 positives; original budgets retained | SOURCE only; later 462-case native run has 459 pass / 3 rollback-control failures, fully disclosed |
| retain=True Saved-error correction (1271 internal functions) | Own 25-unit cold build; original250 and new60 models/native passed, 15820 native frames | Bounded retained-gradient effects; complete baseline and twelve-field new60 comparisons preserved |
| Scalar Softmax NaN correction (1295 internal functions) | One independent 26-unit cold build; all 24 original scalar native cases, 946 frames | Full-main attempt fails vector case 99; complete scalar bytes and failure disclosed |
| Integrated math + targeted gradients (1295 internal functions) | SOURCE and all 26 compiler units; original 250-case / 1000-round model passed | Three whole-parent inverses; no linked/native qualification or API completion credit |
| Exact1247 actual two-cold products / source reports | Two independent 25-unit builds; 52 tool processes and complete file comparisons; all 50 objects and 2 ELF files archived | Actual source/cold passed; no Tensor/autograd runtime qualification; 5,046 transitive originals explicitly outside this bounded packet |
| Retained intermediate gradients bb89 / 1,271 functions | 25 production files; fixed 250 cases / 1,000 rounds; own native 13,084 full frames, 221 rollbacks and 24 semantic commits | Fixed domain passed; new retainTrue baseline has 29 differing cases / 60; one cold only, no full800/two-cold transfer |
| LogSoftmax1257 runtime source / exact1247 original35 binding | 7 production files; actual full800 source admission, 47 refusal controls, 1,758 input identities; genuine cold9992 binding | Source admission passed; runtime ancestry cost exceeds unchanged 1,800s budget; original35 numerical outcome pending |
| 中间目标传播与 Saved 错误状态修复 | [75 份实现文件及实际原生记录](evidence/targeted-grad-saved-exception1270-code-native-20261211/ROOT_REVIEW.md)：`caff4abb…` 原四条失败已修复；250 案例／1,000 轮有界模型与 12,854 帧真实 native 回放通过，406 次完整回滚及 4 次语义错误提交均匹配 | 包含完整 HIA 与 664 份选定原件；200 轮 retained-intermediate 仍明确不支持；全量逐帧归档、完整 800／两冷及 API 合同另行验收 |
| LogSoftmax 的 NaN 字节修复 | [完整 HIA 层及实际机器码证据](evidence/logsoftmax-private-nan1257-complete-v1/ROOT_REVIEW.md)：`7b29179f…` 原 345 例逐位一致，45 有限值回归保留；25 单元重新编译和链接通过 | 本次执行实际 70 函数算术闭包；完整 runtime 只完成构建，Tensor／Owner／自动求导及完整 800 来源仍需同源验证 |
| 原 35 组的完整 SOURCE 恢复 | [87 份生产文件与实际 9bb8 原件](evidence/exact1247-original35-source-completion-v1/ROOT_REVIEW.md)：完整 56 文件逆像、800 来源及原 dtype／资源／执行控制均通过；497 份声明原件恢复核验 | 原 35 组／16,365 例、76 控制、F64 视图和资源矩阵保持原要求；SOURCE 通过不等于这些原生数值门通过 |
| RReLU／Rsqrt 来源准入 | [89 份生产文件与原控制](evidence/exact1247-rrelu-rsqrt-source-completions-v1/ROOT_REVIEW.md)：`241f48b0…` 原 99d9／99da SOURCE 和完整 800 来源恢复通过 | 143 份声明原件已恢复；传递输入未全部入包；同源数值、RNG 和资源门仍待执行 |
| Neg／Softmax 四组模型的完整原件 | [可恢复归档与实际报告](evidence/negative-softmax1251-four-models-20261211/README.md)：`c5e448bb…` 原 1,576 主案例、40 别名＋110 生命周期、205 几何帧及 36 轴案例；136,826 份原件逐份恢复核验 | 完整逻辑数据约 47 GB，实际逐份恢复而非同时展开；模型未授原生或 OS 回滚资格，140 条无独立原始前后态的调用保留边界 |
| Neg／Softmax 的目标梯度入口后继 | [完整 14 个新增 HIA 函数与实际原 290 例](tools/current_runtime/negative_softmax1265_targeted_entry_v1/README.md)：`5706715a…` 的来源、25 单元编译和 290 案例／870 轮模型全部通过 | 独立候选；原生、OS 事务及完整 800 仍待验证；本增量包含完整代码与实际报告，较大原始帧集未包含在本包 |
| 目标梯度的单 Owner ABI 修复 | [6 个实际 HIA 函数与原始证据](tools/current_runtime/targeted_grad_single_owner_1251_v1/README.md)：`5bc91c0c…` 原 25 单元编译、一次独立冷构建和完整 250 案例／1,000 轮原生回放通过；12,713 帧响应及完整 Owner 逐字节一致，503 次错误回滚通过 | 原模型 507 数值对照、153 异常匹配、340 明确不支持保留；原生错误帧观察器失败及完整修正逆像保留；中间目标、完整 800 来源封存、两冷构建资格及完整 API 验收仍待闭合 |
| 冻结 1247 数学候选的完整 SOURCE 恢复 | [实际 9794 完成证据与全部原件](tools/current_runtime/softmax_exact1247_source_protocol_bridge_v2/evidence/actual9794-v1/ROOT_REVIEW.md)：46 项局部控制、25 个物理编译单元、1,548 份来源到原始 800 的完整逆向通过；桥的 26／14／11 项原拒绝全部通过，20 份完成记录及共 183 份原件已恢复核对 | 来源仍为 `241f48b0…`；同源冷构建和原始数值／资源门分别验收，历史 9428 未知终态继续保留；归档列明全部 1,548 来源身份，但只收录明确声明的完整文档与编译目录 |
| 冻结 1247 的 Expm1 三项来源门 | [58 份完整生产源码及 86 份原件](evidence/exact1247-expm-source-binding-recovery-v2/ROOT_REVIEW.md)：99／38／40／11 项来源控制、1,704 份来源到原 800 的完整逆向通过；原打包失败与修正逆像保留 | 绑定 `241f48b0…`；原 6,394 主例、42 生命周期、4,080–4,095 批次及四项 C/F 资源场景仍须在同源实际映像执行 |
| 冻结 F32 Softmax／LogSoftmax 的云端原生门 | [GitHub 运行 48819346729](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/48819346729)在 `8c41313c…` 实际通过 146 份输入绑定、隔离重编译／链接及两映像 1,404 帧；690 官方前向例＋12 继承控制全部通过，[完整日志与收据](docs/native-softmax-ci.md)已发布 | 只绑定 `d2ec127b…` 冻结前向来源；后继整镜像、反向、完整原始组及系统合同须各自实际验收 |
| Neg 与反向修复的 1257 来源合流 | [完整可逆生产组件](tools/current_runtime/integrated_softmax_negative1257/README.md)及恢复包已发布：3 个原函数替换、4 个原 Neg 辅助函数，1,250 个选定函数体不变；完整父源双逆向、原解析器、SSA 和损坏拒绝通过 | `d624a5b5…` 为源码资格；后续标量／非末轴合流及完整 800 来源链、冷构建和原生数值验收分别绑定 |
| F32 Neg 与精确 Softmax 合并 | [40 项完整源码与证据](evidence/negative-softmax1251-source-20261211/ROOT_REVIEW.md)：3 个整函数替换、4 个 HIA 辅助函数；其余 1,244 个父函数原字节不变，原解析器／全函数 SSA／完整父源码逆向及 18／36 来源控制通过；135 份原件已恢复核对 | 来源 `c5e448bb…` 与 `241f48b0…`、独立 backward 合并候选分别绑定；四组模型结果另列，whole-800、编译、冷构建和原生验收仍须完成 |
| 冻结 1247 候选的原始数值门接入 | [完整来源恢复与接入源码](evidence/exact1247-recovery-qualification-source-20261210/RESULTS.md)：18 份证明桥源码与 21 项准备拒绝；17 份 Softmin 接入源码与 94 项拒绝／10 项正控；Rsqrt、RReLU 和冷构建控制器完整逆向核对 | 原 SOURCE9428 未知终态保留；SOURCE9794 已完成并见上方证据，同源冷构建与原始数值／资源门仍分别验收，独立跨边梯度返回元数据仍未实现 |
| F32 Neg 输出与传入梯度布局 | [29 份完整生产文件与实际来源终态](evidence/negative-f32-preserve-format-source-20261210/CURRENT_RESULTS.md)已发布；18／36 来源控制、18 项框架拒绝、24 个编译单元及 1,528 份来源到 800 的完整还原通过；全量证明、36 份终态原件已恢复核对 | 独立来源 `d2e8dac7…`；290 例／870 轮模型在单独 `ea34c83e…` 观察候选上执行，保留旧 38 例失败和未观测字段；该独立来源的冷构建与原生总体仍待完成；1247 合流另见上方 `c5e448bb…` 候选 |
| 1247 函数 Softmax／Softmin 来源增量 | [91 份完整生产文件、58 项配套证据与三个验收控制器](evidence/exact1247-source-models-20261210/README.md)已发布；四组纯模型结果、46 项局部控制、92 次拒绝、25 个物理编译单元通过；323 份选定原件已恢复核对 | 冻结来源 `241f48b0…`；历史来源作业 9428 的监督进程未确认终态；恢复 9794 已实际完成，完整证据见上方；冷构建、原始原生总体和独立修复合流仍待完成，不能转移其它候选的资格 |
| 共同来源组合与输入遍历修复 | [92 份完整生产文件和实际 SOURCE 终态](evidence/common1217-source-and-input-sharing-20261210/README.md)已发布：65／130 来源控制、32 次验收记录拒绝、24 个编译单元、1,388 份来源到原始 800 的完整还原通过；独立差分确认原 1,363 份完整字节相同，恰增加 22 份核验器文件 | 冻结来源 `00c1e41e…` 的多元素 Saved 别名和 softmax 舍入问题保留真实失败，由独立后继修复；此父来源尚未启动冷构建或原生验收，继承的 861 项控制仍在最终共同冷构建执行 |
| 输入梯度 preserve 缓存修复 | [13 份完整生产源码与实际源码验收](evidence/incoming-cache1179-source-v2-20261210/README.md)：31 项反例／62 次拒绝、5 项合同拒绝、24 个实际编译单元，以及 1,137 份来源到原始 800 的完整逆向全部通过；只改一处原函数并新增两个 HIA 函数 | [1,443 份完整原件归档](evidence/incoming1179-complete-source-raw-20261210/README.md)已恢复核对并发布；绑定独立源码 `2f97263d…`，原反例构造失败保留。该候选的原生映像验收仍待完成，结果不转移到共同候选 |
| Expm1 共同来源验收接入 | [44 份完整生产文件与实际 SOURCE 结果](tools/current_runtime/integrated_activation1217_expm1_binding_v3/evidence/source-only-v3/README.md)已发布；1,474 份来源到 800 的完整逆向、原 99／38 项来源控制、11 项协议拒绝及 14 项证明适配拒绝通过，108 份声明原件全部恢复核对 | 绑定 `00c1e41e…`／`7867c67d…` 的来源验收；保留原 6,394 例、42 项生命周期、固定 4,080–4,095 批次及 4 项资源场景，仍须在后继实际新映像执行。小归档列明 1,293 份外部来源捕获文件的身份，不声称包含其全部物理文件 |
| Expm1 在最终 1177 上的独立组合 | [32 份生产文件和实际源码门](evidence/expm1186-controls-v2-source-20261210/README.md)已发布：79 项反例／158 次拒绝、24 个实际编译单元、1,220 份完整来源到 800 的逆向均通过；保留全部原数值代码、参数上限和预算 | 此结果绑定 `7ecf8c44…`；尚未执行该候选的原生映像，继承的 861 项反例在共同冷构建中执行一次 |
| Rsqrt 共同来源验收接入 | [50 份完整生产文件与实际 SOURCE 结果](evidence/rsqrt-common1217-source-binding-v2-20261210/README.md)已发布；77／99 项原来源控制、16 项元数据、11 项协议、13 项证明适配及 2 项原 profile 拒绝通过，1,421 份来源到 800 的完整逆向通过 | 三个原阶段均保持 7,200 秒预算；旧超时失败完整保留。绑定 `00c1e41e…` 的来源资格，原 13,276 例、13,203 梯度例、42 项生命周期和 4 项资源场景仍须在后继新映像实际执行 |
| Rsqrt F32 源码与参考验收 | [98 项完整发布](evidence/rsqrt-f32-source-reference-model-20261210/README.md)包含 68 份实现／验证文件及三卷原件归档；1,719 份原始文件经独立恢复逐字节核验。13,276 项参考、42 项生命周期和 4 项资源用例分母保持原样 | 当前为源码、参考与描述符模型证据；Rsqrt 原生映像验收仍须完成，参考结果不转移到新源码身份 |
| 默认 800 运行时 | [完整托管产物独立回读](validation/current-runtime800/native-execution-20261208/README.md)通过原 35 组／16,365 例，以及独立 F64 视图 1,124 例／1,175 会话 | 默认入口继续保留；后继候选须在自己的映像上重新执行所需完整门 |
| 共同候选的原 35／76 组接入 | [42 份完整验收接入源码](evidence/common1217-original35-source-20261210/README.md)及[14 份执行控制器和资源读回源码](evidence/common1217-original35-execution-source-20261211/README.md)已发布；88 项控制器拒绝、资源 32 项继承／64 项新增拒绝通过，79 份完整原件已还原核对，保留原 35 组／16,365 例、F64 1,124 例／1,175 会话和 7 个资源场景 | 当前控制器绑定冻结的 `00c1e41e…` 与来源核验器 `7867c67d…`；缺少真实冷构建、映像或计数绑定时先拒绝。该父来源的 Saved 别名和数值缺陷由独立后继修复；原 76、模式及全部原生组仍须在新映像实际执行 |
| Owned 视图梯度修复 | [固定原批 64–71 的实际执行](evidence/owned1177-original-batch64-71-executed-20261211/README.md)通过 8 例、16 次反向、1,404 帧和 328 份完整 Owner 回读；案例 71 的持有别名与梯度在同一 Storage／Version 上从版本 0 更新到 1 | 该结果绑定源码 `3d93d169…` 和 ELF `b2c63649…`；原完整 4,014 例和最终后继映像的验收仍须完成 |
| grad_fn／模式与最终视图／Saved 修复 | [grad_fn 完整源码和观察器](evidence/gradfn-mode1177-source-and-observers-20261210/README.md)及[最终组合源码证据](tools/current_runtime/integrated_activation1177_view_saved/evidence/source-only-v1/RESULTS.md)全部发布，共 43 份生产文件、35 份证据文件；最终源码 `9e65a4c2…` 通过 24 个编译单元、54 项本层破坏控制／108 次拒绝与 1,124 份来源到 800 的完整逆向 | 后继仍须在自己的实际映像上完成原始组及所有依赖验收；旧映像通过记录不能转移。RReLU 创建次序和梯度缓存后续修复按各自源码身份另行验证 |
| Expm1 非连续种子反向修复 | [实际原生与完整纯读结果](evidence/expm1104-actual-native-summaries-20261210/README.md)：源码 `649ecc98…`／ELF `4c79b883…` 的两次独立冷构建、原批 4,080–4,095、完整 6,394 例＋42 项生命周期，以及另列的 4 项 C/F 资源用例均通过；完整终态与纯读报告已发布 | 全部原件归档已通过恢复核验，49 个原始分卷及 2 个目录分卷待上传；结果只绑定该独立源码／映像，后继共同候选仍须重新执行原门 |
| RReLU 共同来源验收接入 | [47 份完整来源文件与实际 SOURCE 结果](evidence/rrelu-common1217-source-binding-v2-20261210/README.md)已发布；原 41 份验证输入与远端完整 Git blob 相同，5,452 项来源拒绝、完整还原到 800、原 11 项协议拒绝及 19 项新增证明适配拒绝通过 | 绑定 `00c1e41e…` 的来源验收；1,754 例及其首次／重复反向、100 项拒绝、116 项生命周期、4 项资源和完整 RNG 状态仍须在后继的实际新映像上执行，旧映像结果不转移 |
| RReLU Saved 创建次序修复 | [完整生产源码与实际预检终态](evidence/rrelu-saved-order1177-source-20261210/README.md)：私有 noise 先于输出分配；其余 1,176 个函数保持原字节。7 帧原始 Owner 复现、两个 Saved getter、三次审计、8 项语义反例／16 次生产拒绝及 1,145 份完整来源到 800 的逆向通过 | [两个完整归档分卷与恢复程序](evidence/rrelu-saved-order1177-complete-raw-20261210/README.md)已发布，2,835 份原件均已恢复核对；修复后原生映像验收仍待完成，默认 800 入口不变 |
| F64 sqrt EXHA 后继 | [packet 后继](tools/current_runtime/f64_packet_exha_amd/README.md)通过原严格 55 例数值检查及后继独立读回，保留原 CI 读回失败；[公开 tensor 后继](tools/current_runtime/f64_tensor_exha_current/README.md)通过 279 例／620,524 元素及完整回读；最终 `9e65a4c2…` 已逐体继承全部 31 个 EXHA 函数 | 旧 RNE 与固定 Torch 路径差异的失败记录保留；已继承的源码仍需最终新映像验收，CPU 路径约束保持原合同 |

Owned 回归的完整发布包保存 4,163 份逻辑记录、378,167,253 字节，恢复后逐件核对原始内容和模式。固定官方 wheel 与 12,567 个安装成员是明确声明的外部依赖；全部 960,808,039 字节已再次按原参考读取规则验证。它们不计作包内的原始归档字节。

最终候选的 PReLU 与 nan_to_num 源码接入已通过，分别保留原 23／20 份来源文件及全部原谓词。完整执行控制器仍要求 PReLU 的 11,152 例、57 项拒绝、103 项生命周期和 2 项资源场景，以及 nan_to_num 的 9,872 例、204 项拒绝、43 项生命周期和 2 项资源场景。当前新实现继续补 F32 `rsqrt` 前向、Saved result 和一阶反向；这项工作在独立目录进行，尚未获得原生运行资格。

固定 1009 候选的[托管运行 48644810491](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/48644810491)已结束且结果为成功，绑定提交 `138401f2702333247e2cf610e37011d8838fcf6d`。该托管产物的完整独立回读仍待完成，不能作为最终 1177 候选的资格。下一步依赖与完整目标见[继续执行计划](docs/continuation-plan.md)。

## original35 资源验收的后继源码

[1173 资源准入源码](tools/current_runtime/original35_activation1173_resources_templates/README.md)及[完整源码证据](tools/current_runtime/original35_activation1173_resources_templates/evidence/source-only-v1/README.md)已提供 17 份实现文件。原有 10 项拒绝检查、52 项新增图域检查、32 项完整 Owner／实际请求检查，以及 53 项绑定拒绝检查均已实际通过。发布的 35 份文件包括可逐字恢复的 34 份原始输入和输出，共 6,926,084 字节。

这一层从完整 Owner 字节解析公共 Tensor 句柄的代次、存活状态和反向根节点，核对全部 84 字描述符及完整可达关系；源码绑定器要求实际成功的 1173 冷构建与重新生成的全部 206 份观察器逆像。当前发布的是尚未填入实际 ELF 与适配器身份的源码模板。原始 35 组／16,365 例、额外 F64 1,124 例／1,175 会话及资源预算均保持原要求；后继原生执行和新增 Owner 记录的最终独立读取仍需完成。这些源码检查没有授予数值或资源运行资格。

## 各组件发布时的实现与验证记录（2026-12-10）

以下保留各组件当时的范围和原始状态；当前后继候选的状态以上表及其固定身份证据为准。

已经完成两次实际冷构建及有限范围运行验收的激活函数组合包含 **1,083 个 HIA 函数**。后续 PReLU／nan_to_num 组合包含 1,119 个函数，首次冷构建发现跨 block 重复 SSA 名，真实编译失败，依赖的数值验证没有启动。新的 [SSA 修复层](tools/current_runtime/integrated_activation1119_ssa/README.md) 对 11 个函数中的 12 处局部绑定进行确定性重命名，完整逆向恢复原源码，所有 23 个物理编译单元实际编译通过；原失败与全部诊断均已完整发布。后续实际运行暴露了 PReLU 公共 Tensor 句柄被当作内部节点的问题；修复已纳入后续组合，修复后 1154 的两次独立冷构建已完成；严格机器码数值验收及完整回读继续执行。此处的函数数是实现规模，完整 PyTorch 声明和系统合同仍按上面的独立账本计数。当前默认 800 源码入口继续保留；新候选尚未完成替换默认入口所需的完整验收。

| 已发布证据 | 本次实际范围 |
| --- | --- |
| [1083 冷构建与 Mish](tools/current_runtime/integrated_activation1083/evidence/cold-mish-pass-v1/README.md) | 两次实际冷构建及同一映像上的 Mish 专项与完整物理回读 |
| [GLU](evidence/glu1083-private-scalar-fixtures-20261210/README.md) | 6,346 个主例、3,389 个反向、55 项拒绝、35 项生命周期及前后向真实内存不足／恢复；完整机器码执行与回读通过 |
| [继承的同视图案例](tools/current_runtime/integrated_activation1083_inherited_same_view/RESULTS_V1.md) | 72 项实际执行及独立回读，含 60 项激活函数与 12 项 Softmax／LogSoftmax |
| [元数据](tools/current_runtime/integrated_activation1083_metadata_v2/RESULTS_V3.md) | 804 项实际执行及独立回读，保留原失败及明确的观察器修正 |
| [原始混合图](tools/current_runtime/integrated_activation1052_mixed_ownership1083/evidence/executed-v3/RESULTS.md) | 1,092 项：732 项图矩阵、264 项修改、72 项释放及 24 项错误；实际执行和完整物理回读均通过 |
| [补充混合图](tools/current_runtime/integrated_activation1083_additional_mixed/RESULTS_V2.md) | 844 项 Mish／SELU 混合图及独立回读；不包含 GLU 混合图或修改案例 |
| [混合图反向的内存不足与恢复](tools/current_runtime/integrated_activation1083_mixed_resource_v4/evidence/executed-v4/RESULTS.md) | 2 例、4 次成功反向、6 次真实资源拒绝；375 帧、115 份完整 Owner 和 11,010,048 次数值比较经完整回读 |
| [SELU 与 24 项同视图检查](tools/current_runtime/evidence/selu1083-same-view24-qualification-20261210/README.md) | SELU 2,680 项主例、1,344 项反向、26 项生命周期和真实前向内存不足恢复，以及另行记录的 24 项同视图回读 |

这些运行证据仅绑定 1083 的源码 SHA256 `c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214` 和 ELF SHA256 `672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289`，不会自动转移到后续组合。报告归档与原始逐帧、Owner 字节的保存范围由各证据说明明确列出。

[F32 nan_to_num v4](tools/current_runtime/nan_to_num_f32_v4/README.md) 已新增原生前向、一阶反向与布局逻辑，完成完整 800 来源逆向验证、62 项源码破坏控制、冻结工具链解析与分区。实际 HIA 解释器通过 20,160 次数值字比较及 7,505 项布局输入的 22,515 次布局比较；这是源码模型证据，尚未赋予机器码运行资格。早期两次布局失败与源码封存入口失败均随证据保存。

[F32 CELU](tools/current_runtime/celu_f32/README.md) 已发布完整组件源码及原始参考／模型证据。独立组件在固定 1083 来源上包含 1,095 个函数，完整源码逆向与 197 项本地破坏控制通过。修复负 NaN alpha 的符号／载荷后，整数 HIA 模型的 1,600 个案例、32,730 个原始 F32 数值字及前后向布局全部通过；最初的 685 个数值字差异和两次源码驱动记录均完整保留。两份可恢复归档合计保存 393 个成员条目、224,926,830 字节，包含重复封存的来源；每个条目的大小、模式与哈希已经核验。该结果是源码／模型资格，尚非 CELU 机器码运行资格。

SSA 修复的独立源码复核覆盖全部 1,119 个函数及完整 ABI；822 个来源文件还原至原始 800 源码，61 项新增完整源码破坏分别被两条生产检查拒绝，共 122 次拒绝。原始 1,092 项混合图及其纯回读、Mish 专项均已完成新身份的源码接入，原数值谓词没有变更。完整归档保存 3,090 个原始成员、291,817,366 字节，另含一份内嵌目录；源码资格与冷构建、运行资格分别记录。

CELU 的[完整验收源码及严格参考](tools/current_runtime/celu_f32_qualification_v1/RESULTS_SOURCE_V1.md)已发布：原 1,600 项矩阵包含 1,224 个完整成功、336 个前向参数拒绝，以及 40 个前向成功后的反向系数拒绝；另保留 12 个 SavedVersion／错误优先级案例。全部四份原始研究观测保持一致，成功案例均增加首次和重复叶梯度、完整物理状态及梯度对象别名检查。359 项来源控制已通过拒绝验收，完整来源还原至 800 源码；1,020 份原件、99,833,616 字节已完整归档并恢复核对。两次冷构建、101 个原生子进程和完整物理回放仍须在新映像上执行，资源压力门由下述补充包接续验收；这些结果仍属源码和严格参考资格。

CELU 的[生命周期与资源补充源码及严格参考](tools/current_runtime/celu_f32_lifecycle_resources_v2/evidence/source-reference-v1/RESULTS.md)已发布。alpha 1.0 与 0.5 分别覆盖原 43 种生命周期场景；固定参考实际通过 86 个场景、92 次成功反向、20 次 SavedVersion 拒绝、10 次已释放 SavedTensor 拒绝及 4 项资源恢复参考。原 1,612 项矩阵及预期值保持不变，补充输入使用 F32 的 -0.5 覆盖非线性分支。153 项源码拒绝控制、31 项资源压力与 Owner 检查器控制，以及最终 1173 的完整 800 来源绑定和 11 项协议拒绝均已通过；参考进程前后均核对 12,567 个安装成员和全部 11 项来源条件。

该补充包包含 105 份发布文件，完整归档保存 1,170 份原件、98,286,642 字节，按 1,007 个内容对象去重并提供实际二进制分卷。原来源路径错误导致的失败、修正后的原始进程和所有参考观测均逐字保留。这里通过的是源码与严格参考；86 个原生生命周期案例、4 项真实内存不足／恢复及完整物理回放仍须在最终共同映像上实际通过。

[RReLU 算术与随机状态的完整原始证据](evidence/rrelu-f32-math-and-rng-20261210/README.md)已封存：保留原来的 1,826 个参考案例，其中 1,754 个成功、72 个参数拒绝。新增 14 个 HIA 算术/RNG 函数构成 1,097 函数的源码模型；前向和反向分别 107,766 个 F32 原始字、54,693 个训练噪声字以及每个成功案例完整的 5,056 字节 RNG 状态均与固定参考一致。独立回读还核对了完整原始记录、四个 RNG 函数的逐字节还原，以及参考 CPU 函数全部 3,733 字节机器码。

这一结果只证明所列算术与 RNG 源码模型。Tensor 分配、输出物理布局、梯度累积、SavedTensor 生命周期和内存不足恢复仍需由对应的 HIA 原生候选单独通过。包内完整保存 111 份原始文件、296,605,495 字节数据，提供可还原原始路径、模式和全部字节的 CAS 分卷；另行声明并锁定参考动态库。这里的 1,097 是内部函数数，完整 PyTorch API 验收分母与完成计数保持原有口径。

[RReLU 原生组件与冻结验收源码](evidence/rrelu-native-qualification-source-20261210/README.md)已发布：16 份完整组件文件在固定 1,083 函数来源上实现前向、反向、Saved noise、Generator 更新和布局分派，形成 1,102 函数的源码候选；23 个物理编译单元预检通过，首次 support ABI 准入失败完整保留。41 份冻结验收输入覆盖 1,754 个主例的首次与重复反向、100 个拒绝、116 项生命周期和 4 项资源场景。5,452 项源码破坏控制已全部拒绝，另行保留 14 项生命周期／资源源码拒绝控制。

完整归档保存 346 份原件、244,948,197 字节，包括扩展严格参考、Generator 专项探针、独立 Tensor 相位检查和编译记录；全部原件已按完整路径、字节和模式恢复核对。Generator 探针通过不代表 RReLU 原生运行通过。最终组合的来源绑定、两次冷构建、实际 RReLU 执行与完整纯回放仍须完成，完整 PyTorch 声明及系统合同闭合数保持不变。

[1173 RReLU 整合候选](tools/current_runtime/integrated_activation1173/RESULTS.md)的完整源码已发布：在修复后的 1154 来源上新增 19 个函数并接入 6 处共享分派，形成 **1,173 个函数、16,119 个 block、24 个物理编译单元**。原 RReLU 算术、Generator、Tensor 和布局函数保持完整字节一致；检查器同时还原整个 1154 父来源、独立的 1102 RReLU 组件以及原始 800 来源。935 份完整来源输入、107 个本层源码破坏案例／214 次拒绝、2,158 项类型成员检查、332 项梯度路由检查及全部 24 个实际编译单元已通过源码准入。

本次包含 14 份生产源码、31 份发布文件，归档逐件保留 318 份原始记录、118,020,045 字节，包括完整编译输入和对象、来源证明、控制记录、日志及先前预组合状态。额外的 735 个完整来源反例／1,470 次拒绝与两次独立 24 单元编译、链接由单独冷构建记录确认。1173 的机器码数值、完整 RNG、SavedTensor、真实资源耗尽／恢复及原始 35 组与 F64 全量回放仍须实际执行；源码函数数不增加完整 PyTorch 声明或系统合同的闭合数。

[1154 集成与 PReLU 公共句柄修复](tools/current_runtime/integrated_activation1154_prelu_handle/RESULTS.md)的完整源码已发布。集成层保留 CELU、GELU 的原始 HIA 数值函数，152 个源码破坏案例产生 304 次拒绝。PReLU 修复将权重参数的查询从 `resolve_handle` 改为 `public_node`，将公共 Tensor 句柄正确解析为内部节点；两个修复层各保留 19 个源码反例和 38 次拒绝。修复后的 1154 源码已通过全部 23 个物理编译单元及完整 800 来源逆链检查。

四个模块共 37 份生产源码、56 份发布文件，同时保存 1,449 份完整原件、236,770,146 字节的来源与编译记录。Mish 接入保留原 2,632 个主例、26 项生命周期和资源检查，并通过原 27 项源码控制及 30 项完整文件还原控制。该包记录源码资格；新的冷构建和实际数值结果由各自执行记录单独确认。SSA1119 的完整原生执行证据另包继续发布，活动中的冷构建及数值输出没有混入这份已冻结归档。

[PReLU 与 nan_to_num 的 SSA1119 验收源码](evidence/activation1119-ssa-qualification-source-20261210/README.md)已完成新候选身份绑定并发布。43 份原始输入文件逐字节保留，两份生成合同及两个等待控制器绑定修复后的候选；完整 800 来源逆链一并保存。PReLU 的 11,152 个案例、57 项拒绝、103 项生命周期及 2 项资源案例，以及 nan_to_num 的 9,872 个案例、204 项拒绝、43 项生命周期及 2 项资源案例，仍须在新的共同映像上实际执行。此次 103 份发布文件及完整原始来源归档只确立源码接入资格，未转移旧映像结果。

[F32 GELU](tools/current_runtime/gelu_f32/README.md) 已发布完整 HIA 组件、数学来源及[完整参考和验收源码](evidence/gelu-source-model-and-qualification-20261210/README.md)。固定 1083 来源上新增 23 个函数，完整组件包含 1,106 个函数；精确与 tanh 两种模式的 5,430 个成功案例、97,004 个原始 F32 数值字和 10,860 项布局在整数 HIA 源码模型中全部一致。新的严格参考完整重跑原始成功观测，并记录首次／重复反向、86 项生命周期、4 项资源参考及 34 项拒绝边界。原生验收源码通过 357 项破坏控制、16 份完整框架逆向及 48 项实际篡改拒绝；两次冷构建及完整机器码执行／回读仍待完成。原数学模型失败、末尾换行来源修正和 MKLDNN 标签纠正均保留在原始证据中，435 份原件、251,400,914 字节已按完整内容对象归档并逐项核验。该结果是源码／模型及参考资格，尚非 GELU 机器码运行资格。

PReLU、nan_to_num、CELU 和 GELU 的后续组合仍须完成新的冷构建、严格参考、机器码执行和完整回读。后续组合的资源压力验收、完整继承组、通用前端与 dispatcher、完整 dtype／布局、加速器、分布式和其他系统合同继续按实际缺口推进。

## 本分支新增的原生实现（2026-12-08）

本分支新增了 [F16/BFloat16 原生 log](tools/current_runtime/half_log/README.md) 和 [F32 LeakyReLU 及一阶反向](tools/current_runtime/leaky_relu_f32/README.md)，并修复了非重叠跨步视图反向传播的二次复杂度。Half log 的独立 901 函数映像通过 844 例、968,310 元素及六次完整 16 位编码检查；LeakyReLU 的独立 906 函数映像通过 2,220 例、1,110 个反向案例和 45 项控制，包括原先超时的 8192 元素内存拒绝后恢复场景。原始数值、接口冲突及超时失败均完整保留。

两者的[完整组合候选](tools/current_runtime/native_extension_integration/README.md)包含 **909 个 HIA 函数、17 个原生对象**，两次冷构建源码、全部对象和 ELF 一致。[新增工作流](.github/workflows/native-extensions.yml)要求原有 27 组与新增两组在同一映像上全部重新执行；**本次 909 的完整 29 组结果仍须以该工作流的实际完成结果为准**。独立组件通过不转移为组合映像的运行资格。默认源码及其下面所述 35 组验收仍单独保留，尚未由本投影替代。

## 当前运行时

当前候选包含 **800 个核心函数、15 个独立编译单元**。每次构建使用固定 HIA ABI3 编译器重新生成全部应用对象，再由原生 HIA 链接器生成 ELF。运行时接口是有界原生二进制命令协议。默认 800 的完整托管产物已经独立回读通过：原 35 组／16,365 例及额外 F64 视图 1,124 例／1,175 会话均绑定同一实际来源与映像；见[完整执行证据](validation/current-runtime800/native-execution-20261208/README.md)。下表列出实现范围，前驱的专项结果不转移为本候选的运行资格。

| 能力 | 当前实现 |
| --- | --- |
| CPU 张量 | F32 算术与一阶反向 AD；选定 Bool/I64 路径；受限无梯度 F64，以及 F64 与 F32/Bool/I64 的混合加减乘除；F16/BF16 存储、复制、填充及 F32 转换；含 Half 操作数的 20 种公开 dtype 有序组合的无梯度乘法，F16/BF16 原生取负，固定 alpha=1 的无梯度加法／减法，以及原生真除法 |
| 对象与生命周期 | 独立 Storage/Version、Saved 张量、可微视图、公开梯度、所有权转移和失败事务回滚 |
| 公开 F64 视图 | 无梯度 `as_strided`，rank 0–4；共享 Storage/Version、根对象生命周期、重叠／零步长与空视图，含固定参考接受的有符号空形状和高元素偏移。独立 1,124 例／1,175 会话严格门及完整托管产物回读已通过 |
| 逻辑与分类 | `any`、`all`、显式 Bool/F32 `sum`；`isnan`、`isinf`、`isfinite`、`isposinf`、`isneginf`、`signbit` |
| 原生索引 | F32／Bool／I64／F64／F16／BF16 `index_select`，标量、非连续步长和独立输出；修复 F32 无梯度取错行，保留原 F32 一阶 AD |
| 前向修复 | 无梯度 matmul、softmax/log_softmax、卷积、池化、按轴归约和 cat/stack 使用显式输入；linear 匹配原生输出 Version，归一化匹配实际连续／channels-last 布局，原反向函数保留 |
| 训练 | 选定 NN 算子、反向传播、SGD/momentum、Adam/AdamW、CPU Generator 和部分随机分布 |
| Half 乘法 | rank 相关类型提升、广播、可达布局、原始右侧标量精度，以及固定 AVX2／单线程 NaN 位模式；结果具有独立所有权 |
| Half 真除法 | 保留原始右侧标量的 F32 运算精度，按固定 Torch 提升、广播和布局规则执行；1,196 项真实对照逐位检查 NaN、尾段和独立所有权 |
| Half 加减法 | rank 相关类型提升、广播、可达布局及固定 AVX2／单线程位模式；保留 Bool 减法的实际错误和两条原始同帧 FE 加法 |
| 混合 F64 算术 | F64 与 F32/Bool/I64 双向组合，rank 相关提升、广播与可达布局；I64 直接按最近偶数转换到 F64，2,541 项实际对照及原 23 个请求后继已通过专项验证 |
| 同类型 F64 算术 | F64/F64 加减乘除使用原生内核；单元素广播按实际维度排序选择 NaN 载荷。5,088 例保留原 3,288 例并追加 1,800 例维数、步长和特殊值组合，必须在当前映像上完整验证 |
| I64／F64／F16／BF16 ReLU | 命令 3／操作 5 原生执行无梯度 ReLU；保留负零，按固定 AVX2 路径匹配 NaN 位模式。776 例与原两套取负共 1,552 例已完成同构建、共用参考的专项验证 |
| I64／F64 取负 | I64 环绕取负及 F64 符号位翻转；保留 NaN payload、输入字节、布局及独立所有权，真实 OOM／恢复已验证 |
| Half 取负 | 保留 dtype、形状及输出布局；精确处理完整 32 元素向量组与标量尾段的不同 NaN 位模式 |
| BF16 转换 | 根据源和目标布局选择原生 NaN 转换路径，逐位匹配固定 Torch AVX2/AVX512 的标量／向量结果；有限值沿用原舍入实现 |
| 平台与规模 | Linux x86-64 CPU，rank 0–4；各命令独立检查形状、存储、工作量及资源限制 |

完整 Python/C++ 前端、通用 dispatcher、完整 dtype/layout/promotion、前向及高阶 AD、序列化、加速器、分布式、compile/export、数据管线及跨平台支持仍需完成。精确边界见[能力清单](compatibility/capabilities.json)及对应测试说明。

## 构建与测试

按[当前构建说明](docs/current-runtime.md)准备固定工具链和独立参考环境，然后运行：

```sh
make HEPTA_SOURCE_ROOT=/absolute/path/to/fixed-hepta-source \
     HEPTA_STACK_BUILD=/absolute/path/to/stack-budget-tools \
     HEPTA_ENTROPY_BUILD=/absolute/path/to/current-entropy-tools

make test HEPTA_SOURCE_ROOT=/absolute/path/to/fixed-hepta-source \
          HEPTA_STACK_BUILD=/absolute/path/to/stack-budget-tools \
          HEPTA_ENTROPY_BUILD=/absolute/path/to/current-entropy-tools \
          HEPTA_TORCH_PYTHON=/absolute/path/to/pinned-env/bin/python
```

产物为 `build/current-runtime/heptatorch`。`build.json` 绑定完整源码、全部新对象、工具、ELF、栈检查以及真实编译／链接退出和双流 EOF。

参考环境固定为 CPython 3.12、Linux x86-64、官方 CPU Torch 2.15.0 wheel，以及 [SHA 固定的 NumPy 依赖](compatibility/pytorch-reference-requirements.txt)。Python 组织构建和独立验收，PyTorch/NumPy 用于参考；原生应用无需这些宿主库，也无需 libm/libc。编译器首次 bootstrap 的宿主依赖见[工具链构建](docs/build.md)。

## 一个当前验收入口

`make test` 和 [Current HIA Runtime CI](.github/workflows/current-runtime.yml)先以同一实际 `build.json` 的 SHA 运行 [`f64_view/run.py`](tests/f64_view/run.py) 和 [`f64_view/qualify.py`](tests/f64_view/qualify.py)，再把 `--f64-view-directory` 交给共用的 [`tests/qualify_current_runtime.py`](tests/qualify_current_runtime.py)。协调器重新纯读完整视图证据后才执行原 35 组。当前必需范围为 **35 组、16,365 个有限案例**：保留全部前 29 组／13,851 项及原控制或明确验证的成功后继，保留 `signbit` 97 项、`index_select` 866 项及 F32 gather/scatter_add/index_add 331 项，并追加前向462项、cat/stack414项及空间／归一化344项（原320项加24个单例维度回归）。原 F64 入口 87 个请求继续完整执行：61 个保留拒绝，24 个既有数值后继（1 个取负、22 个混合算术单命令、1 个原始同帧 FE 算术事务），另加 2 个原字节不变的视图后继；两条 Bool 减法拒绝继续保留。原 Half 入口的 239 个请求完整执行：22 个乘法、2 个取负、40 个单命令加减法、2 个原始同帧 FE 加法及 22 个真除法要求实际数值和所有权验证，其余 151 个保留原拒绝行为。Half47、乘法312、加减1006和除法1196共享同一份实际1196参考及其原始进程、输入和输出。F6448与混合算术2541共享同一份实际2541参考；两条Bool减法错误仍保留。新同类型 F64 组保留两次真实数值失败记录，并要求全部 88 项协议控制和四次真实 OOM／同请求恢复。ReLU776、Half取负371与宽类型取负405必须共享同一份新 ReLU 参考及实际进程收据；原取负中的四条 ReLU 请求保持原字节，改用完整数值、布局与所有权验收。组表、额外控制和独立执行命令见[当前构建说明](docs/current-runtime.md)。

生产案例绑定本次冷构建的同一主映像；Generator 的 ABI／重排探针由当前对象另行链接并执行。每次源码或映像变化都需要新的完整运行。新的来源检查还要求固定官方 wheel 全文件身份、实际安装库与进程映射、执行前后不变，以及原始 pip／PEP610 记录。新增 F64 视图门独立要求 **1,124 例、1,175 会话、852 个接受、272 个错误、55,530 帧、391,786 项断言和 30,180 次完整 Owner 读取**，不改变原 35 组／16,365 例分母。`f64_48` 的预期为 3,285 帧／18,069 项断言／631 个 Owner blob。默认 800 的完整执行和独立产物回读已按原门通过；详见[固定执行证据](validation/current-runtime800/native-execution-20261208/README.md)、[视图合同](docs/native-public-f64-views.md)和[800 计划](validation/current-runtime800/qualification-plan.json)。历史 PR 状态只表示其原快照，不再作为当前候选的运行状态。

`make acceptance-status` 检查完整目标账本及已注册的完整契约证据。`make full-acceptance` 只有在全部声明和 17 项系统契约通过独立验收后才能返回成功。目前生产注册表为空，完整闭合数仍为 0；[完整契约验收机制](docs/full-contract-qualification.md)要求当前 HIA 源码、映像、真实构建与执行、独立参考和物理读回全部绑定，账本文字或有限案例的 PASS 不能增加闭合数。

## 仓库组织

默认生产目录保留一份完整当前源码及一组有序分区。已退休的过程源码和约 177 MB 的额外历史验证文件已移出当前目录；[历史索引](docs/history.md)指向固定 Git 提交。仍被原比较器、参考包或 bootstrap 读取的内容保留，后续按实际依赖迁移。800 的[清理摘要](validation/current-runtime800/retirement.json)仅记录已移除的未发布 799 过程计划及可恢复的原字节／模式；旧独立 F64 工作流、Native/Make 所需历史来源及历史证据仍保留。

| 文档 | 内容 |
| --- | --- |
| [当前构建](docs/current-runtime.md) | 唯一源码、固定工具、参考环境及完整当前验收 |
| [当前审计](docs/current-audit.md) | 实际结果、修复及 17 项完整系统要求 |
| [继续执行](docs/continuation-plan.md) | 后续实现依赖及完成条件 |
| [上游审计](docs/upstream-audit.md) | 固定上游目标及完整声明分母 |
| [Half 乘法](docs/native-half-multiplication.md) | 公开 dtype 提升、固定内核语义、312 项验证及边界 |
| [Half 真除法](docs/native-half-division.md) | 原生运算精度、1,196 项实际对照、原请求继承及物理回放 |
| [Half 加减法](docs/native-half-addsub.md) | 固定内核语义、1,006 项验证、同帧所有权及原 239 请求继承 |
| [混合 F64 算术](docs/native-public-f64-arithmetic.md) | 直接 I64 转换、2,541 项实际对照、原 87 请求继承和同帧所有权 |
| [公开 F64 视图](docs/native-public-f64-views.md) | 有界别名、空形状、高元素偏移、1,124 例独立门及旧请求继承 |
| [同类型 F64 算术](docs/native-same-f64-arithmetic.md) | 维度排序与 NaN 载荷修复、原失败保留、5,088 项实际对照及独立物理回放 |
| [原生前向与元数据修复](docs/native-forward.md) | 显式无梯度输入、归一化布局、linear Version、1196项新增对照及严格来源核验 |
| [原生 signbit 与 index_select](docs/native-index-signbit.md) | 准确范围、F32 缺陷修复、963 项对照及严格 CI 要求 |
| [原生 ReLU](docs/native-typed-relu.md) | 四种 dtype 的位模式、776 例、四条原请求的数值后继及共用参考验证 |
| [I64／F64 取负](docs/native-wide-negation.md) | 405 项实际对照、原 F64 请求继承及完整物理回放 |
| [Half 取负](docs/native-half-negation.md) | NaN、布局、371 项验证及真实 OOM／恢复控制 |
| [BF16 转换](tests/bf16_copy/README.md) | 布局语义、逐位对照及适用 CPU 路径 |
| [保留依赖](docs/runtime-dependencies.md) | 当前构建、35组及旧CI仍读取的文件与迁移要求 |
| [完整契约验收](docs/full-contract-qualification.md) | 固定完整目标、独立验证器、证据约束和真实闭合条件 |
| [历史记录](docs/history.md) | 已退休过程文件的固定历史位置 |

许可证与上游通知见 [LICENSE](LICENSE)、[NOTICE](NOTICE) 和 [`third_party/pytorch/`](third_party/pytorch/)。

RNG 原 74／76／10／25 项消费者已迁到[当前实际 RNG 对象](tools/current_rng_consumer/README.md)，不再恢复旧143应用源码；这条迁移仍需本次严格CI。完整PyTorch的2,590条声明、688条导数和17项系统合同仍未闭合，详见当前审计。
