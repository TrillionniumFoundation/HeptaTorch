# Saved AD叶60001：同次20例正式执行入口

本批提交11份生产文件，把已保留的20例 native、pure、官方 AD 叶参考和完整比较接到自己的正式 SOURCE、两次独立39对象构建及123产物比较之后。这里只发布已检查的执行入口；该新入口的实际 SOURCE、cold、ELF、native20、pure20、官方20和最终比较仍等待自己的 CI。

## 已实际完成的源码检查

- 原完整源码 census 对79份输入、44,606,679字节逐份读取，前后报告完全一致。原 checker ca4427 退出0，实际检查39个 Python AST、19个 shell，生成全部31份 UNBOUND 源并实际拒绝两条未绑定执行路径。
- ROOT 独立执行完整 V8 源变换，复现全部31份生成文件的字节数、SHA-256和 Git blob；11份完整父模块／workflow逆变换和7份局部模块逆变换通过，81条精确触发路径一致。
- ROOT 将119份原／新输入、45,636,706字节绑定到父提交7185cd9的完整 Git 树，其中11份为这次提交的新源。原24份 native、3份 pure、9份官方源和原 formal/pair helper 都保持完整身份。
- 独立审阅检查同一11个入口和所有生成绑定。原审阅中第一次错误、原 SOURCE 路径失败、前三版 checker 与最终修正均按原内容保留。

这些检查不执行产品、Torch 或编译器。原实际 Python 检查已在执行环境重置前完成；本次 ROOT V8 检查没有被记作新的 Python AST 或 native 运行。

## 运行顺序和检查范围

新工作流依次执行原47输入／49输出的正式 SOURCE、两套独立39对象与链接、123完整产物比较、真实同次 ELF 绑定，再执行20例 native、原 pure reader、固定官方参考和严格比较。ELF 绑定未完成时，准入器拒绝运行。

所有20个原配方、1320帧、4220份完整 Owner、620个控制、670检查点、2670×17快照字段、5165条有向四字段关系、70次 backward／70次 grad、梯度绑定及公开梯度观测保持原判定。身份关系在各自运行时内比较；不比较两个运行时的裸地址数字。原 Python 弱引用与真实 SavedVariable 异常仍作为原观察读取。

最初草稿的比较器文件名与实际生成 basename 不一致，已改为 compare_saved_adleaf20.py。另把一个空描述字段 full16_numerical_result 改为 full20_numerical_result，并更新相应固定身份；未修改数值、Owner、Version、释放或比较函数。

## 原 SOURCE／cold CI 的独立状态

父批次240的原运行49537591176／job152517906299／attempt1／head210540d4已实际完成并报告SUCCESS。完整原API和作业日志在 formal-parent-original-API-log.json 中；两次39对象构建、SOURCE和123产物比较各步骤均成功。其41,282,193字节上传ZIP仍由独立回收路径检查完整正文，原日志省略的两张物理映射不能由摘要补齐。

这个已完成的父运行不替代本入口的新同次运行。已有60001与原官方20记录的0差异结果也不转移为新入口的结果。

## 文件与复核

source-master.json 和 complete-original-review.json 保存源身份、原检查过程、全部原失败及完整输入；validation/ 保存原生成器、四版 checker、前后 census、完整模块逆像及实际结果。ROOT 的 root-v8-checker.js 与 root-v8-result.json 给出独立源变换及全部31份期望身份，root-proof.json 给出119份当前路径绑定。checker 的输入由本目录完整逆像／生成结果／实际检查结果、11份生产文件及批次242 original-inputs.json 组成；hash helper 只计算完整 UTF-8、SHA-256和 Git blob 身份。

peer-master.json 和 peer-review.json 是独立源码审阅。它没有新执行 Python、native 或 Torch，未声称独立重读运行时79份物理输入。

默认验收范围仍为800函数／15单元，完整原生、导数和系统合同仍为0/2590、0/688、0/17。固定fa1119的编号登记不授予后来 main 的兼容性，主线整合另行推进。原H和64866未知会话未重跑或取消。
