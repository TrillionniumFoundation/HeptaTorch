# ScalarType 当前安装路径独立审查

## 结论

对已冻结 INSTALL.py（52,279 B）、7,437 B 请求和8,356 B launch 的完整只读审查，未发现必须修改代码才能启动的接口阻断。19 个预加载文件到位、两个固定复制源可读且实际安装输出根仍不存在时，可以使用原 launch 运行原 INSTALL。

本审查没有访问 H，也没有执行安装器、绑定器、native、Torch、模型或合同准入。它不能替代真实安装报告。

## 完整验证

- 18 个本地 JSON wrapper 只提取 whole_utf8 的 UTF-8 原字节。原片段逐件 bytes/SHA-256/Git identity 均等于冻结清单。
- 两文档完整身份分别为4,061,222 B /0a4294b9df0807839eb87c068b0724ed1108a88f828f8a4d1d61efc17abf2317，以及4,270,011 B /7f09f8b3f54565914555de6f1603338f89174419e9a5816d6280be2b404f8d0b。
- 99+29=128 个完整载荷与安装器固定128行全部相等；没有额外或缺失路径。全部63个 Python 文件完成 AST 和 compile，未执行。
- 11份载荷完整正逆逐字重放通过；INSTALL自身3处完整正逆通过。原7个安装辅助函数正文逐字未变。
- launch 的 stdin逐字等请求全文；args固定为 -I -S -B 加输入根下 INSTALL.py，Python解释器、host、cwd及预算字段一致。
- BIND_CURRENT_PHASE 的8个模板行逐项绑定到这128个载荷；assets整文、完整current profile、两复制行和RUN_BIND_PHASE的factory行全部一致。
- 所有后续请求/launch仍为unbound。绑定器的native阶段生成5件，capture阶段5件，contract阶段7件，与runner完整输出数检查一致。

## 实际路径与预算

预加载根：
/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-install-controls-v1

安装输出根：
/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1

预加载目标是 INSTALL.py 与18个不带.json后缀的原片段。不要把本地wrapper全文作为目标片段。安装器必须自行创建输出根；reference-input不能在安装前提前创建该输出根。

原安装限制保持15 CPU /30 alarm /35 outer秒，256 MiB，Nice19。phase binder保持30 CPU /60 alarm /65 outer秒，512 MiB。后续native外层1800秒/4GiB，capture外层65秒/512MiB，完整contract外层2100秒/2GiB均未改变；源码中的完整contract内层1800秒边界仍由原控制执行。

两完整复制源是当前15,712,633 B runtime（8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395）与监督65实际16,773,120 B native（a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef）。这里只核其固定行和复制目标一致，未重新H读取它们。

## 绑定与原人口

native绑定要求真实 MATERIALIZATION_REPORT.json，整读99个assets和两个完整复制目标。capture绑定要求新的完整native报告及监督terminal/summary/双流，严格检查4608矩阵、2 live families、4961帧、9922 Owner端点、108重复语义、117协议边界、12帧边界、4拒绝，并要求原reference完整ZIP。contract绑定要求当前capture的五个完整角色、manifest和全部输入，随后只替换固定LOCKS/Q_LOCK与请求中的实际新证据身份。

原48 ScalarType、16,554 reference、1,697错误文本、两冷构建各70输入/64units/65进程、14limits、16MiB及完整8合同拒绝规模均保留在冻结控制与原文逆中；本轮未执行这些群体，也不将旧R53结果转给当前目标。

## 明确限制

这是原代码的静态可执行性结论。安装实际的磁盘耗时、峰值资源、当前文件存在性和完整读回必须由原预算下的真实安装决定。

原安装器与phase runner保持原7字段身份比较、普通路径检查和末读；本审查没有将它们描述为原32九字段、逐目录fd的读取机制。安装途中若失败可能留下create-only部分输出，应保留真实失败与目录状态，不能覆盖旧结果或直接将部分物化认作通过。

本审查只创建不可变Git审查对象；原项目文件、主分支和所有实际执行记录均未改。
