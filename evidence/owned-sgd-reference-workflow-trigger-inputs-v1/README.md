# 独立owned-SGD参考目录的精确触发器排除

只在三个旧工作流的paths末尾追加 `!tests/successor2044_owned_sgd_reference_v1/**`。原有七个精确排除保持，手动入口、全部权限／作业／资源／执行步骤及归档正文逐字不变。旧工作流本身的self触发仍然保留。

原输入是[完整188份Git记录](../cat4-workflow-trigger-inputs-v1/original-inputs.json)，Git blob `98e47244a2839cfccf4744e9811dc847068f1a44`。ROOT对507份pipeline输入、49份Python、419份继承清单、45个projector、1060条完整依赖路径及115个归档选择重算。八个排除目录均不改变旧依赖的路由，旧version-layout cold工作流仍保持原样。

`patch.json`保留原188输入对应旧正文、八项精确排除后的全文和当前七项→八项差异；`checker-whole-inverse.json`保留原检查器四处可逆修改。原检查器全部其余逻辑保持，ROOT实际V8结果为PASS_EIGHT_MINIMAL_PATH_EXCLUSIONS_COLD_RETAINED。这里不声明执行过新的GitHub工作流或产品。
