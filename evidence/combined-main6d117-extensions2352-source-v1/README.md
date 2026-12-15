# 固定主线2352：HIA整合与自身冷构建

本批发布可重现的完整HIA聚合和自身冷构建记录。固定父主线为`6d117db685b11021665edcd9c877fc85bae251b6`，扩展输入为60003生产v2。后续main提交需要另行整合和验收。

## 实际源码变化

[产品目录](../../tools/current_runtime/combined_main6d117_extensions2352_v1/)包含12份固定源文件。源码7,321,478 B，Git `5bbef5d23e11c5fa38bf5f4c9ad89d14b4be9376`，SHA-256 `e95b6f387248a918c5b6bfd99ce1a834f28dd256b93c10f14aa6abfd819feeb4`。

以完整main2313为父，整体替换command、optimizer_audit、saved_release、so_audit_records，并加入39个扩展函数。2309个旧函数及38个新增函数正文逐字保持。唯一重接的新增体是saved_adleaf60001_previous_command：使用当前固定main的完整command，仅改声明名称。因此60003／60002／60001之后仍经过60012和60010，再进入229／227／226／225及原family分派。

全部2275共有父ABI与2313主线ABI保持参数类型／顺序、返回与effects。完整聚合可逐字逆回main2313和生产60003v2。Saved F32 rank≤4与captured typed optimizer Half/BF16 rank>4的准入域保持；它们共用的Owner审计和释放仍需要同映像实际验证。

## 已实际执行的源检查

原composer实际0，原Python HIA解析器和分区器实际0：2352函数、25070基本块、101906赋值指令、42单元。composer另外统计126976条缩进指令／控制行，两种统计不混用。

ROOT独立执行未改composer，实际53b841→783cb4 exit0，逐字重现aggregate、whole-inverse、opcode-map、source-lock、source-report五份完整输出。12个复用审计helper全文保持；68个Owner相关函数的156份完整版本逐体绑定三个实际父源。另读取46份原审计正文26,984,444 B、完整压缩流和原模式；首次ROOT把运输mode错误限定为0644的断言失败单独保存，实际原46份mode均为0600。修正只记录并保留原mode，产品源码未改。

## 自身冷构建已通过

原监督进程实际exit0，17.1046秒，961 B stdout／0 B stderr、双EOF，无强制清理。42个新对象和一次链接共43个工具进程，27份前置输入、50份portable输入及全部132个产物完整绑定。16参数、3返回、16 MiB image及32 MiB link门保持。

新ELF为8,941,568 B，SHA-256 `cfc572b04e2f93d4f60e6c4a68ad99fadc2a01f7266ebc8cd64abd61b00dfdff`。它不继承任何旧映像的数值或生命周期资格。

[完整cold原件](own-cold/master.json)包括222文件97,189,533 B，由20实际Git载体无损恢复。ROOT实际a87c2e→74f4f4 exit0，执行未改4785 B只读接收器，核每个成员正文和mode，并重建23,508,125 B原运输SDK；769 B原结果逐字一致。随后调用完整原42单元artifact读取器，实际绑定全部132产物、原工具和完整ELF，未重新编译或执行产品。

## 资格与后续

本批已完成完整源码整合、原解析／分区及自身单次cold。正式SOURCE、第二次独立cold、同映像Saved20／narrow144／select60003、主线算子、共享Owner和官方严格比较仍分别验收。产品source-lock中的null是创建时状态，后续结果由独立原件追加。

默认800函数／15单元与完整合同0／2590、0／688、0／17保持。原H与64866 UNKNOWN不重跑。原主线静态审计失败、ROOT运输mode断言失败和封存后两处V8元数据错误均保留，没有把检查器问题计作产品失败，也没有将其改写为原成功。

## 原件组织

`original-source/`保留实际来源与分区记录；`original-merge-audit/`保留完整冲突、Owner正文、全路由清单及原46文件档案；`own-cold/`保留冷构建源、完整原报告、原SDK和20份载体；`root/`保留独立源码复现与132产物复核。原绝对路径标识各次实际环境，历史物理记录不伪装为新恢复路径的inode。

## 既有CI触发范围

76份既有workflow与当前完整Git树逐项同一，复用原完整YAML解析后的精确push规则核对本批93路径。combined2044-native、native-extensions和transpose2026-native三个既有入口会按原规则运行；本批没有修改任何既有workflow或触发条件。这些运行使用新的提交身份，其结果与2352自身有限数值验收分别记录。
