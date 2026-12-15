# F64原1124／1175独立未知后缀修正

这是独立后继工作流 `.github/workflows/f64-view2077-original1124-unknown-v2.yml` 的源代码提交，执行结果仍待自身运行。原49486911778的FAIL和[第65帧完整诊断](../f64-original-packet65-full-diagnosis-v1/README.md)保持。

## 最窄修复

原2077运行时中125已是conv_bias_forward命令，原F64负向用例却将其当作未知后缀，得到status7。新native仅把两个预期未知的125字面量改为源码路由核验过的999；严格预期status4、完整Owner回滚、全部数值／生命周期／资源条件保持。HIA源码、正式SOURCE与冷构建工具不改，不能借原失败的其它1174报告声明取得通过资格。

ROOT在发布前又找到两条归档`--include`仍指旧源码目录。修复仅改这两条无尾斜线的selector；其余14生产文件与上一未发布版本逐字一致。两条完整归档分别4和15条有序选择，原root标签与顺序保持，新源码包必须各选一次；旧错误选择实际被新checker拒绝exit1。

## 完整审阅与真实静态执行

[master.json](master.json)和[complete-review.json](complete-review.json)提供全部15生产叶、44完整原正文、完整生成器、正逆、原执行argv／时间／stdout／stderr／终态及早期失败。原assembler、prepare、未改原15531字节checker均实际0；最终17605字节严格checker也实际0，保留原结果全部字段并增加两组归档选择核验。新增checker首版误把bootstrap引用算作归档命令的exit1保持，最终仅收窄命令匹配。

ROOT独立核102个当前／提议输入30207721字节，含72原依赖、15原父文件和15新文件，实际逐字读取全部15 Git生产对象；13组完整正逆、9个原pair helper、86输入bootstrap、77stage映射、87触发路径和18步骤均核验。根checker与完整结果见[root-check.js](root-check.js)及[root-review.json](root-review.json)。

## 自身运行要求

普通push触发独立120分钟工作流。它须在本次工作流完成2077正式SOURCE、两次38新对象与链接（78工具进程）、120完整产物比较，随后执行独立官方1124例及全部1175 native session、原严格pure重放并保存完整和compact归档。

分母保持852接受／272几何错误、19协议控制（17拒绝和2既有Half/BF16视图支持）、44 Owner控制、3分配族、15观察字段／13原始metadata字段／84 words／8表。不把旧失败、其它运行或静态checker算作本次产品结果。默认800／15，完整合同0／2590、0／688、0／17保持。
