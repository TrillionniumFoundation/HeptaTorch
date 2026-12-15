# 原2073 pair身份接口修复与原失败保留

原正式运行 [49457128471](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49457128471) 使用提交 `14b2efc1df80a4c3ae3e012ac1c9a9d8173de3a2`。原SOURCE、两次冷构建和30场景官方参考已执行成功；binding失败，native及replay未执行。日志和原API完整保留。该失败不能计为数值失败或通过。

## 具体修复

原 `pair.py` 的 `pair["native"]` 是仅含 `bytes`、`sha256` 的严格字典。消费者错误地将它与额外含 `git_blob_sha1` 的ELF字典作整体相等比较。现在比较原有两字段投影，并另外完整稳定读取实际ELF，独立核对字节数、SHA-256和Git blob身份。多出来的pair字段依然拒绝。

仅修改 `ci.py` 中的 `original_pair`、source-lock中该文件身份，以及workflow的两个引导身份。其余17个CI函数、原pair读取器、26份gate和30场景计划保持原样。没有改变数值、Owner、拒绝、释放或全17字段条件。

## 独立复算

ROOT在原完整398502字节pair报告和实际7974912字节ELF上执行原 `verify_baseline_pair_fix.py`，真实exit 0。原断言真实拒绝，新断言通过；完整ELF为 `d6d59384428b26864395ffec4bc3fb6c4ceaaf33277b4b76b150b3597580e1eb`。ROOT新生成的2260字节结果与交付原结果逐字一致。此检查运行的是身份尾部的原AST及原稳定读取函数；不冒称重跑整个pair读取器或native。

```sh
python3 -I -S -B verify_baseline_pair_fix.py review.json ORIGINAL_FULL_COLD_ROOT NEW_RESULT_JSON
```

`master.json`、`review.json`、原生成器、检查器、结果、原SDK、完整pair、原终态API及原日志均保留。后继CI由这次提交触发，其结果单独收取。

## 仍未闭合

原180处Version／stride差异继续保持失败，2075候选另行验证。原紧凑包已实际下载1944789字节，但其内联检查器拒绝8个监督器node符号链接元数据，因此该运输检查仍失败；单独的严格元数据修复随后提交。未在本修复中跟随或创建这些链接。

默认800函数／15单元不迁移，完整合同仍为0／2590、0／688、0／17。
