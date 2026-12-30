# 原 b7c2 245 文件迁移与当前 c8fd / a49 原 276 项运行准备

状态：**PREPARED ONLY**。本账本准备了运输、迁移、实际结果绑定和原完整 276 项执行的全部控制。此 agent 没有启动任何 H 进程，没有 H 写入，没有移动 main。原 b7c2 恢复已由 root 另外实际完成；本账本包含完整原始恢复证据，不把恢复视为 276 通过。

## 固定目标与已核实原始证据

- 原恢复作业 1a2c41374e5-49c7-1afbf：succeeded / exit0 / no timeout / complete durable；双 EOF，stdout 549 字节，stderr 0。
- 完整恢复 proof：462105 字节 / 40ed9570fa48ebf1b9b31657b74b644044d9c28fc967b2d87a2d811c8f530277。已通过8个固定版本的 H 二进制片段完整读回；原70输入、64单元、65终态和14限制与完整原107522字节 build.json 逐值、无整数精度损失地核对。
- 完整归档：7316948 字节 / 0e529b17dadfc100c60bd91c21ded7212f4670366e2b5e2336feeaa23d0fcc99。245 成员，共92468349未压缩字节。已核对归档完整 H fileinfo 和 proof 中全部245成员；归档全字节运输与目标全读回仍需实际执行。
- baseline：原23205字节 6ca4eb49… composition，原16764928字节 b7c2cf46… native，原107522字节 055a1dc8… build。
- current：22939字节 c8fd9ba1… composition，16773120字节 a49e2c93… native，选择原 cold-v4 的109077字节 c958e7c2… build。
- 当前 SOURCE v5 已实际通过全部原64／14／4470与全部模型人口，直接绑定 fa5a51d558e57acee87cd66782ec01a409bc07f0 HANDOFF 和589d2942eb53f171bfbc129b01a0b92ab7fe479d FINAL_REPORT；它的 actual_cold / actual_native 仍为 null，本准备不把这些字段补成通过。

## 直接执行顺序

1. root 全读 MATERIALIZATION_LAUNCH.json，按原对象调用 h_process_start。stdin 为完整974264字节请求，低于1MiB；15 CPU秒、30秒alarm、35秒outer、256MiB。创建五个控制文件，同时完成新Python AST、全部23固定控制和8个当前端点核验，以及原 ci.py 的6步全端点正反变换。只有实际结果 PASS_COMPLETE_CONTROL_MATERIALIZATION_AST_INVERSE_AND_FIXED_INPUTS_ONLY 才继续。
2. 完整审阅后在 functions.exec 运行 TRANSPORT_ARCHIVE.js。它不启动 H 进程。先对 desktop 归档112片完整读回，逐片固定版本与SHA256；按固定 upload_id 和 absent 前置条件分片暂存、原子提交到 ai395；最后逐字比较完整目标归档和源归档，核对两端最终版本。每次最多2个只读请求，写入串行。所有尝试、成功响应和失败响应都保留；错误保留暂存，禁止覆盖或删除已提交目标。该步骤可在控制物化前或后执行。
3. root 全读 MIGRATION_LAUNCH.json 并原样启动。使用同一15/30/35/256MiB纯文件预算，手动安全提取全部245个普通文件，逐项全读核验，保留全部原始记录。额外只创建逐字相同的 SOURCE_INDEX.json 别名。先在私有stage执行完整原 V.build，再以 renameat2 RENAME_NOREPLACE 原子发布；发布后全读246个文件并再次执行完整原 V.build。失败保留诊断和stage，不发通过 handoff；禁止替换已有目录。
4. 把本次迁移的实际 job id 存入 functions store 键 r54-sgd276-migration-job-id，再运行 BIND_RUN_AFTER_MIGRATION.js。它要求实际作业 exit0、无超时、双EOF、无截断、持久输出和空stderr；从该作业完整stdout中取得 REPORT/HANDOFF，并完整读取实际 V.build 与245逆向证据。它只把 migration_actual 填进原 RUN_REQUEST，并把对应stdin填进原 RUN_LAUNCH；完整正反还原校验后逐 Git blob 全读回SHA1/SHA256，返回一个新的完整绑定账本。该脚本不启动276。
5. root 持有重进程窗口后，全读新账本的 RUN_LAUNCH.BOUND.json，原样调用 h_process_start。RUN_LAUNCH.UNBOUND.json 是不可直接使用的冻结模板，控制器会拒绝缺少实际迁移绑定的请求。

## 原人口、原预算和原失败保留

既有 qualify_current_c8fd.py 完整9669字节 / 88e70ff46067aa064a7a18ed347d79a15df5bcc6f17dfc8a0a379f67891850fe 本次不修改。原静态控制已经实际通过14步全逆和12个结构反例；实际报告18274字节 / a82f1ffb5e8df9121cf40593185dea6b86d6d99e10dcfe88fe26cef34e2b95c8，已核对ai395完整fileinfo。

六组顺序维持 baseline 两客户端各56、current 两客户端各56、current lifecycle 两客户端各26，共276个原native进程。baseline原失败完整保留；current命名112项和生命周期52项必须全部通过，全部276个用例和完整传输均由原 qualifier 重新读回。

新 supervisor 从原4729字节 ci.py 经6个完整、可逆、可核对的替换得到；原 C.child(qualify, output, 'qualify', 900) 保持完整。六组每组600秒、单个TensorSession120秒、原timeout清理10秒全部保留；没有新增CPU、AS、MemoryMax或外层timeout。启动前对两对source/native分别执行完整原 V.build，并全读原245成员、原23控制、当前SOURCE记录与当前原构建。结束后保留完整captures，执行原全部bound reread并检查输入文件身份未变化。

## 审核范围

READ_ONLY_STATIC_REVIEW.json 记录43项只读结构与绑定检查。两份JavaScript已进行语法解析。Python AST、物化、运输、迁移和276执行均未由本agent实际运行，不能把准备状态记为验收通过。新代码的Python AST及原始控制字节检查由第1步强制执行；真实运行的完整证据由后续实际作业产生。

COMPLETE245_MIGRATION_PATH_INVERSE.json 包含原始记录路径、desktop恢复路径、私有stage路径、ai395发布路径的全部245正反映射。RUN_SUPERVISOR_WHOLE_SOURCE_INVERSE.json 包含原ci.py与新supervisor完整端点及全部6步。实际绑定脚本另产生完整请求与launch正反端点。

本结果只覆盖原有限276 SGD对照实验的正确接线。它不替代当前machine/stack、原32、原3043，也不授予完整优化器契约、Half/BFloat/high-rank支持或“全PyTorch重写完成”。
