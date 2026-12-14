# 独立217官方参考：原四例与独立十二例布局边界

本批提供可执行的[独立参考工作流](../../.github/workflows/typed-autograd217-reference.yml)，先获取真实PyTorch自动梯度语义，为下一份HIA修复提供依据。六件新源码共64,519字节；原九件参考和原四例不变。

## 固定执行范围

原四例来自Half/BF16和两种释放顺序，完整比较计划仍为98检查点、466快照和7,922字段。新增十二例是Half/BF16 × 规范／零／正单例步长 × 非空／空视图；独立计划位于[fixed-layout-boundary-plan.json](../../tools/ci/typed_autograd217_reference_v1/fixed-layout-boundary-plan.json)。它保留实际首次反向、重复累加、持有旧梯度、清空后重建和最终释放的完整17字段、Tensor／Storage身份、调用结果、异常及部分时间线。

所有Version与布局来自真实观察，不进行数值修正，也不推断内部detach／clone分支。原四例发生错误时仍保存全部结果，summary明确失败；十二例的CAPTURE状态只说明采集是否完整。

## 来源与进程

两collector都使用原完整私有Python／官方Torch安装、同一strict-oracle.lock，以及原900秒进程监督；每侧核对完整12,567个安装成员。原始wheel、安装报告、完整私有安装和全部进程原件均进入完整归档。工作流使用固定actions和一次上传重试，末尾要求真实正向artifact ID与64位digest。

本次新路径不会触发旧2026或2044工作流，也不编译或执行HIA。原2026的实际比较失败按原run49397953010保留，原差异原因待报告。

## 审阅材料

- [source-manifest.json](source-manifest.json)：六件实际Git原体、精确字节数和SHA256，以及原四例与新十二例的明确边界。
- [complete-source-review.json](complete-source-review.json)：六份全文、原九份全文、十份依赖、两完整父workflow、20处workflow整逆及三处collector整逆；包含两份独立peer和此前ROOT探针审阅。
- [static-verifier.js](static-verifier.js)：实际执行的完整V8源码核验器。
- [root-static-result.json](root-static-result.json)：ROOT再次实际执行所得完整结果，与审阅包内结果逐字相等。
- [root-review.json](root-review.json)：ROOT整份源码审阅、独立旧源码相等核对、已有CI原观察与资格边界。

## 当前结果

完整静态源码与逆像核验通过；本地执行器离线，尚未执行新Python AST、Torch或新CI。工作流的首个源码门会在安装与Torch导入之前核对14个输入并实际解析12个Python模块。新参考结果仍为空，不把静态通过记为运行成功。

默认应用保持800函数／15单元，完整声明0／2590、导数0／688、系统0／17。
