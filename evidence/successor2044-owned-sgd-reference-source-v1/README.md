# Owned SGD 独立参考：原24项与五组完整长序列

本次接入19份执行源码。它使用固定官方Torch，采集原24项观察及另外五组原序列，步数为64、64、64、64、32，共288步，种子为2731、2731、2731、2731、8237。原300／730秒参考预算不变。参考和未来native各自产生记录；本目录不声明native通过。

原24项数值函数30080字节完整不变。十个实际Torch观察辅助函数逐函数原文不变；两个入口文件只有完整可逆的命名空间分离。两个真实参考执行组保留sys.orig_argv、监督器、真实解释器实体、原十一项来源条件、12567官方成员前后清单和完整观察正文。其余16个未来native配方与五组长序列正在独立接入，原283处公开优化器state Version差异继续OPEN。

## ROOT发布前实际核验

在独立重建的30文件快照上运行原 `verify_ci.py --phase before`，真实exit 0：30个输入、20份Python AST、十个原函数和两个全文正逆通过。十一份旧依赖逐一绑定当前Git树。追加紧凑包后的完整YAML、原11步及全部10份shell语法复算通过；只追加三步，最终14步。没有在这次本地检查中执行Torch或native。

`root-before.json`、`root-whole30-source.json`、`root-workflow-static.json`、`root-review.json`保留原结果和SDK。原完整review包含全部执行源码、十一份父来源、生成器、完整安装段正逆和先前未完成native草稿；其内容可独立提取复算。先前单LF复制差异和本地检查器continuation断言错误均留存，没有改变执行条件。

## 两份实际证据包

[工作流](../../.github/workflows/successor2044-owned-sgd-reference.yml)继续要求原完整大包；另外追加只省去wheel与安装目录正文的小包。额外包保留两个reference目录全部内容，包括两组原观察、所有288步、四份实际Python副本、监督流及收据、完整安装前后成员清单、来源和安装报告。它不改变任何原验收条件，实际大小和运行结论由新CI确定。

[精确触发器核验](../owned-sgd-reference-workflow-trigger-inputs-v1/README.md)验证旧工作流不读取这一独立参考目录。新提交首次触发工作流后，真实结果继续单独收取。

## 复算入口

在完整仓库中使用CPython3.12，输出指定为仓库外、尚不存在的规范路径：

```sh
python3.12 -I -S -B tools/ci/successor2044_owned_sgd_reference_v1/verify_ci.py \
  --repository "$PWD" --root /tmp/owned-sgd-independent-before \
  --expected-contract-sha256 464e2c26a042cda336177c83a15ac4a03c03b5c535331f63cef04a494194fe90 \
  --expected-self-sha256 b10ce3faea97f52a85c2298d449fba805968b4ed088bfc16e4e0412f648a970b \
  --phase before
```

默认800／15以及完整合同0／2590、0／688、0／17均未改变。
