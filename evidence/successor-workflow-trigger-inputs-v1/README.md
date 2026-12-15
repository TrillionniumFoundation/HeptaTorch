# 独立后继目录的精确旧CI触发范围

在批次190三个精确排除项基础上，仅向transpose2026-native、combined2044-native及native-extensions的原push／PR路径列表追加两个独立目录：`tools/current_runtime/typed_view_chain218_v1/**`和`tests/successor2044_inherited_v1/**`。原正向／负向优先级、分支、手动触发、权限、资源、执行体、比较器和归档步骤全部不变。工作流自身仍会触发自己的运行。

ROOT重新以[原188份完整Git输入](../legacy-workflow-trigger-inputs-v1/original-inputs.json)检查固定507输入／49Python模块、419继承输入／45projector，共1,060路径；全部旧依赖路由不变。115条归档选择也逐一检查，均不读取新增排除目录。原caller2044-version-layout-cold工作流完整保留，因为它确实归档整个version_layout目录。

[完整工作流正逆及当前190→194两行增量](whole-workflow-inverses.json)、[只读检查器](verify-trigger-patch.js)和[实际V8结果](static-result.json)完整提供。新检查器只把原明确排除集合由三项扩为五项并同步结果标签，全部来源、路由、归档与正逆条件保留；实际耗时3,811 ms。完整输入和原哈希助手均在批次190的[审阅包](../legacy-workflow-trigger-inputs-v1/complete-review.json)。这不声称新的YAML执行或旧CI数值成功。

新的原270独立工作流使用自己的47个精确输入。2073源码的正式SOURCE和38对象／120产物双冷构建正独立接入，不能依赖这些旧工作流代验。
