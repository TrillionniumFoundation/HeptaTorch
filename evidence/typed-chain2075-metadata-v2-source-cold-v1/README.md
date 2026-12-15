# 2075 V2 正式源码和双冷构建入口

本批将已经完整核验的 11 个执行叶接入独立工作流。HIA源码为6515895字节，SHA256 `fc6fbb572ec66b837271e9db32a145eb4b8a0d01a8c3f3f5003257eec2b1b3ba`，2075函数、22686块、89067指令、38单元。完整源码和两段逆像沿原2073→首2075→最终V2保留。

`master.json`是原不可变交付清单；`carrier/`的12个分片和`carrier-manifest.json`完整恢复60个文本成员，包含所有来源、11个发布正文、六个模块逆像、全部原SOURCE结果和原失败。使用`assemble_formal2075.py carrier-manifest.json carrier NEW_OUTPUT`恢复；完整review是包内成员，不是已创建的独立Git对象。

`root-source/`保存ROOT独立重建后实际SOURCE检查、完整报告、过程流及原SDK。后续严格`python3.12 -I -S -B`两次冷构建与原pair曾实际exit0：每次38个对象，总78个编译／链接过程、120个完整产物相同，ELF为7983104字节／`173abeed1b0c2c97000d6f321f35ce1082eccf298861fd9f0e7bc1c6b1e2e803`。`root-strict-cold-original-sdk.json`保留成功和原先缺父目录／非严格argv失败。环境重连随后清空该临时目录，严格pair的377846字节完整正文和该轮产物未成功封存；此处明确记录缺口，不把摘要替代完整原件。

工作流从固定原工具链独立SOURCE和两次cold，不运行候选或PyTorch，不预填ELF身份，也不授予运行语义资格。所有原过程监督、内存、编译及来源门保持。当前完整17字段对照另见`../typed-chain2075-v2-full17-forward-layout-v1/README.md`：119处前向布局差异仍失败。默认800函数／15单元与完整合同计数不变。
