# Owned-SGD2090正式SOURCE父目录修复

[原run49504298857](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49504298857)／job152402366620通过完整127输入准入和受监督进程隔离检查，在SOURCE启动时失败。输出为`$RUNNER_TEMP/owned-sgd2090-native-ci/formal/source`，其父目录`formal`不存在，原source.py的`output.parent.resolve(strict=True)`抛出FileNotFoundError。双cold、原生、纯读取及官方参考均未执行。原[API](../owned-sgd2090-original-failure49504298857-v1/original-api.json)和[完整日志](../owned-sgd2090-original-failure49504298857-v1/original-job.log)保留。

本修复仅在原SOURCE调用前加入一行`mkdir "$RUNNER_TEMP/owned-sgd2090-native-ci/formal"`。使用独占创建，已有目录继续失败；原SOURCE路径准入不修改，不改资源、数值、Owner、Version或127输入检查。[完整修改审阅](whole-review.json)保留50801字节前像与50863字节后像，删除这一行精确恢复全部原workflow。原23步骤及所有其他YAML内容保持。

[6374字节检查器](check-parent.py)实际8774e2 exit0，38个原／新shell语法检查通过；直接提取原SOURCE准入表达式并验证缺父目录时失败、精确mkdir后通过且SOURCE输出仍未创建、再次mkdir被拒绝。完整[1814字节结果](actual-result.json)保留。执行摘要是观察到的工具结果投影，未冒充另存的原始工具响应文件。[ROOT复核](root-review.json)独立验证完整正逆，重新读取完整新workflow／检查器／结果／输入，将原workflow、source.py和verify_ci.py绑定当前树。

原verify_ci.py把126个固定输入与实际读出的workflow正文合成127输入；本修改不改变任何固定源。尚未发布的270入口已有相应精确mkdir，未因此改动。新普通push将产生自己的CI；原失败不重写，283个历史公开state Version差异继续开放，默认800／15及完整合同0／2590、0／688、0／17保持。
