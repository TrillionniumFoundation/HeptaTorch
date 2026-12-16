import hashlib,json,runpy,shutil
from pathlib import Path
B=Path("/data/heptatorch-26f138-recovery/native_gap")
old=B/"chain-layout2436-candidate01"
proof=json.loads("{\"audit_recorded\":true,\"job_id\":\"1a27e75121f-10ced-20d8a\",\"stderr\":{\"bytes_hex\":\"\",\"eof\":true,\"next_offset\":0,\"offset\":0,\"size\":0,\"text\":\"\"},\"stdout\":{\"bytes_hex\":\"7b227061746873223a207b222f646174612f6865707461746f7263682d3236663133382d7265636f766572792f6e61746976655f6761702f636861696e2d6c61796f7574323433362d63616e64696461746530312f66726f7a656e2d736f757263652e6a736f6e223a2066616c73652c20222f646174612f6865707461746f7263682d3236663133382d7265636f766572792f6e61746976655f6761702f636861696e2d6c61796f7574323433362d63616e64696461746530312f6275696c642d7375706572766973696f6e2d7631223a2066616c73652c20222f646174612f6865707461746f7263682d3236663133382d7265636f766572792f6e61746976655f6761702f636861696e2d6c61796f7574323433362d63616e64696461746530312f7061697265642d7631223a2066616c73652c20222f686f6d652f7169616e2d71692f2e6c6f63616c2f73746174652f68657074612d72756e74696d652d6d61632d776f726b65722f6a6f62732f31613237653732393530352d31306365642d3230643637223a2066616c73657d2c2022756e697473223a205b7b226d6f6465223a205b5d2c202265786974223a20302c20227374646f7574223a2022457865634d61696e5374617475733d305c6e4c6f616453746174653d6e6f742d666f756e645c6e41637469766553746174653d696e6163746976655c6e53756253746174653d646561645c6e222c2022737464657272223a2022227d2c207b226d6f6465223a205b222d2d75736572225d2c202265786974223a20302c20227374646f7574223a2022457865634d61696e5374617475733d305c6e4c6f616453746174653d6e6f742d666f756e645c6e41637469766553746174653d696e6163746976655c6e53756253746174653d646561645c6e222c2022737464657272223a2022227d5d7d0a\",\"eof\":true,\"next_offset\":679,\"offset\":0,\"size\":679,\"text\":\"{\\\"paths\\\": {\\\"/data/heptatorch-26f138-recovery/native_gap/chain-layout2436-candidate01/frozen-source.json\\\": false, \\\"/data/heptatorch-26f138-recovery/native_gap/chain-layout2436-candidate01/build-supervision-v1\\\": false, \\\"/data/heptatorch-26f138-recovery/native_gap/chain-layout2436-candidate01/paired-v1\\\": false, \\\"/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a27e729505-10ced-20d67\\\": false}, \\\"units\\\": [{\\\"mode\\\": [], \\\"exit\\\": 0, \\\"stdout\\\": \\\"ExecMainStatus=0\\\\nLoadState=not-found\\\\nActiveState=inactive\\\\nSubState=dead\\\\n\\\", \\\"stderr\\\": \\\"\\\"}, {\\\"mode\\\": [\\\"--user\\\"], \\\"exit\\\": 0, \\\"stdout\\\": \\\"ExecMainStatus=0\\\\nLoadState=not-found\\\\nActiveState=inactive\\\\nSubState=dead\\\\n\\\", \\\"stderr\\\": \\\"\\\"}]}\\n\"}}")
facts=json.loads(proof["stdout"]["text"])
assert all(v is False for v in facts["paths"].values())
assert all(v["exit"]==0 and "LoadState=not-found" in v["stdout"] for v in facts["units"])
# Atomic retirement fence: the original script must mkdir this directory before Popen.
fence=old/"build-supervision-v1"
fence.mkdir(exist_ok=False)
receipt=dict(status="RETIRED_UNCONFIRMED_INITIAL2436_LAUNCH_BEFORE_COMPILATION",
 original_job="1a27e729505-10ced-20d67",original_outcome="launch_unknown",
 original_script_sha256="5269183ba3fc2bcda357923480509756a7129be96a77b125d31f77b6e752d3f2",
 probe=proof,guard="original script O.mkdir(exist_ok=False) precedes any native subprocess",
 original_terminal_status_not_claimed=True)
(fence/"FENCE.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
D=B/"chain-layout2436-candidate02";D.mkdir(exist_ok=False)
shutil.copytree(old/"source",D/"source",ignore=shutil.ignore_patterns(".hepta-*","__pycache__"))
G=D/"source/tools/current_runtime/rankn_strided_chained_layout_v1"
payload=json.loads((B/"chain-layout2436-final-files-v1.json").read_bytes())
for name,text in payload.items():
 p=G/name
 if p.exists():
  assert p.read_text()==text,"only exact previously prepared reader/doc may exist"
  p.unlink()
predecessor=dict(status="FROZEN_NEW_CANDIDATE_AFTER_ATOMIC_OLD_LAUNCH_FENCE",
 exact_old_source_parent=str(old),fence=receipt,preparation=json.loads((old/"preparation.json").read_bytes()))
(D/"source-predecessor.json").write_text(json.dumps(predecessor,sort_keys=True,indent=2)+"\n")
raw=(B/"freeze_and_build_chain_layout2436_candidate01.py").read_bytes()
assert hashlib.sha256(raw).hexdigest()==receipt["original_script_sha256"]
assert raw.count(b'chain-layout2436-candidate01')==1
new=raw.replace(b'chain-layout2436-candidate01',b'chain-layout2436-candidate02')
inverse=new.replace(b'chain-layout2436-candidate02',b'chain-layout2436-candidate01')
assert inverse==raw
p=B/"freeze_and_build_chain_layout2436_candidate02.py"
with p.open("xb") as stream:stream.write(new)
print(json.dumps(dict(status="ATOMIC_INITIAL_LAUNCH_FENCE_CREATED",new_candidate=str(D),
 exact_script_inverse=True,producer_sha256=hashlib.sha256(new).hexdigest())),flush=True)
runpy.run_path(str(p),run_name="__main__")
