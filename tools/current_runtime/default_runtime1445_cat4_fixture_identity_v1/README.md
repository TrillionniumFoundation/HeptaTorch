# 当前 1445 候选的 cat4 独立回读器

本模块修复已准备的当前候选中一处过期 fixture 绑定。`qualify.py` 只把 `tests/current_runtime_fixtures.py` 的完整 SHA-256 从 `a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b` 更新为 `b0a405337105c5d2cae38ed225f4b5ed07ce7deb0f260715bb855ca15c0ac94c`。两个完整 fixture 文件仅有 `LEGACY_PROOF_SHA` 的固定身份差异；完整源码逆回见证据目录。

该回读器接收已经执行并保存的四例记录，重新验证原报文、数值字节、全部 Owner 数据、源码身份和输入清单。原 25,264 字节回读器中的所有检查保留。它本身不会执行 HIA、编译器或 Torch。

```bash
python3.12 -I -S -B tools/current_runtime/default_runtime1445_cat4_fixture_identity_v1/qualify.py \
  --repository /path/to/prepared-current1445-candidate \
  --build-directory /path/to/exact-current1445-cold-build \
  --expected-build-sha256 1e162e9670cac5e1fd228959e5483ae89d49f693f432892602bdc7d2b8b28f78 \
  --result-directory /path/to/retained-original-cat4 \
  --output /path/to/new-independent-readback/report.json
```

输出路径必须全新。传入的源码、构建和原始记录仍须通过原有完整检查。该文件是供候选整合使用的已验证回读模块；默认800应用与原35组失败记录保持其原身份。
