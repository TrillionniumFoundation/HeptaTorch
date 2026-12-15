# main2296 Saved60001：正式SOURCE与独立双42对象CI

本次接入完整2296候选的正式源码检查及两次新冷构建入口。**本提交前的新双cold、pair、
ELF、native20及官方比较仍未执行。** 已有自身cold和旧2136映像资格不转移到新入口。

## 源码和实际检查

| 项目 | 本次实际结果 |
| --- | --- |
| 固定HIA | 7169339字节；2296函数／24620块／99869指令 |
| 相对main2275 | 2271完整体不变；四替换／21新增；全部2275 typed ABI保留 |
| 声明检查 | 2274整行声明不变；saved_release参数名与entry仅一项精确重绑 |
| 原SOURCE | 49输入／48生成／51输出；42分区全部原parser实际通过 |
| 独立checker | 53完整输入／16 AST／8 shell；实际exit0，32282字节结果完全相同 |
| ROOT完整恢复 | 29原片解出147原正文61158912字节；原5062字节assembler实际0 |
| 当前分支绑定 | 53输入30323966字节；11项明确拟新增运行源，42既有源匹配 |

[master](master.json)、[完整review](complete-review.json)、[原SOURCE报告](original-source-report.json)
及[独立peer](peer-review.json)保留实际来源。[ROOT统一审阅](root-review.json)绑定13生产叶、
三控制器完整逆像、原14377字节检查器和所有原失败。

原SOURCE先因saved_release完整声明字符变化被拒绝。修正限定为原参数名v0/v1→s/handle及
entry b0→start；参数／结果类型和效果不变，其他2274声明仍逐字检查。
[完整原失败](original-source-failure.json)与[精确修正](exact-declaration-fix.json)均保存。
当前scratch assembler/checker曾比Git正文多末尾LF，独立执行使用其完整精确Git正文，未冒充原件。

## 正式构建要求

两个标准image16文件在当前分支原先缺失，本次加入固定main的完整原文件。
原编译器729088字节／b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f；
独立链接器450560字节／63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68。
16MiB应用、32MiB输入、8MiB栈、16参数和3结果均有明确边界，旧8MiB路径保持。

正式新运行必须先取得自身SOURCE，再两次各执行42新对象＋link，共86进程；
每次读取93 cold输入、50 portable输入、7生成项及全132产物。原artifacts42读取器逐字不变。
pair重新绑定SOURCE物理清单并完整核两次原件及进程；未来计划数量不会先记为PASS。
[生产说明](../../tools/ci/typed_saved_adleaf60001_main2296_cold_v1/README.md)与
[工作流](../../.github/workflows/typed-saved-adleaf60001-main2296-source-cold.yml)给出实际命令。

## 完整恢复和触发

complete-carriers包含29原片与index；以assemble-complete.py的--parts指向该目录，
--output使用不存在的新目录，即可恢复所有147正文。原物理时间等历史报告保持字面字节，
新文件身份不替代历史身份。[ROOT实际恢复](root-assembly-result.json)及原SDK另行保存。

当前74个workflow及新入口均已实际解析。两项image16标准依赖会自然触发既有
combined2044-native、native-extensions、transpose2026-native；同时触发新正式入口。
未修改已有workflow规则。[完整路径核验](root-trigger-review.json)保存全部原YAML判定。
旧H UNKNOWN、64866 UNKNOWN和public283失败不重放；2296旧stdout20 PASS／outer137
仍不构成完整资格。共同2303及其测试另有独立身份。

默认800／15、完整原生0／2590、导数0／688和系统0／17保持。
