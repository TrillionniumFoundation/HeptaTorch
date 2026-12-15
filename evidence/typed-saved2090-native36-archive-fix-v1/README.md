# 原36集成的归档修复

原run49503631640／job152400091482步骤3–17（SOURCE、双38／120、官方36、native36、pure、完整比较与postcheck）均成功，但两归档调用误用--path而退出2，最终run为FAILURE且artifact为空。完整原API／日志分别见original-api.json和original-job.log；步骤成功不改写最终失败或补造缺失原件。

此次只替换同一workflow的两个完整归档块：用固定runner-temp／workspace的--root和逐条--include，完整保留原61／79项选择；两块显式shell:bash，避免默认capture写入自身尚未结束的回执。前置产品步骤、57输入锁、always与所有上传判据保持原字节。ROOT全正逆及四个现行源码绑定通过。

原11674字节检查器实际6c6ed3 exit0，在合成目录调用未经修改的真实归档工具：旧两调用均exit2，修后均exit0，97／91成员全部字节、mode、硬链接／符号链接及SHA检查通过，原选择文件不变。完整9212字节实际结果和所有原SDK保存。这只验证归档接口；未重新执行SOURCE、Torch或HIA产品，新普通push仍需自己的全流程及原件。默认800／15和完整合同0／2590、0／688、0／17保持。
