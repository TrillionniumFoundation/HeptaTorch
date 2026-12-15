# 30 场景官方参考的实际结果

[运行49445420012](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49445420012)，job152205205013，attempt1，head aab486d790bab6ac3b0c4edc97c97c36b1b9e6c8，实际成功。完整原API、216,820字节日志与30条原检查点摘要保留。ROOT实际执行未改Python接收器，25,010字节结果逐字相同；原参考源码复核包和接收器全文身份均相符。

原运行报告30场景成功、536检查点、1,874快照、31,858字段、82次成功backward，错误为0。26项支持域输入和4项域外观察分别保留；Torch在域外成功不代表HIA必须接受。

## 实际语义发现

6个非空、不同view分支直接在leaf汇合的场景，在Half／BF16和三种leaf singleton布局下，首个与重建梯度Version均为0，重复后为1；梯度strides均为[4,4,2,2,1]。其他20个支持域场景首个／重建为1、重复为2。原有两项empty-fanin保留非规范leaf strides [4,17,2,0,1]。

这些真实参考值暴露2073候选“新梯度统一加1”和“root为空就跳过leaf布局复制”的源码差异。原生基线须保持原30计划、原17字段和原2073源码，实际对照后再修产品；没有把观察值改成候选预期。

## 接收范围

本项接收全部原API／日志和完整原30摘要。摘要只含其实际打印字段，不能补造成完整17字段记录。没有取回908,446,316字节artifact实体，没有声称在ROOT端重放每条原17字段物理记录。artifact16834114550的ZIP SHA256为5b4d0553e353e68b37bc2ecc316b3d9cd704dfec509755ed4a76025f0aef28b8。完整参考执行及全记录读取发生在原CI。

将terminal.json和reference.json放在同一输入目录，以receive-original-log.py的--inputs和--output参数可重现本项接收。result.json保留原输出。默认800／15、完整合同0／2590、0／688、0／17不变；参考成功不授予HIA原生资格。
