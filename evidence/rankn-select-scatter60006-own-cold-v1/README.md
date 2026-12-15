# select_scatter60006 自身43单元冷构建

固定2387候选已实际编译43个新对象并完成一次链接。44个原工具过程均exit0，新ELF为9043968字节，SHA256为026dab0c3b9a5a09e70b05ca9f990bade63a9fef5c288ed9df2acaa9c569a911。原16参数、16MiB映像及32MiB链接输入上限保持。

[主清单](master.json)固定完整输入与原件；原唯一exec会话19113的[FIRST](original-FIRST.json)和[终态](original-terminal.json)均保留，终态exit0。外层原监督器972字节stdout／0stderr、双EOF，未发生forced cleanup。该次调用执行编译器和linker，没有执行生成的张量程序或Torch。

## 完整原始档案

16份[文本载体](sealed-cold-v1/carriers/)共同编码完整6260556字节XZ；全部290文件／98350344字节，包括完整135构建产物、原工具二进制、源输入副本和全部过程记录。ROOT从实际Git全文读取每片、核每片及整档大小／SHA／Git，并重新读取全290成员、模式及原物理身份；再次调用原135产物reader得到与原报告相同的完整绑定。

[ROOT实际结果](root-result.json)、[ROOT只读检查器](root-checker.py)、[原过程回执](root-process.original.json)及[审阅](root-review.json)保留全部核验。原物理身份字段采用原整数文本，不以新恢复目录的inode或纳秒时间替换。该检查器在原执行根上验证活原件；恢复到新根的副本需要自己的SOURCE／cold准入。

[cold-v1完整来源逆像](cold-v1/whole-inverse.json)保留两个完整父体。ROOT逐项复现build的26组27处替换、reader的4组6处替换，并完整恢复原父源码。SOURCE20输入与50输出、cold17输入、43单元和135产物各按真实结构绑定。新增的五份固定支持源按原字节补齐至生产包repository/。

原工具传输见[original-tools.json](original-tools.json)。完整8859218字节原SDK由三个实际文本片重组成原始字节；两次直接整blob GET的Transport closed错误保留，不声称整GET成功。首次atime比较和逆像计数假设失败均保留，未修改产品判定来绕过。

## 继续执行

本批通过的是自身冷构建。CPU F32规范满storage base的公共finite、pure及独立官方对照继续；scalar／empty／zero-stride／shared source和精确形状错误需要实际运行结果。其他dtype和一般base布局仍需实现。Version0／is_viewfalse是当前候选行为，尚未获得官方对照结论。

完整源码入口见[select_scatter60006](../../tools/current_runtime/rankn_select_scatter60006_v1/README.md)。默认800／15与完整合同0／2590、0／688、0／17保持。
