#!/usr/bin/env python3
"""Inactive own1524 admission: complete247 predecessor, exact dual reference60, separate own SOURCE/cold."""
import hashlib,importlib.util,itertools,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ADMISSION_BOUND=True
FUNCTIONS=1524
Q=B/"HeptaTorch/tools/current_runtime/tensor_unified_leaf_where1524_source_v2"
PREVIOUS_Q=B/"HeptaTorch/tools/current_runtime/tensor_where_unified1493_fixed48_qualification_v1"
PREVIOUS_CONTRACT="ef5c01a5689f39a2bdffc5674b12123798c7e5c8dcffbf18e60ae9a468b1de86"
PREVIOUS_ADMIT_SHA="eaffcf43fac7625682017b05b4d06020c8177c38f57eca179cc7200288645d1f"
D=B/"tensor-unified-leaf-where1524-draft-v1/native-build-v1"
S=B/"tensor-unified-leaf-where1524-draft-v1/source-v2"
REF=B/"where162-fixed48-reference-v1"
REF12=B/"where1512-conversion-layout-fixed12-reference-v1"
SOURCE="9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"
SOURCE_BYTES=4991576
SOURCE_CONTRACT="b69e1563464457ce0a11315ddeb8d177b2a06d2b9cc7272e8ae2c86ac90e39db"
COMPOSE="bb321e674d7cf189a12a51acadea80b48ff45c2d2c0668ef996cb737da29854c"
ACTUAL=json.loads('{"cold":{"authority_sha256":"4273647f5e5f823e6b0d81728fd7dd891ff43dc538428a4c2eebf1921da0688c","build_input_files":35,"build_sha256":"46968071e27ccd1bc2ea14b04f942da6c0bf9ac27537d91d8f9e9aa2f1c12bf7","controller_report_sha256":"ef888442e222a6a8fc6dae614bc128e3594aa25696ac4d21d44bf796ebd0d93f","controller_report_status":"PASS_OWN_UNIFIED1524_COLD_BUILD_ONLY","job_id":"1a2723d06bf-10ced-15a68","native_bytes":6365184,"native_sha256":"80373bc636675813532588a887155c891ffe7e8dcb58bf06261aa47df2f1f789","output_pages":1,"request":{"args":["-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-unified-leaf-where1524-own-cold-v1.py"],"cpu_quota_percent":100,"cwd":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","env":{},"executable":"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","host":"ai395","idempotency_key":"runtime-validation-unified-leaf-where1524-unique-own-cold-v1","memory_max_bytes":17179869184,"timeout_seconds":3600},"root_review_sha256":"2a87c2abd90ccc4ffe5f4cd97303e0b381145c4f50dad07e62f7680bc3292acb","stack_maximum_path_bytes":176480,"stack_required_bytes":180576,"stdout_bytes":895},"reference12":{"whole_installed_custody_root_sha256":"39418a9b951837c0992c80b20faf6d3d494966afad836882863d09ba1b8ccca2"},"source":{"authority_sha256":"f007ef5d8ffe484c1390cfad06a1ed70b26364eb3c0f509a9f0a673d608ed138","inventory_files":448,"inventory_sha256":"e85dd25ad03e69918c4bca00407502d997aa017300b0272a38498c0b26557356","job_id":"1a27206770b-10ced-1584f","output_bindings":{"aggregate.hepta":{"bytes":4991576,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/aggregate.hepta","sha256":"9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"},"function-identities.json":{"bytes":480146,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/function-identities.json","sha256":"5ade936923751b4fcd9813f9f7c93be5185b0f07351fdf7d66b1576e0ab0ff4a"},"input-inventory.json":{"bytes":126864,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/input-inventory.json","sha256":"e85dd25ad03e69918c4bca00407502d997aa017300b0272a38498c0b26557356"},"package-source-manifest.json":{"bytes":40139,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/package-source-manifest.json","sha256":"7602f70eb60b4f1dc67cd551a4cc56be59bd0a9e41c6f4c51ef4722dbbf2057c"},"parent0433.hepta":{"bytes":4886611,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/parent0433.hepta","sha256":"0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9"},"partition/manifest.json":{"bytes":5244,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/partition/manifest.json","sha256":"1ed6b7946eace9b79ee0aef20a6c6b51f03145444ff509a3e4a326fc68d5b007"},"partition/partition.json":{"bytes":8384,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/partition/partition.json","sha256":"df8bc908488ac2b31b7d9fc208d30a8755dde5c046821963fbf302cf4323398c"},"retained-source-controls.json":{"bytes":14425,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/retained-source-controls.json","sha256":"e9604c34239c94e4e85f196a2f0ca900456de8910a021fa69d4a0b51c62b35f0"},"source-build-contract.json":{"bytes":12026,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/source-build-contract.json","sha256":"a36d87540da289688f58b2fe763fb73b422ffe835af1295ce1435c95128cfd18"},"source-config.json":{"bytes":6373,"mode":384,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/source-config.json","sha256":"1f1c24b0c2814cb2ab9ffbf56bf1f8affc09883bd484274f344252eddf4db443"},"source-controls.json":{"bytes":1028526856,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/source-controls.json","sha256":"cadfff867d42a683c8c6a70dc10ed05ca154099b637af9e6ac8e008b37905176"},"source-proof.json":{"bytes":35233,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2/source-proof.json","sha256":"d97268823e11e7d458b921336a5e9a0e2c69efc582fb868fbd2844a085d1af8a"}},"output_pages":1,"proof_sha256":"d97268823e11e7d458b921336a5e9a0e2c69efc582fb868fbd2844a085d1af8a","report_sha256":"72593b7e201c8d24653efae18de61b09996f17b0f3c64ca44004119cd339a9f3","request":{"args":["-I","-S","-B","-c","#!/usr/bin/env python3\\n\\"\\"\\"Create-only unified1524 SOURCE with whole parent/branch inverses and fixed parser/partition; no compiler/Tensor/Torch.\\"\\"\\"\\nfrom pathlib import Path\\nimport ast,base64,hashlib,importlib.util,json,lzma,re,stat,sys,time,traceback\\nB=Path(\\"/home/qq/heptatorch-work/20261210-96be4b2d\\")\\nO=Path(\\"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2\\")\\nQ=Path(\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_unified_leaf_where1524_source_v2\\")\\nPAYLOAD=B/\\"continuation-inputs/unified-leaf-where1524-complete-source-payload-v2.json\\"\\nSOURCE_CONTRACT=\\"b69e1563464457ce0a11315ddeb8d177b2a06d2b9cc7272e8ae2c86ac90e39db\\"\\nBUILD_CONTRACT=\\"a36d87540da289688f58b2fe763fb73b422ffe835af1295ce1435c95128cfd18\\"\\nEXPECTED_COPIES=json.loads(r\'\'\'{\\"history/parent0433/origin/parent1493.hepta\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493.hepta\\",\\"bytes\\":4886611,\\"sha256\\":\\"69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c\\",\\"git_blob_sha1\\":\\"23c1ebc8c1d4649514ec20d148c461544781c081\\",\\"mode\\":420},\\"history/parent0433/origin/published-fixed1445.hepta\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/published-fixed1445.hepta\\",\\"bytes\\":4707552,\\"sha256\\":\\"73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278\\",\\"git_blob_sha1\\":\\"ccaaf3fc1077c27e5f3efc4a2b3b318a9b998c09\\",\\"mode\\":420},\\"history/parent0433/origin/parent1493-source-payload.json\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-payload.json\\",\\"bytes\\":5477797,\\"sha256\\":\\"e99f700bae445b9e1f835239ddf30d6ebfd03c1ea720475cb2c69aafb7b11c6c\\",\\"git_blob_sha1\\":\\"0e67a71563619b4f7f25ede60138374b72212f28\\",\\"mode\\":420},\\"history/parent0433/origin/parent1493-source-report.json\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-report.json\\",\\"bytes\\":29450,\\"sha256\\":\\"4ebd41014f8c4d4623ba749dccf2902f85832937dfa43d333d63a9931233e1d1\\",\\"git_blob_sha1\\":\\"cd97772d63b9185ed80378b898856166080543d4\\",\\"mode\\":420},\\"history/parent0433/origin/parent1493-source-contract.json\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-contract.json\\",\\"bytes\\":54275,\\"sha256\\":\\"f26d5d8663794fb842cb905235b62826f4a89766f3ed50fc4316e47ba75e1929\\",\\"git_blob_sha1\\":\\"5bc2d90c8f08ba78b35b4c561489ff2e2b70b04d\\",\\"mode\\":420},\\"history/parent0433/origin/parent1493-source-authority.json\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-authority.json\\",\\"bytes\\":83900,\\"sha256\\":\\"2df45582c571f9cddd08dfc8db8601841430a223170a2b156a5bbc720a2efa4b\\",\\"git_blob_sha1\\":\\"989569e8d00b886c307c7b1988ca92398edda57b\\",\\"mode\\":420},\\"history/parent0433/before/data_alias.hepta\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/before/data_alias.hepta\\",\\"bytes\\":981,\\"sha256\\":\\"e5df04cee4583a2d9d5344a83e472123efabfffd9c4d201351da22e26683bd0a\\",\\"git_blob_sha1\\":\\"487f2a903ef7b63172ba6d073674b05cc7fb5bcd\\",\\"mode\\":420},\\"history/parent0433/after/data_alias.hepta\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/after/data_alias.hepta\\",\\"bytes\\":981,\\"sha256\\":\\"baec9e87e08393d34871d5846faeb7d97776883aabc5db55ed5f03912dbd47ad\\",\\"git_blob_sha1\\":\\"dbc32dafbeaeda3e0f5d02f0580412f49a232753\\",\\"mode\\":420},\\"history/parent0433/ancestry.py\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/ancestry.py\\",\\"bytes\\":5933,\\"sha256\\":\\"83fe0fbd5d61dc5828a760acda6334e99476bc0099110df8b459005e91caf17b\\",\\"git_blob_sha1\\":\\"4e4915b674677bbe170d02c0e0f551a3a8911fd0\\",\\"mode\\":420},\\"history/parent0433/project.py\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/project.py\\",\\"bytes\\":7989,\\"sha256\\":\\"895e2d0185d75f07ede51af25f2f79532d4f8af3d6903a6dbe443135e3a6ec25\\",\\"git_blob_sha1\\":\\"ec8b8ab53cea4875991d01d7c72c25e081bf3022\\",\\"mode\\":420},\\"history/parent0433/composition.json\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/composition.json\\",\\"bytes\\":5440,\\"sha256\\":\\"8a4c52ceb432ee52da65575b68f83ca7d4d12280c992490a0ff263c5e6be7d40\\",\\"git_blob_sha1\\":\\"16124645e492e7f24b4b8f7fdec8048ff0310c5f\\",\\"mode\\":420},\\"history/parent0433/README.md\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/README.md\\",\\"bytes\\":2358,\\"sha256\\":\\"cf0f8968b3c3f85b65f120b65b71e4e03b4b682dfa1e196a80d6192817f201f0\\",\\"git_blob_sha1\\":\\"c271ae115abb466961c8dad0df0a5138d37764ff\\",\\"mode\\":420},\\"history/parent0433/source-contract.json\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/source-contract.json\\",\\"bytes\\":3141,\\"sha256\\":\\"36ef2e3075faa57e9b9ea5104fbd8f7d64925ceb2b2320a7eaeaea622b0c4d24\\",\\"git_blob_sha1\\":\\"4f8d57c2f701813754ea25ae146c2e8a3e6cc283\\",\\"mode\\":420},\\"origin/common0433.hepta\\":{\\"path\\":\\"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-data-alias1493-draft-v1/source-v1/aggregate.hepta\\",\\"bytes\\":4886611,\\"sha256\\":\\"0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9\\",\\"git_blob_sha1\\":\\"28854607c07c251218a7f051f70d98fcdc2a0891\\",\\"mode\\":420}}\'\'\')\\nREADS={}\\ndef need(v,m):\\n if not v:raise AssertionError(m)\\ndef sha(b):return hashlib.sha256(b).hexdigest()\\ndef read(path,pin=None):\\n path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,\\"regular single-link input\\")\\n raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)\\n need(fields(a)==fields(b)and len(raw)==a.st_size,\\"complete stable input\\")\\n need(pin is None or sha(raw)==pin,\\"whole input SHA \\"+str(path))\\n meta=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))\\n need(str(path)not in READS or READS[str(path)]==meta,\\"stable input identity\\");READS[str(path)]=meta;return raw\\ndef write(path,raw,mode=0o644):\\n path.parent.mkdir(parents=True,exist_ok=True)\\n with path.open(\\"xb\\")as f:f.write(raw)\\n path.chmod(mode);need(read(path,sha(raw))==raw and stat.S_IMODE(path.stat().st_mode)==mode,\\"published bytes and explicit mode\\")\\ndef dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+\\"\\\\n\\").encode())\\ndef load(path,pin,name):\\n raw=read(path,pin);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m\\n exec(compile(raw,str(path),\\"exec\\",dont_inherit=True,optimize=0),m.__dict__);return m\\ndef deny(event,args):\\n if event in(\\"subprocess.Popen\\",\\"os.system\\",\\"os.fork\\",\\"os.forkpty\\",\\"os.posix_spawn\\",\\"os.posix_spawnp\\",\\"resource.prlimit\\",\\"resource.setrlimit\\"):raise RuntimeError(\\"source-only refuses execution or resource change\\")\\n if event==\\"import\\"and args and(args[0]==\\"torch\\"or args[0].startswith(\\"torch.\\")):raise RuntimeError(\\"source-only refuses Torch\\")\\ndef one(raw, before, after):\\n need(raw.count(before)==1, \\"one complete source-control occurrence\\")\\n return raw.replace(before, after, 1)\\n\\ndef source_variants(candidate, parent, project):\\n bodies=dict(project.definitions(candidate));old=dict(project.definitions(parent))\\n wrapper=old[\\"rankn_i64_dims_fill\\"];previous=old[\\"rankn_i64_dims_previous_fill\\"]\\n fast=old[\\"rankn_i64_dims_singleton_copy\\"]\\n before=one(previous,b\\"fn rankn_i64_dims_previous_fill(\\",b\\"fn rankn_i64_dims_fill(\\")\\n parent1443=one(one(one(parent,wrapper,before),previous,b\\"\\"),fast,b\\"\\")\\n need(sha(parent1443)==\\"fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0\\",\\"whole original1443 inverse\\")\\n command=one(old[\\"rankn_i64_cumprod_previous_command\\"],b\\"fn rankn_i64_cumprod_previous_command(\\",b\\"fn command(\\")\\n component=one(parent,old[\\"command\\"],command)\\n removed=[n for n in old if n.startswith((\\"rankn_i64_cumprod_\\",\\"rankn_i64_cumextrema_\\"))]\\n need(len(removed)==12,\\"exact twelve original156/157 definitions\\")\\n for name in removed:component=one(component,old[name],b\\"\\")\\n need(sha(component)==\\"87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685\\",\\"whole original1433 projection\\")\\n variants=[\\n  (\\"original1443-without-fix\\",parent1443),\\n  (\\"remove-singleton-helper\\",one(candidate,fast,b\\"\\")),\\n  (\\"remove-previous-fill\\",one(candidate,previous,b\\"\\")),\\n  (\\"restore-old-fill\\",one(candidate,wrapper,before)),\\n  (\\"alter-general-alias\\",one(candidate,previous,previous.replace(b\'\\"value\\":9\',b\'\\"value\\":7\',1))),\\n  (\\"alter-singleton-helper\\",one(candidate,fast,fast.replace(b\'const() {\\"value\\":1}\',b\'const() {\\"value\\":0}\',1))),\\n  (\\"alter-wrapper\\",one(candidate,wrapper,wrapper.replace(b\'const() {\\"value\\":1}\',b\'const() {\\"value\\":0}\',1))),\\n  (\\"drop-cumsum-command\\",one(candidate,bodies[\\"rankn_i64_cumsum_command\\"],b\\"\\")),\\n  (\\"drop-prod-command\\",one(candidate,bodies[\\"rankn_i64_prod_command\\"],b\\"\\")),\\n  (\\"drop-dims-command\\",one(candidate,bodies[\\"rankn_i64_dims_command\\"],b\\"\\")),\\n  (\\"extra-unparsed-byte\\",candidate+b\\" \\"),\\n  (\\"truncate-final-newline\\",candidate[:-1]),\\n  (\\"drop-cumprod156-command\\",one(candidate,bodies[\\"rankn_i64_cumprod_command\\"],b\\"\\")),\\n  (\\"drop-cumextrema157-command\\",one(candidate,bodies[\\"rankn_i64_cumextrema_command\\"],b\\"\\")),\\n  (\\"alter-inherited156-dispatch\\",one(candidate,bodies[\\"rankn_i64_cumextrema_previous_command\\"],one(bodies[\\"rankn_i64_cumextrema_previous_command\\"],b\'{\\"value\\":156}\',b\'{\\"value\\":155}\'))),\\n  (\\"alter-inherited155-dispatch\\",one(candidate,bodies[\\"rankn_i64_cumprod_previous_command\\"],one(bodies[\\"rankn_i64_cumprod_previous_command\\"],b\'{\\"value\\":155}\',b\'{\\"value\\":154}\'))),\\n  (\\"restore-component1433-outer-command\\",one(candidate,bodies[\\"command\\"],command)),\\n  (\\"mistake-component1433-for-combined1445\\",component),\\n  (\\"alter-singleton-constant-word\\",one(candidate,fast,one(fast,b\\"call(rs_s,rs_at,rs_value)\\",b\\"call(rs_s,rs_at,rs_index)\\"))),\\n  (\\"alter-inherited157-empty-output\\",one(candidate,bodies[\\"rankn_i64_cumextrema_fill\\"],one(bodies[\\"rankn_i64_cumextrema_fill\\"],b\\"branch is_empty done() geometry\\",b\\"branch is_empty corrupt(em_s) geometry\\"))),\\n  (\\"restore-data-alias-refusal\\",parent),\\n  (\\"allow-private-dtype3\\",one(candidate,bodies[\\"data_alias\\"],one(bodies[\\"data_alias\\"],b\'v11:u64 = const() {\\"value\\":3}\',b\'v11:u64 = const() {\\"value\\":4}\'))),\\n  (\\"share-old-Version-in-data-alias\\",one(candidate,bodies[\\"data_alias\\"],one(bodies[\\"data_alias\\"],b\'{\\"function\\":\\"scalar_previous_data_alias\\"}\',b\'{\\"function\\":\\"detach\\"}\')))\\n ]\\n need(len(variants)==23 and len({n for n,_ in variants})==23 and len({sha(v)for _,v in variants})==23 and all(v!=candidate for _,v in variants),\\"twenty retained constructions plus three data-alias identities\\")\\n return variants\\n\\ndef main():\\n need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,\\"fixed isolated Python312\\")\\n sys.addaudithook(deny);started=time.monotonic()\\n cfg_raw=sys.stdin.buffer.read(1048577)\\n need(len(cfg_raw)<=1048576 and len(sys.argv)==2 and sha(cfg_raw)==sys.argv[1],\\"complete exact configuration below original stdin limit\\")\\n cfg=json.loads(cfg_raw)\\n need(cfg[\\"schema\\"]==\\"heptatorch.unified-leaf-where1524.source-preparation-config.v1\\"and cfg[\\"output\\"]==str(O)and cfg[\\"package_directory\\"]==str(Q)and cfg[\\"source_contract_sha256\\"]==SOURCE_CONTRACT and cfg[\\"source_build_contract_sha256\\"]==BUILD_CONTRACT,\\"exact independent1524 source scope\\")\\n need(not O.exists()and not Q.exists(),\\"fresh separate output and source package\\")\\n materialization=cfg[\\"materialization\\"];payload_path=Path(materialization[\\"path\\"])\\n need(payload_path==PAYLOAD and materialization[\\"mode\\"]==0o600 and stat.S_IMODE(payload_path.lstat().st_mode)==0o600,\\"exact create-only SOURCE payload input\\")\\n payload_raw=read(payload_path,materialization[\\"sha256\\"])\\n need(len(payload_raw)==materialization[\\"bytes\\"]and len(payload_raw)<=4194304 and hashlib.sha1(b\\"blob \\"+str(len(payload_raw)).encode()+b\\"\\\\0\\"+payload_raw).hexdigest()==materialization[\\"git_blob_sha1\\"],\\"whole bounded source payload bytes/SHA/Git\\")\\n payload=json.loads(payload_raw)\\n need(payload[\\"schema\\"]==\\"heptatorch.unified-leaf-where1524.complete-source-payload.v1\\"and set(payload)=={\\"schema\\",\\"inline_files\\",\\"auxiliary_files\\"},\\"complete exact payload schema\\")\\n copies=cfg[\\"copy_files\\"];need(copies==EXPECTED_COPIES and len(copies)==14,\\"all14 exact complete parent source copies\\")\\n srcfiles={}\\n for name,row in copies.items():\\n  path=Path(row[\\"path\\"])\\n  need(all(not part.is_symlink()for part in(path,*path.parents))and stat.S_IMODE(path.lstat().st_mode)==row[\\"mode\\"],\\"original copy path and mode \\"+name)\\n  raw=read(path,row[\\"sha256\\"])\\n  need(len(raw)==row[\\"bytes\\"]and hashlib.sha1(b\\"blob \\"+str(len(raw)).encode()+b\\"\\\\0\\"+raw).hexdigest()==row[\\"git_blob_sha1\\"],\\"complete old source bytes/Git \\"+name)\\n  srcfiles[name]=dict(text=raw.decode(\\"utf-8\\"),bytes=len(raw),sha256=sha(raw),git_blob_sha1=row[\\"git_blob_sha1\\"],mode=row[\\"mode\\"])\\n need(len(payload[\\"inline_files\\"])==82 and not(set(srcfiles)&set(payload[\\"inline_files\\"])),\\"exact82 independent source texts\\")\\n srcfiles.update(payload[\\"inline_files\\"])\\n need(len(srcfiles)==96,\\"whole96 source denominator including contract\\")\\n source_contract=json.loads(srcfiles[\\"source-contract.json\\"][\\"text\\"])\\n need(sha(srcfiles[\\"source-contract.json\\"][\\"text\\"].encode())==SOURCE_CONTRACT and set(srcfiles)==set(source_contract[\\"local_inputs\\"])|{\\"source-contract.json\\"}and set(source_contract[\\"local_inputs\\"])==set(source_contract[\\"local_modes\\"]),\\"complete95 locals plus exact source contract\\")\\n need(source_contract[\\"planned_namespace\\"]==str(Q)and source_contract[\\"planned_output\\"]==str(O)and source_contract[\\"source_sha256\\"]==\\"9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807\\"and source_contract[\\"functions\\"]==1524,\\"exact planned candidate\\")\\n for name,row in srcfiles.items():\\n  rel=Path(name);need(not rel.is_absolute()and\\"..\\"not in rel.parts and rel.as_posix()==name,\\"normalized complete local source path\\")\\n  raw=row[\\"text\\"].encode()\\n  need(len(raw)==row[\\"bytes\\"]and sha(raw)==row[\\"sha256\\"]and hashlib.sha1(b\\"blob \\"+str(len(raw)).encode()+b\\"\\\\0\\"+raw).hexdigest()==row[\\"git_blob_sha1\\"]and row[\\"mode\\"]==0o644,\\"whole local source bytes/mode/Git \\"+name)\\n  if name!=\\"source-contract.json\\":need(source_contract[\\"local_inputs\\"][name]==sha(raw)and source_contract[\\"local_modes\\"][name]==row[\\"mode\\"],\\"whole local source contract row\\")\\n  if name.endswith(\\".py\\"):compile(raw,str(Q/name),\\"exec\\",dont_inherit=True,optimize=0)\\n files=payload[\\"auxiliary_files\\"]\\n expected={\\"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py\\",\\"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/partition_portable.py\\",\\"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/owners.hepta\\",\\"portable/HeptaTorch/tools/current_runtime/source/units/rng03.hepta\\",\\"portable/HeptaTorch/tools/stack_budget/inspect_stack.py\\",\\"source-build-contract.json\\",\\"source-controller.py\\",\\"source-controller-derivation.json\\",\\"source-controller-origin.py\\"}\\n need(set(files)==expected,\\"all9 complete auxiliary controller/tools/contract files\\")\\n for name,row in files.items():\\n  rel=Path(name);need(not rel.is_absolute()and\\"..\\"not in rel.parts and rel.as_posix()==name,\\"normalized auxiliary source path\\")\\n  raw=row[\\"text\\"].encode()\\n  need(len(raw)==row[\\"bytes\\"]and sha(raw)==row[\\"sha256\\"]and row[\\"mode\\"]==0o644,\\"whole frozen auxiliary source \\"+name)\\n  if name.endswith(\\".py\\"):compile(raw,str(O/name),\\"exec\\",dont_inherit=True,optimize=0)\\n need(sha(files[\\"source-build-contract.json\\"][\\"text\\"].encode())==BUILD_CONTRACT,\\"whole own source/build contract\\")\\n derivations=[json.loads(files[\\"source-controller-derivation.json\\"][\\"text\\"]),json.loads(srcfiles[\\"project-complete-derivation.json\\"][\\"text\\"]),json.loads(srcfiles[\\"source-controls-complete-derivation.json\\"][\\"text\\"])]\\n endpoints=[(files[\\"source-controller-origin.py\\"][\\"text\\"],files[\\"source-controller.py\\"][\\"text\\"]),(srcfiles[\\"origins/fill1493-project.py\\"][\\"text\\"],srcfiles[\\"project.py\\"][\\"text\\"]),(srcfiles[\\"origins/fill1493-source-controls.py\\"][\\"text\\"],srcfiles[\\"source_controls_complete.py\\"][\\"text\\"])]\\n for derivation,(original,current)in zip(derivations,endpoints):\\n  need(derivation[\\"before_text\\"]==original and derivation[\\"after_text\\"]==current,\\"whole derivation endpoints\\")\\n  restored=original\\n  for edit in derivation[\\"edits\\"]:\\n   need(restored.count(edit[\\"before\\"])==1,\\"unique entire forward edit\\");restored=restored.replace(edit[\\"before\\"],edit[\\"after\\"],1)\\n  need(restored==current,\\"complete module forward equality\\")\\n  for edit in reversed(derivation[\\"edits\\"]):\\n   need(restored.count(edit[\\"after\\"])==1,\\"unique entire inverse edit\\");restored=restored.replace(edit[\\"after\\"],edit[\\"before\\"],1)\\n  need(restored==original,\\"complete module inverse equality\\")\\n need(sha(files[\\"source-controller-origin.py\\"][\\"text\\"].encode())==\\"0226d57658c3c2186df6b9df0118e425a29bf41062932bf86aecee32c3aeef28\\",\\"whole actual15233 controller ancestor\\")\\n O.mkdir(parents=True,exist_ok=False)\\n try:\\n  Q.mkdir(parents=True,exist_ok=False)\\n  write(O/\\"source-config.json\\",cfg_raw,0o600)\\n  for name,row in srcfiles.items():write(Q/name,row[\\"text\\"].encode(),row[\\"mode\\"])\\n  for name,row in files.items():write(O/name,row[\\"text\\"].encode(),row[\\"mode\\"])\\n  read(Path(sys.executable),\\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\\")\\n  bounded=load(Q/\\"bounded_source_evidence.py\\",\\"229a384751fd4b6a921f94ddb987a5469175b7166dc19b45dec63b2c8a071f19\\",\\"unified1524_original_bounded_evidence\\")\\n  bounded.configure(O,READS)\\n  p=load(Q/\\"project.py\\",source_contract[\\"local_inputs\\"][\\"project.py\\"],\\"unified1524_complete_project\\")\\n  inputs=p.verify_inputs(read);candidate,proof=p.compose();checked_proof=p.verify_source(candidate,read)\\n  parent=read(Q/\\"origin/common0433.hepta\\",\\"0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9\\")\\n  need(p.recover_parent(candidate,read)==parent and len(candidate)==4991576 and sha(candidate)==\\"9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807\\"and proof==checked_proof and proof[\\"unchanged_parent_functions\\"]==1482 and proof[\\"complete_leaf1505_inverse\\"]and proof[\\"complete_where1512_inverse\\"],\\"whole common/leaf/where byte inverses with actual parent admission\\")\\n  bounded.phase(\\"complete-parent-and-three-inverses\\",release=True)\\n  old_actual_parent=read(Q/\\"history/parent0433/origin/parent1493.hepta\\",\\"69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c\\")\\n  component=read(Q/\\"history/parent0433/origin/published-fixed1445.hepta\\",\\"73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278\\")\\n  old_body=read(Q/\\"history/parent0433/before/data_alias.hepta\\");new_body=read(Q/\\"history/parent0433/after/data_alias.hepta\\")\\n  historical1445=one(component,new_body,old_body)\\n  need(len(historical1445)==4707552 and sha(historical1445)==\\"a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08\\",\\"complete original1445 ancestor for unchanged control constructors\\")\\n  bridge=type(\\"CompleteDefinitionBridge\\",(),{\\"definitions\\":staticmethod(p.functions)})\\n  variants=source_variants(candidate,historical1445,bridge)\\n  variants.append((\\"restore-actual1493-data-alias-refusal\\",old_actual_parent))\\n  need(len(variants)==24,\\"all original24 retained parent constructions\\")\\n  variants.append((\\"omit-both-complete-branches\\",parent))\\n  for field,changed,added,label in((\\"leaf\\",\\"leaf_changed\\",\\"leaf_added\\",\\"omit-complete-where1512-branch\\"),(\\"where\\",\\"where_changed\\",\\"where_added\\",\\"omit-complete-leaf1505-branch\\")):\\n   branch_source=parent\\n   for name in p.CONFIG[changed]:\\n    before=inputs[Q/\\"before\\"/(name+\\".hepta\\")];after=inputs[Q/\\"after\\"/(name+\\".hepta\\")]\\n    branch_source=one(branch_source,before,after)\\n   branch_source+=b\\"\\".join(inputs[Q/\\"added\\"/(name+\\".hepta\\")]for name in p.CONFIG[added])\\n   need(len(branch_source)==p.CONFIG[field][\\"bytes\\"]and sha(branch_source)==p.CONFIG[field][\\"sha256\\"],\\"whole exact separate branch source\\")\\n   variants.append((label,branch_source))\\n  need(len(variants)==27 and len({label for label,bad in variants})==27 and len({sha(bad)for label,bad in variants})==27 and all(bad!=candidate for label,bad in variants),\\"all24 retained plus3 whole branch omissions\\")\\n  refusals=[]\\n  for label,bad in variants:\\n   records=[]\\n   for name,checker in((\\"verify_source\\",p.verify_source),(\\"recover_parent\\",p.recover_parent)):\\n    try:checker(bad,read)\\n    except (ValueError,AssertionError)as error:records.append(dict(checker=name,type=type(error).__name__,message=str(error)))\\n    else:raise AssertionError(\\"bad complete source accepted: \\"+label+\\" \\"+name)\\n   need(len(records)==2,\\"two actual whole source refusals\\")\\n   refusals.append(dict(label=label,bytes=len(bad),sha256=sha(bad),refused=True,refusals=records))\\n  need(len(refusals)==27 and sum(len(row[\\"refusals\\"])for row in refusals)==54,\\"all27 exact complete variants/54 refusals\\")\\n  retained=dict(schema=\\"heptatorch.unified1524.retained-source-identities.v1\\",status=\\"PASS_27_COMPLETE_SOURCE_VARIANTS_54_IDENTITY_REFUSALS_ONLY\\",original_parent_variants=24,new_whole_branch_omissions=3,source_identity_refusals=54,controls=refusals,semantic_mutation_kills_claimed=False)\\n  bounded.dump(O/\\"retained-source-controls.json\\",retained)\\n  del variants,bad,branch_source,component,historical1445,old_actual_parent,old_body,new_body\\n  bounded.phase(\\"all27-whole-parent-and-branch-refusals\\",release=True)\\n  toolkit=O/\\"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2\\"\\n  build=load(toolkit/\\"build_portable.py\\",\\"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead\\",\\"unified1524_original_fixed_builder\\")\\n  part=load(toolkit/\\"partition_portable.py\\",\\"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de\\",\\"unified1524_original_fixed_partitioner\\")\\n  rng=read(O/\\"portable/HeptaTorch/tools/current_runtime/source/units/rng03.hepta\\",\\"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865\\")\\n  owners=read(toolkit/\\"owners.hepta\\",\\"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e\\")\\n  read(O/\\"portable/HeptaTorch/tools/stack_budget/inspect_stack.py\\",\\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\\")\\n  parsed=build.parse_source(candidate);units=part.partition(candidate,rng,owners,\\"leaf_where1524\\")\\n  partition=O/\\"partition\\";partition.mkdir()\\n  write(O/\\"aggregate.hepta\\",candidate);write(O/\\"parent0433.hepta\\",parent);write(partition/\\"runtime.hepta\\",candidate);entries=[]\\n  for name,raw in units:\\n   write(partition/(name+\\".hepta\\"),raw);entries.append(dict(name=name,path=name+\\".hepta\\",sha256=sha(raw)))\\n  manifest=dict(schema=\\"heptatorch.complete-runtime-source.v1\\",name=\\"leaf_where1524\\",runtime=dict(path=\\"runtime.hepta\\",sha256=sha(candidate),**{k:parsed[k]for k in(\\"functions\\",\\"blocks\\",\\"instructions\\")}),units=entries)\\n  bounded.dump(partition/\\"manifest.json\\",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)\\n  contract=json.loads(read(O/\\"source-build-contract.json\\",BUILD_CONTRACT))\\n  need(checked==candidate and len(checked_units)==len(units)==29 and summary[\\"complete_core_bodies_matched\\"]==1524 and summary[\\"functions\\"]==1524 and build.LIMITS==contract[\\"limits\\"]and manifest==contract[\\"expected_manifest\\"],\\"original fixed parser/import signatures/29 complete units/all original limits\\")\\n  need(contract[\\"expected_source_variants\\"]==97 and contract[\\"expected_identity_refusals\\"]==194 and contract[\\"expected_actual_typed_parser_roundtrips\\"]==71 and contract[\\"own_fresh_object_count\\"]==29 and contract[\\"own_tool_processes\\"]==30,\\"exact independent SOURCE and future cold denominators\\")\\n  bounded.dump(partition/\\"partition.json\\",dict(status=\\"PASS_FIXED_SOURCE_ENVELOPE_AND_PARTITION_ONLY\\",summary=summary,limits=build.LIMITS,compiler_executed=False,full_HIA_SSA_and_semantics_claimed=False))\\n  del checked,checked_units,units,parsed\\n  bounded.phase(\\"complete-fixed-parser-and29-units\\",release=True)\\n  controls=load(Q/\\"source_controls_complete.py\\",source_contract[\\"local_inputs\\"][\\"source_controls_complete.py\\"],\\"unified1524_full_source_controls\\")\\n  catalog=json.loads(read(Q/\\"mutation-catalog.json\\",source_contract[\\"local_inputs\\"][\\"mutation-catalog.json\\"]))\\n  need(controls.MUTATIONS==catalog[\\"mutations\\"]and catalog[\\"total\\"]==70,\\"all frozen complete body variants\\")\\n  own=controls.run(p,inputs,proof[\\"parent_proof\\"],candidate,O/\\"leaf-where-controls\\",build,write,bounded.dump,bounded)\\n  need(own[\\"summary\\"][\\"variants\\"]==70 and own[\\"summary\\"][\\"refusals\\"]==140 and own[\\"summary\\"][\\"actual_typed_parser_diagnostic_roundtrips\\"]==71,\\"all new and retained70 complete diagnostics\\")\\n  bounded.dump_object(O/\\"source-controls.json\\",dict(schema=\\"heptatorch.unified1524.complete-source-controls.v1\\",status=\\"PASS_97_SOURCE_VARIANTS_194_IDENTITY_REFUSALS\\",source_variants=97,source_identity_refusals=194,retained_parent_and_branch_controls=bounded.frozen(O/\\"retained-source-controls.json\\"),whole_body_controls=own[\\"complete_report\\"],full_parser_diagnostic_roundtrips=71,semantic_mutation_kills_claimed=False,native_executed=False,HIA_executed=False))\\n  del own\\n  bounded.phase(\\"complete70-full-body-controls\\",release=True)\\n  bounded.dump(O/\\"source-proof.json\\",proof)\\n  old_bodies=p.functions(parent);new_bodies=p.functions(candidate)\\n  identities=[]\\n  for name,body in new_bodies.items():\\n   previous=old_bodies.get(name)\\n   identities.append(dict(name=name,before_bytes=None if previous is None else len(previous),before_sha256=None if previous is None else sha(previous),after_bytes=len(body),after_sha256=sha(body),unchanged=previous==body,added=previous is None))\\n  need(len(identities)==1524 and sum(row[\\"unchanged\\"]for row in identities)==1482 and sum(row[\\"added\\"]for row in identities)==31,\\"all complete function identities and exact deltas\\")\\n  bounded.dump(O/\\"function-identities.json\\",identities)\\n  package_manifest=[]\\n  for name,row in srcfiles.items():\\n   path=Q/name;raw=read(path,row[\\"sha256\\"]);mode=stat.S_IMODE(path.lstat().st_mode)\\n   need(len(raw)==row[\\"bytes\\"]and mode==row[\\"mode\\"],\\"all96 current source bytes and modes\\")\\n   package_manifest.append(dict(path=name,source_path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b\\"blob \\"+str(len(raw)).encode()+b\\"\\\\0\\"+raw).hexdigest(),mode=mode))\\n  need(len(package_manifest)==96 and {row[\\"path\\"]for row in package_manifest}==set(srcfiles),\\"all96 actual source manifest entries\\")\\n  bounded.dump(O/\\"package-source-manifest.json\\",package_manifest)\\n  for spelling,row in list(READS.items()):bounded.recheck(spelling,row)\\n  bounded.dump(O/\\"input-inventory.json\\",READS)\\n  outputs={}\\n  for relative in(\\"source-build-contract.json\\",\\"source-proof.json\\",\\"source-controls.json\\",\\"retained-source-controls.json\\",\\"function-identities.json\\",\\"package-source-manifest.json\\",\\"input-inventory.json\\",\\"partition/manifest.json\\",\\"partition/partition.json\\",\\"aggregate.hepta\\",\\"parent0433.hepta\\",\\"source-config.json\\"):\\n   path=O/relative;row=bounded.scan(path);outputs[relative]=dict(path=str(path),**row)\\n  result=dict(schema=\\"heptatorch.unified1524.source-admission-result.v1\\",status=\\"PASS_UNIFIED1524_COMPLETE_PARENT_BRANCH_INVERSES_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY\\",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1524,source_contract_sha256=SOURCE_CONTRACT,source_build_contract_sha256=BUILD_CONTRACT,source_files=96,source_local_inputs=95,source_modes_all_exact=True,unchanged_parent_functions=1482,changed_parent_functions=p.CONFIG[\\"changed\\"],added_functions=p.CONFIG[\\"added\\"],complete_parent_inverse=True,complete_leaf1505_inverse=True,complete_where1512_inverse=True,source_variants=97,source_identity_refusals=194,retained_parent_variants=24,new_whole_branch_omissions=3,own_whole_body_variants=70,own_whole_body_identity_refusals=140,retained_fill_body_variants=32,new_leaf_body_variants=17,new_where_body_variants=21,complete_typed_parser_diagnostic_roundtrips=71,partition_units=len(manifest[\\"units\\"]),partition_summary=summary,fixed_limits=build.LIMITS,outputs=outputs,all_inputs_unchanged=True,AD_view_cases_unimplemented=[36,37,38,39],compiler_executed=False,native_executed=False,Torch_executed=False,reference_executed=False,HIA_interpreted=False,old_qualification_transferred=False,full_HIA_SSA_and_semantics_claimed=False,full_upstream_contract_qualified=False,bounded_evidence=bounded.evidence_summary(),seconds=time.monotonic()-started)\\n  need(result[\\"partition_units\\"]==29,\\"exact own29 source units; future29 objects and30 tools\\")\\n  bounded.dump(O/\\"report.json\\",result);print(json.dumps(result,sort_keys=True),flush=True)\\n except BaseException:\\n  dump(O/\\"failure.json\\",dict(status=\\"FAIL_UNIFIED1524_SOURCE_ONLY\\",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False));raise\\nif __name__==\\"__main__\\":main()\\n","1f1c24b0c2814cb2ab9ffbf56bf1f8affc09883bd484274f344252eddf4db443"],"cpu_quota_percent":100,"cwd":"/home/qq/heptatorch-work/20261210-96be4b2d","env":{},"executable":"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","host":"ai395","idempotency_key":"runtime-validation-unified-leaf-where1524-complete-source-v2","memory_max_bytes":4294967296,"stdin":"{\\n  \\"schema\\": \\"heptatorch.unified-leaf-where1524.source-preparation-config.v1\\",\\n  \\"output\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2\\",\\n  \\"package_directory\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_unified_leaf_where1524_source_v2\\",\\n  \\"source_contract_sha256\\": \\"b69e1563464457ce0a11315ddeb8d177b2a06d2b9cc7272e8ae2c86ac90e39db\\",\\n  \\"source_build_contract_sha256\\": \\"a36d87540da289688f58b2fe763fb73b422ffe835af1295ce1435c95128cfd18\\",\\n  \\"materialization\\": {\\n    \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/unified-leaf-where1524-complete-source-payload-v2.json\\",\\n    \\"bytes\\": 1507365,\\n    \\"sha256\\": \\"2084a46ec04ce6a2cfb75695a7f078db870f00b59de82cf5b7e3470422fd7712\\",\\n    \\"git_blob_sha1\\": \\"88faa6ab8962e930e30a5f1f41e3283c2e0dd932\\",\\n    \\"mode\\": 384\\n  },\\n  \\"copy_files\\": {\\n    \\"history/parent0433/origin/parent1493.hepta\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493.hepta\\",\\n      \\"bytes\\": 4886611,\\n      \\"sha256\\": \\"69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c\\",\\n      \\"git_blob_sha1\\": \\"23c1ebc8c1d4649514ec20d148c461544781c081\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/origin/published-fixed1445.hepta\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/published-fixed1445.hepta\\",\\n      \\"bytes\\": 4707552,\\n      \\"sha256\\": \\"73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278\\",\\n      \\"git_blob_sha1\\": \\"ccaaf3fc1077c27e5f3efc4a2b3b318a9b998c09\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/origin/parent1493-source-payload.json\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-payload.json\\",\\n      \\"bytes\\": 5477797,\\n      \\"sha256\\": \\"e99f700bae445b9e1f835239ddf30d6ebfd03c1ea720475cb2c69aafb7b11c6c\\",\\n      \\"git_blob_sha1\\": \\"0e67a71563619b4f7f25ede60138374b72212f28\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/origin/parent1493-source-report.json\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-report.json\\",\\n      \\"bytes\\": 29450,\\n      \\"sha256\\": \\"4ebd41014f8c4d4623ba749dccf2902f85832937dfa43d333d63a9931233e1d1\\",\\n      \\"git_blob_sha1\\": \\"cd97772d63b9185ed80378b898856166080543d4\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/origin/parent1493-source-contract.json\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-contract.json\\",\\n      \\"bytes\\": 54275,\\n      \\"sha256\\": \\"f26d5d8663794fb842cb905235b62826f4a89766f3ed50fc4316e47ba75e1929\\",\\n      \\"git_blob_sha1\\": \\"5bc2d90c8f08ba78b35b4c561489ff2e2b70b04d\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/origin/parent1493-source-authority.json\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-authority.json\\",\\n      \\"bytes\\": 83900,\\n      \\"sha256\\": \\"2df45582c571f9cddd08dfc8db8601841430a223170a2b156a5bbc720a2efa4b\\",\\n      \\"git_blob_sha1\\": \\"989569e8d00b886c307c7b1988ca92398edda57b\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/before/data_alias.hepta\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/before/data_alias.hepta\\",\\n      \\"bytes\\": 981,\\n      \\"sha256\\": \\"e5df04cee4583a2d9d5344a83e472123efabfffd9c4d201351da22e26683bd0a\\",\\n      \\"git_blob_sha1\\": \\"487f2a903ef7b63172ba6d073674b05cc7fb5bcd\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/after/data_alias.hepta\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/after/data_alias.hepta\\",\\n      \\"bytes\\": 981,\\n      \\"sha256\\": \\"baec9e87e08393d34871d5846faeb7d97776883aabc5db55ed5f03912dbd47ad\\",\\n      \\"git_blob_sha1\\": \\"dbc32dafbeaeda3e0f5d02f0580412f49a232753\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/ancestry.py\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/ancestry.py\\",\\n      \\"bytes\\": 5933,\\n      \\"sha256\\": \\"83fe0fbd5d61dc5828a760acda6334e99476bc0099110df8b459005e91caf17b\\",\\n      \\"git_blob_sha1\\": \\"4e4915b674677bbe170d02c0e0f551a3a8911fd0\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/project.py\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/project.py\\",\\n      \\"bytes\\": 7989,\\n      \\"sha256\\": \\"895e2d0185d75f07ede51af25f2f79532d4f8af3d6903a6dbe443135e3a6ec25\\",\\n      \\"git_blob_sha1\\": \\"ec8b8ab53cea4875991d01d7c72c25e081bf3022\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/composition.json\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/composition.json\\",\\n      \\"bytes\\": 5440,\\n      \\"sha256\\": \\"8a4c52ceb432ee52da65575b68f83ca7d4d12280c992490a0ff263c5e6be7d40\\",\\n      \\"git_blob_sha1\\": \\"16124645e492e7f24b4b8f7fdec8048ff0310c5f\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/README.md\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/README.md\\",\\n      \\"bytes\\": 2358,\\n      \\"sha256\\": \\"cf0f8968b3c3f85b65f120b65b71e4e03b4b682dfa1e196a80d6192817f201f0\\",\\n      \\"git_blob_sha1\\": \\"c271ae115abb466961c8dad0df0a5138d37764ff\\",\\n      \\"mode\\": 420\\n    },\\n    \\"history/parent0433/source-contract.json\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/source-contract.json\\",\\n      \\"bytes\\": 3141,\\n      \\"sha256\\": \\"36ef2e3075faa57e9b9ea5104fbd8f7d64925ceb2b2320a7eaeaea622b0c4d24\\",\\n      \\"git_blob_sha1\\": \\"4f8d57c2f701813754ea25ae146c2e8a3e6cc283\\",\\n      \\"mode\\": 420\\n    },\\n    \\"origin/common0433.hepta\\": {\\n      \\"path\\": \\"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-data-alias1493-draft-v1/source-v1/aggregate.hepta\\",\\n      \\"bytes\\": 4886611,\\n      \\"sha256\\": \\"0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9\\",\\n      \\"git_blob_sha1\\": \\"28854607c07c251218a7f051f70d98fcdc2a0891\\",\\n      \\"mode\\": 420\\n    }\\n  }\\n}\\n","timeout_seconds":600},"root_review_sha256":"e8d9253d7c55fd0a48da200208f225e39dd8497da951329f484bd06cc45dffe8","source_proof_inputs":96,"stdout_bytes":13553}}')
NATIVE=ACTUAL["cold"]["native_sha256"]
BUILD=ACTUAL["cold"]["build_sha256"]
AUTH=HERE/"evidence/unified1524-source-original-H.json"
COLD_AUTH=HERE/"evidence/unified1524-cold-original-H.json"
SOURCE_REPORT=S/"report.json"
OBS_SHA="948a2c6f7b190b8431ee4a2edee86589360caf9d4cfe9cc16dc45feb61d76ea4"
OBS_BYTES=918723
REF_REPORT="5788f47f018f447401704f6d7ff216bc5cb200c6b359e958f3a097f40890f445"
CASES_SHA="74c87bdd95384932fddd8f48ff14e52c2ae3096223ccceacf320dcd063178d53"
FIXED_REFERENCE=json.loads(r'''{"cases":60,"constructor_rejected":1,"corpora":{"conversion12":{"cases":12,"constructor_rejected":0,"observations_bytes":231498,"observations_sha256":"d176c422deb67d8a79ebf4683165010f14ea0d4835f3c9dd0a59ec8e7429dad6","operator_rejected":0,"report_sha256":"3a617b377eba1134a42c1c59c4fcfbe507aab1732e0a7aba554db17808efefd0","snapshots":420,"successful":12},"fixed48":{"cases":48,"constructor_rejected":1,"observations_bytes":918723,"observations_sha256":"948a2c6f7b190b8431ee4a2edee86589360caf9d4cfe9cc16dc45feb61d76ea4","operator_rejected":2,"report_sha256":"5788f47f018f447401704f6d7ff216bc5cb200c6b359e958f3a097f40890f445","snapshots":1587,"successful":45}},"operator_rejected":2,"snapshots":2007,"successful":57}''')
NATIVE_SCOPE=json.loads(r'''{"all60_upstream_compatible":false,"executed_case_processes":59,"full_upstream_contract_qualified":false,"matching_broadcast_refusals":2,"native_processes":60,"numerical_cases":57,"planned_snapshot_comparisons":2469,"promotion_numerical_cases":14,"protocol_processes":1,"reference_only_constructor_cases":1,"same_dtype_numerical_cases":43,"unsupported_promotion_refusals":0}''')
MUTATION_PROXY=json.loads(r'''{"C_layout_required":false,"Version_counters":[0,1],"aliases":57,"counts_planned_until_actual":true,"dimension_limit":262144,"extra_Owner_observations":627,"extra_frames":171,"fixed_output_numel_maximum":130,"fresh_dense_full_Storage_required":true,"full_8word_Storage_and_Version_checks":true,"input_witness_checks":114,"lifetime_audits":57,"mutations":57,"original_rankN_output_and_alias_retained":true,"physical_address_bijection_required":true,"rank":1,"refcounts":[2,3,2],"releases":57,"snapshot_comparisons":228}''')
REFERENCE12=json.loads(r'''{"installed_tables":[{"bytes":4956226,"mode":384,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/where1512-conversion-layout-fixed12-reference-v1/reference-capsule/installed-before.json","sha256":"b76ad43186e9d9034df15d527e3253eedf23eba2cb585d6ec8cacf8d9e6cfdd4","version":"66306:95684318:4956226:1797202758732576509:1797202758732576509"},{"bytes":4956225,"mode":384,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/where1512-conversion-layout-fixed12-reference-v1/reference-capsule/installed-after.json","sha256":"6be93782854aa747de128e4ea47d1f136567abfc44b0c1b982fcbe61a87de64a","version":"66306:95684321:4956225:1797202760493877766:1797202760493877766"}],"observations":{"bytes":231498,"sha256":"d176c422deb67d8a79ebf4683165010f14ea0d4835f3c9dd0a59ec8e7429dad6"},"official_member_anchor":{"bytes":2227036,"git_blob_sha1":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},"original_H":{"bytes":48100,"git_blob_sha1":"b57744702674bd17f97603e141950c81c5814694","sha256":"2d3bf66d93aaed50072677459c7b6b1c3e457b8684b80756afe95277b68bbe58"},"report":{"bytes":15765,"sha256":"3a617b377eba1134a42c1c59c4fcfbe507aab1732e0a7aba554db17808efefd0"},"root_semantic_review":{"bytes":87174,"git_blob_sha1":"f9c1cec5f9d56c9bf585fb26a7ee96bb8b948ae4","sha256":"534ccccab9b3ed08022ce2446903aab23f2f5cfd91ee37157748f3a05f3dc3b8"},"small_files":[{"bytes":5847,"mode":384,"name":"oracle-provenance.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/where1512-conversion-layout-fixed12-reference-v1/oracle-provenance.json","sha256":"e1ad638349ef3fe487fb92ff39fd674104b62dd54bff2314373af3aabd8e205b"},{"bytes":15148,"mode":384,"name":"source-input-manifest.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/where1512-conversion-layout-fixed12-reference-v1/source-input-manifest.json","sha256":"33546dd77319c36b6376cbd22acc802ceba4923c9cf59bb032c12235259079cf"},{"bytes":17266,"mode":384,"name":"reference-capsule/reference-inputs.json","path":"/home/qq/heptatorch-work/20261210-96be4b2d/where1512-conversion-layout-fixed12-reference-v1/reference-capsule/reference-inputs.json","sha256":"cc6eccdc1ea102dfc90e53d23fc97cc62059f146cdbe4407e08dc6b4d4ee117c"},{"bytes":1049,"mode":384,"name":"process-progress.jsonl","path":"/home/qq/heptatorch-work/20261210-96be4b2d/where1512-conversion-layout-fixed12-reference-v1/process-progress.jsonl","sha256":"6bb42ae11212b688dff023c005dbb69f5b163e7e0121ec126616451c5e4c125f"},{"bytes":30837,"mode":384,"name":"reference-capsule/installed-before.maps","path":"/home/qq/heptatorch-work/20261210-96be4b2d/where1512-conversion-layout-fixed12-reference-v1/reference-capsule/installed-before.maps","sha256":"b69c590b164aad8263123b5811be8d9df729f20c0f6112aa81dfcab03c32169d"},{"bytes":30886,"mode":384,"name":"reference-capsule/installed-after.maps","path":"/home/qq/heptatorch-work/20261210-96be4b2d/where1512-conversion-layout-fixed12-reference-v1/reference-capsule/installed-after.maps","sha256":"c73f95c8b5a955402971dd215f0b39f55199bfd32bbb1eda96216c188f0161e8"}]}''')
SOURCE_CONFIG=json.loads(r'''{"added":["rankn_where_geometry_pointer","rankn_where_geometry_shape","rankn_where_geometry_strides","rankn_where_geometry_dtype","rankn_where_geometry_equal","rankn_where_geometry_contiguous","rankn_where_geometry_channels_last","rankn_where_geometry_dense","rankn_where_geometry_byte_stride","rankn_where_geometry_operand_compare","rankn_where_geometry_compare","rankn_where_geometry_permutation","rankn_where_geometry_layout","rankn_where_conversion_compare","rankn_where_conversion_permutation","rankn_where_conversion_strides","rankn_where_conversion_record","rankn_where_conversion_geometry","rankn_where_conversion_layout","rankn_leaf_geometry_valid","rankn_leaf_state_valid","rankn_leaf_descriptor_valid","rankn_leaf_enable","rankn_leaf_or_original_descriptor_valid","rankn_fill_lookup","rankn_leaf_lookup","rankn_leaf_drop_tensor","rankn_leaf_emit_response","rankn_leaf_alias_from_wire","rankn_leaf_command","rankn_leaf_previous_command"],"changed":["command","so_audit","retained_row_release_original","scalar_previous_dtype_audit","f64_dtype_audit","half_dtype_audit","rankn_geometry_hold_valid","rankn_fill_admit","rankn_fill_command","rankn_where_tensor","rankn_where_promoted_dtype"],"leaf":{"bytes":4948891,"git_blob_sha1":"a4177baefb9acc7b22d91b064076a8f3856f18b8","sha256":"8279c422278f86e033811307757f13d7d504178c26f651748733c3ccfc7616ac"},"parent":{"bytes":4886611,"git_blob_sha1":"28854607c07c251218a7f051f70d98fcdc2a0891","sha256":"0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9"},"where":{"bytes":4929296,"git_blob_sha1":"6859bed6e3bc4afa65cac688f26d13393344e1a0","sha256":"07611a4841c80e6aa1a42c497ffec54ee734bef7dffe0fec5f1e0714afe9aaa5"}}''')
CONVERSION_OBS_SHA=REFERENCE12["observations"]["sha256"]
CONVERSION_REF_REPORT=REFERENCE12["report"]["sha256"]
cases=None
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def digest(value):return sha(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
def metadata(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(path,pin=None,ledger=None):
    path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode),"regular complete input "+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(metadata(before)==metadata(after) and len(raw)==after.st_size,"stable complete file "+str(path))
    value=sha(raw);need(pin is None or value==pin,"exact file SHA "+str(path))
    item=dict(bytes=len(raw),sha256=value,mode=stat.S_IMODE(after.st_mode),physical_metadata=list(metadata(after)))
    if ledger is not None:
        need(str(path)not in ledger or ledger[str(path)]==item,"input identity not rebound")
        ledger[str(path)]=item
    return raw
def file_digest(path,pin=None,expected_bytes=None):
    path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode),"regular large input")
    h=hashlib.sha256();size=0
    with path.open("rb") as stream:
        for raw in iter(lambda:stream.read(1<<20),b""):h.update(raw);size+=len(raw)
    after=path.lstat();need(metadata(before)==metadata(after) and size==before.st_size,"whole stable large file")
    need(pin is None or h.hexdigest()==pin,"whole large input SHA")
    need(expected_bytes is None or size==expected_bytes,"whole large input length")
    return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(after.st_mode),physical_metadata=list(metadata(after)))
def module(path,name,pin=None,ledger=None):
    raw=read(path,pin,ledger);spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);sys.modules[name]=result
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result
def unwrap(value):
    if isinstance(value,str):return json.loads(value)
    need(isinstance(value,dict)and not value.get("isError"),"successful complete raw H response")
    blocks=[x["text"]for x in value.get("content",[])if x.get("type")=="text"]
    need(len(blocks)==1,"one complete raw H text");return json.loads(blocks[0])
def authority(terminal,output,job,stdout_bytes):
    t=unwrap(terminal);o=unwrap(output)
    need(t["job_id"]==o["job_id"]==job and t["state"]=="succeeded" and t["exit_code"]==0,"exact actual successful job identity")
    need(t["output_complete"]is True and t["output_durable"]is True and t["terminal_publication_confirmed"]is True
         and t["timed_out"]is False and t["cancelled"]is False,"actual durable successful terminal")
    for key,count in(("stdout",stdout_bytes),("stderr",0)):
        q=o[key];raw=bytes.fromhex(q["bytes_hex"])
        need(q["offset"]==0 and q["next_offset"]==q["size"]==len(raw)==count and q["eof"]is True
             and raw==q["text"].encode(),"whole raw stream and EOF")
        need(t["log_bytes"][key]==dict(seen=count,stored=count) and t["log_synced"][key]is True
             and t["log_truncated"][key]is False and t["log_errors"][key]is None,"whole terminal stream receipt")
    return json.loads(o["stdout"]["text"].splitlines()[-1])

def authority_pages(terminal,outputs,job,stdout_bytes):
    """Strict complete pagination of original H streams; original authority stays unchanged."""
    t=unwrap(terminal)
    need(type(outputs)is list and len(outputs)>0,"nonempty original page list")
    need(t["job_id"]==job and t["state"]=="succeeded" and t["exit_code"]==0,
         "exact actual successful job identity")
    need(t["output_complete"]is True and t["output_durable"]is True
         and t["terminal_publication_confirmed"]is True
         and t["timed_out"]is False and t["cancelled"]is False,"actual durable successful terminal")
    positions={"stdout":0,"stderr":0};finished={"stdout":False,"stderr":False}
    parts={"stdout":[],"stderr":[]}
    for page_index,original in enumerate(outputs):
        o=unwrap(original)
        need(o["job_id"]==job,"every original output page has the same actual job")
        need(not all(finished.values()),"no extra page after complete dual EOF")
        for key,count in (("stdout",stdout_bytes),("stderr",0)):
            q=o[key]
            need(type(q)is dict and set(q)=={"offset","next_offset","size","eof","text","bytes_hex"},
                 "complete original stream page schema")
            need(type(q["offset"])is int and type(q["next_offset"])is int
                 and type(q["size"])is int and type(q["eof"])is bool
                 and type(q["text"])is str and type(q["bytes_hex"])is str,"exact stream field types")
            raw=bytes.fromhex(q["bytes_hex"])
            need(q["offset"]==positions[key] and q["next_offset"]==positions[key]+len(raw)
                 and q["size"]==count and 0<=q["offset"]<=q["next_offset"]<=count
                 and raw==q["text"].encode(),"whole original raw bytes, continuous offsets and total stream size")
            need(q["eof"]is(q["next_offset"]==count),"EOF exactly matches entire stream boundary")
            if finished[key]:
                need(q["offset"]==count and not raw and q["eof"]is True,
                     "already completed stream stays empty while the other stream advances")
            else:
                need(raw or count==0,"unfinished stream cannot make zero progress")
            parts[key].append(raw);positions[key]=q["next_offset"];finished[key]=q["eof"]
    need(all(finished.values()),"complete dual EOF, never partial terminal output")
    complete={}
    for key,count in (("stdout",stdout_bytes),("stderr",0)):
        raw=b"".join(parts[key])
        need(len(raw)==positions[key]==count,"whole original stream byte count")
        need(t["log_bytes"][key]==dict(seen=count,stored=count)and t["log_synced"][key]is True
             and t["log_truncated"][key]is False and t["log_errors"][key]is None,
             "whole terminal stream receipt")
        complete[key]=raw
    need(complete["stdout"].endswith(b"\n"),"complete original final report line")
    return json.loads(complete["stdout"].splitlines()[-1])

def merge_ledger(ledger,other):
    for path,row in other.items():
        need(path not in ledger or ledger[path]==row,"no complete predecessor input identity rebound")
        ledger[path]=row

def verify_previous_framework(c,ledger):
    d=json.loads(read(HERE/"unified1524-successor-derivation.json",
        c["local_inputs"]["unified1524-successor-derivation.json"]["sha256"],ledger))
    need(d["schema"]=="heptatorch.where1524.complete247-source-inverse.v1"
         and d["previous_contract_sha256"]==PREVIOUS_CONTRACT and d["previous_complete_files"]==247,
         "whole actual247 predecessor and exact independent successor")
    old_raw=read(HERE/"before-unified1524/source-contract.json",PREVIOUS_CONTRACT,ledger)
    need(old_raw==read(PREVIOUS_Q/"source-contract.json",PREVIOUS_CONTRACT,ledger),
         "entire physical original247 contract")
    previous=json.loads(old_raw)
    need(len(previous["local_inputs"])+1==247 and set(d["files"])<=set(previous["local_inputs"]),
         "whole previous source census")
    for name,row in d["files"].items():
        before=read(HERE/row["origin"],row["original_sha256"],ledger)
        after=read(HERE/name,row["derived_sha256"],ledger)
        forward=before.decode();inverse=after.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"whole247 forward occurrence "+name)
            forward=forward.replace(edit["before"],edit["after"],edit["count"])
        for edit in reversed(row["edits"]):
            need(inverse.count(edit["after"])==edit["count"],"whole247 inverse occurrence "+name)
            inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
        need(forward.encode()==after and inverse.encode()==before,"both entire source endpoints "+name)
    originals=dict(previous["local_inputs"])
    originals["source-contract.json"]=dict(bytes=len(old_raw),sha256=PREVIOUS_CONTRACT,mode=420)
    for name,row in originals.items():
        origin=("before-unified1524/source-contract.json"if name=="source-contract.json"
                else d["files"][name]["origin"]if name in d["files"]else name)
        raw=read(HERE/origin,row["sha256"],ledger)
        need(raw==read(PREVIOUS_Q/name,row["sha256"],ledger)and len(raw)==row["bytes"]
             and stat.S_IMODE((HERE/origin).stat().st_mode)==stat.S_IMODE((PREVIOUS_Q/name).stat().st_mode)==row["mode"],
             "all247 original complete bytes and modes retained: "+name)
    previous_admit=module(PREVIOUS_Q/"admit.py","where1524_original247_admission",PREVIOUS_ADMIT_SHA,ledger)
    previous_contract,previous_ledger=previous_admit.verify_local(PREVIOUS_CONTRACT)
    need(previous_contract==previous,"original247 admission returns its complete exact contract")
    merge_ledger(ledger,previous_ledger)
    return dict(previous_contract_sha256=PREVIOUS_CONTRACT,complete_source_files=247,
      entire_parent_source_admission=True,native_qualification_transferred=False)
def verify_local(expected_contract_sha256):
    need(ADMISSION_BOUND is True,"own1524 actual SOURCE/cold/full reference custody not yet frozen")
    ledger={};raw=read(HERE/"source-contract.json",expected_contract_sha256,ledger);c=json.loads(raw)
    need(c["schema"]=="heptatorch.where1524.fixed60-qualification-contract.v1","independent fixed60 source contract")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete new source census; no ignored extra files")
    for name,row in c["local_inputs"].items():
        data=read(HERE/name,row["sha256"],ledger)
        need(len(data)==row["bytes"]and stat.S_IMODE((HERE/name).stat().st_mode)==row["mode"],"complete local size/mode "+name)
    need(c["candidate"]==dict(source_sha256=SOURCE,source_contract_sha256=SOURCE_CONTRACT,
         functions=1524,units=29,build_sha256=BUILD,native_sha256=NATIVE),"entire independently built1524 identity")
    need(c["actual_bindings"]==ACTUAL,"whole exact actual SOURCE/cold/reference bindings")
    for domain in("source","cold","reference12"):
        need(type(ACTUAL[domain])is dict and all(value is not None for value in ACTUAL[domain].values()),
             "no unbound actual field in "+domain)
    for record in(ACTUAL["source"],ACTUAL["cold"]):
        need(type(record["job_id"])is str and record["job_id"]and type(record["request"])is dict
             and type(record["stdout_bytes"])is int and record["stdout_bytes"]>0
             and type(record["output_pages"])is int and record["output_pages"]>0,"whole actual process metadata")
    for record in ACTUAL.values():
        for name,value in record.items():
            if name.endswith("sha256"):
                need(type(value)is str and len(value)==64 and all(ch in"0123456789abcdef"for ch in value),
                     "exact non-placeholder whole hash "+name)
    need(c["fixed_reference"]==FIXED_REFERENCE and c["native_scope"]==NATIVE_SCOPE,
         "entire original48 plus separate12 reference and numerical scope")
    need(c["protocol_refusals"]==82 and c["protocol_acceptances"]==1 and c["protocol_commands"]==83
         and c["late_failure_transactions"]==8 and c["protocol_late_failures_included_in_total"]is True
         and c["session_timeout_seconds"]==120 and c["proposed_native_outer_timeout_seconds"]==7200
         and c["batch_success_outputs_max"]==1,"unchanged protocol requests/budgets and one triple per child")
    need(c["native_qualification_transferred"]is False and c["original_full_reference_unchanged"]is True
         and c["additional_reference_unchanged"]is True and c["all17_fields_for_three_inputs_output_aliases_and_survivors"]is True,
         "all complete observable predicates retained with no inherited numeric qualification")
    need(c["mutation_proxy"]==MUTATION_PROXY,"exact physical-bijection proxy on all57 outputs")
    need(c["previous_qualification_contract_sha256"]==PREVIOUS_CONTRACT
         and c["previous_complete_source_files"]==247,"entire actual source predecessor")
    verify_previous_framework(c,ledger)
    return c,ledger
def admit(expected_contract_sha256):
    need(ADMISSION_BOUND is True,"actual own1524 SOURCE/cold and reviewed new qualifier required")
    c,ledger=verify_local(expected_contract_sha256)
    previous=module(PREVIOUS_Q/"admit.py","where1524_complete_previous247_admission",PREVIOUS_ADMIT_SHA,ledger)
    previous_profile,previous_ledger,previous_contract=previous.admit(PREVIOUS_CONTRACT)
    need(previous_contract==json.loads(read(PREVIOUS_Q/"source-contract.json",PREVIOUS_CONTRACT,ledger)),
         "full unmodified predecessor admission result")
    merge_ledger(ledger,previous_ledger)
    sa=ACTUAL["source"];ca=ACTUAL["cold"]
    source=json.loads(read(AUTH,sa["authority_sha256"],ledger))
    cold=json.loads(read(COLD_AUTH,ca["authority_sha256"],ledger))
    for record,expected in((source,sa),(cold,ca)):
        job=expected["job_id"]
        need(set(record)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}
             and record["schema"]=="heptatorch.original-H-authority.v1"and record["job_id"]==job
             and len(record["output_pages_raw"])==expected["output_pages"]and record["request"]==expected["request"],
             "entire actual own original authority and exact request")
        launched=unwrap(record["launch_raw"])
        need(launched["job"]["id"]==job and launched["reused"]is False
             and launched["launch"]["ok"]is True and launched["job"]["launch_state"]=="launched",
             "actual first current SOURCE/cold launch")
        for key in("args","cwd","executable","host","idempotency_key"):
            need(launched["job"][key]==record["request"][key],"whole launch field "+key)
        need(launched["job"]["env_keys"]==sorted(record["request"]["env"]),"whole original environment")
    source_print=authority_pages(source["terminal_raw"],source["output_pages_raw"],sa["job_id"],sa["stdout_bytes"])
    cold_print=authority_pages(cold["terminal_raw"],cold["output_pages_raw"],ca["job_id"],ca["stdout_bytes"])
    source_raw=read(SOURCE_REPORT,sa["report_sha256"],ledger)
    need(source_raw==read(HERE/"evidence/unified1524-source-report.json",sa["report_sha256"],ledger),
         "whole actual physical SOURCE report equals retained original")
    sr=json.loads(source_raw);br=json.loads(read(D/"build.json",BUILD,ledger))
    need(source_print==sr,"all emitted SOURCE fields equal the complete physical report")
    need(sr["schema"]=="heptatorch.unified1524.source-admission-result.v1"
         and sr["status"]=="PASS_UNIFIED1524_COMPLETE_PARENT_BRANCH_INVERSES_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY"
         and sr["source_sha256"]==SOURCE and sr["source_bytes"]==SOURCE_BYTES and sr["functions"]==1524
         and sr["source_contract_sha256"]==SOURCE_CONTRACT and sr["source_files"]==96
         and sr["source_local_inputs"]==95 and sr["source_modes_all_exact"]is True and sr["partition_units"]==29,
         "own exact1524 complete SOURCE population and actual partition")
    need(sr["unchanged_parent_functions"]==1482 and sr["changed_parent_functions"]==SOURCE_CONFIG["changed"]
         and sr["added_functions"]==SOURCE_CONFIG["added"]and sr["complete_parent_inverse"]is True
         and sr["complete_leaf1505_inverse"]is True and sr["complete_where1512_inverse"]is True
         and sr["source_variants"]==97 and sr["source_identity_refusals"]==194
         and sr["retained_parent_variants"]==24 and sr["new_whole_branch_omissions"]==3
         and sr["own_whole_body_variants"]==70 and sr["own_whole_body_identity_refusals"]==140
         and sr["retained_fill_body_variants"]==32 and sr["new_leaf_body_variants"]==17
         and sr["new_where_body_variants"]==21 and sr["complete_typed_parser_diagnostic_roundtrips"]==71
         and sr["AD_view_cases_unimplemented"]==[36,37,38,39]and sr["all_inputs_unchanged"]is True,
         "entire exact three-inverse SOURCE/control scope without numerical promotion")
    for flag in("compiler_executed","native_executed","Torch_executed","reference_executed","HIA_interpreted",
                "old_qualification_transferred","full_HIA_SSA_and_semantics_claimed","full_upstream_contract_qualified"):
        need(sr[flag]is False,"original exact SOURCE-only field "+flag)
    output_names={"source-build-contract.json","source-proof.json","source-controls.json","retained-source-controls.json",
        "function-identities.json","package-source-manifest.json","input-inventory.json","partition/manifest.json",
        "partition/partition.json","aggregate.hepta","parent0433.hepta","source-config.json"}
    need(set(sr["outputs"])==output_names and sr["outputs"]==sa["output_bindings"],
         "all12 complete actual SOURCE output bindings")
    for name,row in sr["outputs"].items():
        path=S/name;need(row["path"]==str(path),"one exact own SOURCE output path")
        measured=file_digest(path,row["sha256"],row["bytes"])
        need(measured["mode"]==row["mode"],"whole output mode")
        need(str(path)not in ledger or ledger[str(path)]==measured,"own SOURCE output identity unchanged")
        ledger[str(path)]=measured
    need(sr["outputs"]["source-proof.json"]["sha256"]==sa["proof_sha256"]
         and sr["outputs"]["input-inventory.json"]["sha256"]==sa["inventory_sha256"],
         "original SOURCE whole proof and input inventory pins")
    physical_proof=json.loads(read(S/"source-proof.json",sa["proof_sha256"],ledger))
    inventory=json.loads(read(S/"input-inventory.json",sa["inventory_sha256"],ledger))
    need(len(inventory)==sa["inventory_files"],"entire original SOURCE final input population")
    sc=json.loads(read(Q/"source-contract.json",SOURCE_CONTRACT,ledger))
    need(sc["schema"]=="heptatorch.unified-leaf-where1524.source-contract.v1"
         and sc["planned_namespace"]==str(Q)and sc["planned_output"]==str(S)
         and sc["source_sha256"]==SOURCE and sc["source_bytes"]==SOURCE_BYTES and sc["functions"]==1524
         and sc["parent_source_sha256"]==SOURCE_CONFIG["parent"]["sha256"]
         and sc["parent_source_bytes"]==SOURCE_CONFIG["parent"]["bytes"]and sc["parent_functions"]==1493
         and sc["changed_parent_functions"]==SOURCE_CONFIG["changed"]and sc["added_functions"]==SOURCE_CONFIG["added"]
         and sc["unchanged_parent_functions"]==1482 and sc["AD_view_cases_unimplemented"]==[36,37,38,39]
         and sc["units_planned"]==29 and sc["whole_body_variants"]==70 and sc["whole_body_identity_refusals"]==140
         and sc["retained_parent_variants"]==24 and sc["new_whole_branch_omissions"]==3
         and sc["parent_and_branch_identity_refusals"]==54 and sc["total_source_variants"]==97
         and sc["total_source_identity_refusals"]==194 and sc["complete_typed_diagnostic_roundtrips"]==71,
         "entire own source contract agrees with the complete actual report")
    for flag in("native_qualification_transferred","native_executed","compiler_executed",
                "reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
        need(sc[flag]is False,"original source contract scope "+flag)
    need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(sc["local_inputs"])|{"source-contract.json"}
         and set(sc["local_inputs"])==set(sc["local_modes"])and len(sc["local_inputs"])+1==96,
         "entire96 production source files with no ignored files")
    for name,pin in sc["local_inputs"].items():
        read(Q/name,pin,ledger)
        need(stat.S_IMODE((Q/name).stat().st_mode)==sc["local_modes"][name],"all exact production source modes")
    candidate=read(D/"runtime.hepta",SOURCE,ledger)
    need(len(candidate)==SOURCE_BYTES and candidate==read(S/"aggregate.hepta",SOURCE,ledger),
         "whole compiled own candidate equals actual complete SOURCE")
    composer=module(Q/"project.py","where1524_exact_combined_source",COMPOSE,ledger)
    unified=composer.verify_source(candidate,bind=lambda p,h=None:read(p,h,ledger))
    need(unified==physical_proof,"entire reconstructed own1524 proof equals the actual original proof")
    need(unified["functions"]==1524 and unified["source_sha256"]==SOURCE and unified["source_bytes"]==SOURCE_BYTES
         and unified["complete_parent_inverse"]is True and unified["complete_leaf1505_inverse"]is True
         and unified["complete_where1512_inverse"]is True and unified["complete_public_entry_unchanged"]is True
         and unified["complete_data_alias_unchanged"]is True and unified["complete_original_fill_numeric_body_unchanged"]is True
         and unified["parent_functions"]==1493 and unified["unchanged_parent_functions"]==1482
         and unified["changed_parent_functions"]==SOURCE_CONFIG["changed"]and unified["added_functions"]==SOURCE_CONFIG["added"]
         and unified["parent_source_sha256"]==SOURCE_CONFIG["parent"]["sha256"]
         and unified["external_call_sites_unchanged"]==57 and len(unified["inputs"])==sa["source_proof_inputs"],
         "whole common/leaf/where proofs, complete call closure and exact own inputs")
    parent=read(Q/"origin/common0433.hepta",SOURCE_CONFIG["parent"]["sha256"],ledger)
    need(composer.recover_parent(candidate,bind=lambda p,h=None:read(p,h,ledger))==parent,
         "entire exact common0433 inverse rechecked")
    old_candidate=read(previous.D/"runtime.hepta",previous.SOURCE,ledger)
    need(old_candidate==read(Q/"history/parent0433/origin/parent1493.hepta",previous.SOURCE,ledger)
         and unified["parent_proof"]["parent_source_sha256"]==previous.SOURCE,
         "entire previously qualified1493 source remains the historical parent, not substituted")
    old_bodies=composer.functions(old_candidate);parent_bodies=composer.functions(parent);new_bodies=composer.functions(candidate)
    need(len(old_bodies)==len(parent_bodies)==1493 and len(new_bodies)==1524
         and list(old_bodies)==list(parent_bodies)
         and list(new_bodies)==list(old_bodies)+SOURCE_CONFIG["added"],
         "all historical/current whole function order")
    need([name for name in old_bodies if old_bodies[name]!=parent_bodies[name]]==["data_alias"],
         "only the previously audited full data_alias branch differs before the combined layer")
    current_changed=[name for name in parent_bodies if parent_bodies[name]!=new_bodies[name]]
    need(current_changed==[name for name in parent_bodies if name in SOURCE_CONFIG["changed"]]
         and set(current_changed)==set(SOURCE_CONFIG["changed"])and len(current_changed)==11
         and sum(parent_bodies[name]==new_bodies[name]for name in parent_bodies)==1482,
         "exact complete11 new common-parent changes and1482 unchanged bodies")
    need(set(name for name in old_bodies if old_bodies[name]!=new_bodies[name])==set(SOURCE_CONFIG["changed"])|{"data_alias"}
         and sum(old_bodies[name]==new_bodies[name]for name in old_bodies)==1481,
         "complete old numeric-image inverse chain remains explicit")
    renamed=new_bodies["rankn_leaf_previous_command"]
    need(renamed.count(b"fn rankn_leaf_previous_command(")==1
         and renamed.replace(b"fn rankn_leaf_previous_command(",b"fn command(",1)==parent_bodies["command"],
         "entire original public163 dispatcher preserved under one name change")
    arena=previous_profile["source_proof"]["complete_descriptor_arena_closure_unchanged"]
    need(arena["functions"]==44 and arena["actual_source_sha256"]==previous.SOURCE,
         "entire original44 arena evidence remains historical and exact")
    # The combined layer changes audited lifecycle/geometry guards. Do not call
    # the historical44-function metadata an unchanged-current-source result.
    unified["complete_previous_descriptor_arena_source_evidence"]=dict(
        historical=arena,current_source_sha256=SOURCE,entire_current_source_inverse_verified=True,
        historical_numeric_qualification_transferred=False,all_current_arena_bodies_unchanged_claimed=False)
    for path,row in physical_proof["inputs"].items():
        raw=read(path,row["sha256"],ledger)
        need(len(raw)==row["bytes"]and path in inventory
             and inventory[path]["bytes"]==row["bytes"]and inventory[path]["sha256"]==row["sha256"]
             and ledger[path]["mode"]==inventory[path]["mode"],
             "every current source-proof input equals its actual whole inventory row")
    cold_summary=json.loads(read(D/"own-controller-report.json",ca["controller_report_sha256"],ledger))
    need(cold_print==cold_summary and cold_summary["status"]==ca["controller_report_status"]
         and cold_summary["source_sha256"]==SOURCE and cold_summary["source_bytes"]==SOURCE_BYTES
         and cold_summary["build_sha256"]==BUILD and cold_summary["native_sha256"]==NATIVE
         and cold_summary["native_bytes"]==br["native_bytes"]==ca["native_bytes"]
         and cold_summary["functions"]==1524 and len(br["units"])==29
         and cold_summary["tool_processes"]==30 and cold_summary["objects_reused"]is False
         and cold_summary["Tensor_executed"]is False and cold_summary["Torch_executed"]is False
         and cold_summary["full_upstream_contract_qualified"]is False,
         "actual own1524 cold result and original scope, never inherited numeric credit")
    cold_bytes=b"".join(bytes.fromhex(unwrap(page)["stdout"]["bytes_hex"])for page in cold["output_pages_raw"])
    build_print=json.loads(cold_bytes.decode().splitlines()[0])
    need(all(br[key]==value for key,value in build_print.items()if key!="runtime_qualified")
         and build_print["runtime_qualified"]is False,"whole original first builder line")
    binder=module(HERE/"build_binding.py","where1524_complete_build",c["local_inputs"]["build_binding.py"]["sha256"],ledger)
    binding=binder.bind_build(D/"build.json",D/"heptatorch")
    need(binding["functions"]==1524 and binding["objects"]==29 and binding["native_sha256"]==NATIVE
         and binding["source_sha256"]==SOURCE and binding["report_sha256"]==BUILD,
         "own actual linked1524 image with every object and process")
    need(read(D/"heptatorch",NATIVE,ledger).startswith(b"\x7fELF")and br["native_bytes"]==ca["native_bytes"],
         "whole exact own native ELF")
    need(len(br["inputs"])==ca["build_input_files"],"all actual current build inputs")
    for path,row in br["inputs"].items():
        data=read(path,row["sha256"],ledger);need(len(data)==row["bytes"],"every original compiler input")
    limits={"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"link_bytes":8388608,
      "object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
      "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
    need(br["limits"]==sr["fixed_limits"]==limits
         and br["stack"]["maximum_path_bytes"]==ca["stack_maximum_path_bytes"]
         and br["stack"]["required_stack_bytes"]==ca["stack_required_bytes"]
         and br["stack"]["reserved_helper_and_startup_bytes"]==4096,"unchanged compiler and actual own stack limits")
    for unit in br["units"]:
        name=unit["name"]
        read(D/(name+".hepta"),unit["source_sha256"],ledger)
        read(D/(name+".o"),unit["object_sha256"],ledger)
        need(read(D/(name+".stderr"),ledger=ledger)==b"","whole empty compiler stderr")
    read(D/"manifest.json",br["manifest_sha256"],ledger)
    processes={p["name"]:p for p in br["processes"]}
    read(D/"link.request.bin",processes["link"]["input_sha256"],ledger)
    need(read(D/"link.stderr",ledger=ledger)==b"","whole empty link stderr")
    for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
        read(D/"toolchain"/name,br[role+"_sha256"],ledger)
    for role,expected in(("source",sa["root_review_sha256"]),("cold",ca["root_review_sha256"])):
        read(HERE/("evidence/unified1524-"+role+"-root-review.json"),expected,ledger)
    profile=dict(source_sha256=SOURCE,functions=1524,native_sha256=NATIVE,source_contract_sha256=SOURCE_CONTRACT,
      build_sha256=BUILD,independent_cold_builds=1,source_proof=unified,build=binding,
      source_authority_sha256=sa["authority_sha256"],cold_authority_sha256=ca["authority_sha256"],
      complete_previous_qualification_contract_sha256=PREVIOUS_CONTRACT,
      entire_previous_admission_profile=previous_profile,
      where60_original48_and_separate12_full_observable_checks=True,
      where1493_native_qualification_transferred=False,fill163_or_leaf164_numerical_qualification_claimed=False)
    return profile,ledger,c
def verify_conversion_reference(c,ledger):
    """Read the complete original153e9 measurement and its own two installed tables."""
    need(ADMISSION_BOUND is True,"own SOURCE/cold and complete new12 custody must be bound")
    ref=REFERENCE12
    raw=read(REF12/"observations.jsonl",ref["observations"]["sha256"],ledger)
    need(len(raw)==ref["observations"]["bytes"],"whole original12 observation stream")
    report_raw=read(REF12/"report.json",ref["report"]["sha256"],ledger)
    need(len(report_raw)==ref["report"]["bytes"],"whole original12 report bytes")
    report=json.loads(report_raw)
    ar=read(HERE/"evidence/reference12-original-H.json",ref["original_H"]["sha256"],ledger)
    need(len(ar)==ref["original_H"]["bytes"],"whole original153e9 six-field authority bytes")
    authority_record=json.loads(ar)
    need(set(authority_record)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}
         and authority_record["schema"]=="heptatorch.actual-authority.raw.v1"
         and authority_record["job_id"]=="1a271a19c16-10ced-153e9"
         and len(authority_record["output_pages_raw"])==1,"exact original153e9 authority and page population")
    request=authority_record["request"];launched=unwrap(authority_record["launch_raw"])
    need(launched["reused"]is False and launched["launch"]["ok"]is True
         and launched["job"]["id"]==authority_record["job_id"]
         and launched["job"]["launch_state"]=="launched","original reference first actual launch")
    for key in("host","executable","args","cwd","idempotency_key"):
        need(launched["job"][key]==request[key],"entire original reference launch "+key)
    need(launched["job"]["env_keys"]==sorted(request["env"])
         and request["timeout_seconds"]==1800 and request["cpu_quota_percent"]==100
         and request["memory_max_bytes"]==4294967296,"whole original reference budget and environment")
    emitted=authority_pages(authority_record["terminal_raw"],authority_record["output_pages_raw"],
                            authority_record["job_id"],13106)
    need(emitted==report,"entire emitted original12 report equals physical report")
    expected_counts={"observed":12,"success":12,"rejected":0,
        "by_operation":{"where.self":{"success":12,"rejected":0}},"by_stage":{"operator":12}}
    need(report["schema"]=="heptatorch.where1512.conversion-layout12.semantic-diagnostic.v1"
         and report["status"]=="PASS_FIXED_SEMANTIC_OBSERVATIONS_ONLY"
         and report["cases"]==12 and report["counts"]==expected_counts
         and report["observations"]==ref["observations"]
         and report["original_parent_oracle_cases_reexecuted"]==0
         and report["source_custody_counts_unchanged"]==[11,12567],
         "exact separate twelve measurement domain, no ancestor reference replay")
    for flag in("candidate_executed","native_executed","full_qualification_matrix","full_upstream_contract_qualified"):
        need(report[flag]is False,"original observation-only flag "+flag)
    for flag in("all_three_inputs_full17_when_constructed","constructor_and_operator_refusals_recorded_separately",
                "independent_input_Version_witnesses","output_alias_mutation_and_interleaved_release",
                "outputs_observed_without_expected_layout_or_initial_version"):
        need(report[flag]is True,"entire original observation predicate "+flag)
    bodies={}
    for item in ref["small_files"]:
        need(item["path"]==str(REF12/item["name"]),"one exact original small-reference path")
        body=read(item["path"],item["sha256"],ledger)
        need(len(body)==item["bytes"]and ledger[item["path"]]["mode"]==item["mode"],
             "whole original small-reference bytes and mode "+item["name"])
        bodies[item["name"]]=body
    source_inputs=json.loads(bodies["source-input-manifest.json"])
    need(len(source_inputs)==42 and len({row["snapshot"]for row in source_inputs.values()})==34,
         "all42 premeasurement source bindings and34 complete immutable snapshots")
    for path,row in source_inputs.items():
        need(set(row)=={"bytes","mode","sha256","snapshot"}and Path(path).is_absolute()
             and row["snapshot"]=="source-inputs/"+row["sha256"]+".bin",
             "exact complete original source snapshot identity")
        body=read(REF12/row["snapshot"],row["sha256"],ledger)
        need(len(body)==row["bytes"],"whole original source snapshot "+path)
    inputs=json.loads(bodies["reference-capsule/reference-inputs.json"])
    provenance=json.loads(bodies["oracle-provenance.json"])
    need(inputs["original_provenance"]==provenance
         and inputs["original_eleven_checks_recomputed"]is True
         and inputs["full_installation_provenance_verified"]is True
         and inputs["production_oracle_qualified"]is True
         and inputs["local_observed_oracle"]is False
         and inputs["metadata_error"]is None and inputs["missing_inputs"]==[],
         "original frozen wheel provenance without a new Torch import")
    eleven=report["custody"]["original_eleven_checks"]
    need(type(eleven)is dict and len(eleven)==11 and all(value is True for value in eleven.values())
         and eleven==inputs["checks"]==provenance["checks"]
         and provenance["status"]=="PASS"and provenance["metadata_error"]is None,
         "all original eleven custody predicates and complete agreement")
    anchor_raw=read(HERE/"reference/conversion12/official-wheel-members.json",
                    ref["official_member_anchor"]["sha256"],ledger)
    need(len(anchor_raw)==ref["official_member_anchor"]["bytes"],"entire original official wheel member anchor")
    anchor=json.loads(anchor_raw)
    need(anchor["schema"]=="heptatorch.pinned-pytorch-wheel-members.v1"
         and anchor["wheel"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
         and anchor["wheel"]["bytes"]==209530490
         and anchor["member_count"]==13337 and anchor["file_count"]==12568,
         "exact original official CPU wheel and full member population")
    excluded=anchor["dist_info"]+"/RECORD"
    members={name:row for name,row in anchor["members"].items()if row["kind"]=="file"and name!=excluded}
    need(len(members)==12567 and sum(row["bytes"]for row in members.values())==751277549,
         "all original official12567 file payloads excluding only regenerated RECORD")
    tables=[]
    schema={"schema","actual_process","dist_info","distribution_root","maps","members",
            "official_member_anchor_sha256","official_wheel_sha256","snapshot_role"}
    pool=B/"parallel-v3/oracle";distribution=str(pool/"lib/python3.12/site-packages")
    for label,item in zip(("before","after"),ref["installed_tables"]):
        path=REF12/"reference-capsule"/("installed-"+label+".json")
        need(item["path"]==str(path),"exact current153e9 table path, never another measurement's inode")
        body=read(path,item["sha256"],ledger)
        measured=ledger[str(path)];identity=measured["physical_metadata"]
        need(len(body)==item["bytes"]and measured["mode"]==item["mode"]==384
             and identity[6]==1
             and ":".join(str(identity[i])for i in(0,1,2,4,5))==item["version"],
             "exact original153e9 whole table bytes/mode/singlelink/version")
        table=json.loads(body);need(set(table)==schema,"complete installed table schema")
        need(table["distribution_root"]==distribution
             and table["dist_info"]==distribution+"/"+anchor["dist_info"]
             and table["official_member_anchor_sha256"]==ref["official_member_anchor"]["sha256"]
             and table["official_wheel_sha256"]==anchor["wheel"]["sha256"],
             "whole original wheel/distribution identity")
        need(set(table["members"])==set(members),"all exact12567 original member names")
        for name,row in table["members"].items():
            fixed=members[name]
            need(set(row)=={"bytes","device","inode","mode","path","sha256"}
                 and row["bytes"]==fixed["bytes"]and row["sha256"]==fixed["sha256"]
                 and row["mode"]==(fixed["mode"]&~0o22)
                 and row["path"]==distribution+"/"+name
                 and type(row["device"])is int and row["device"]>=0
                 and type(row["inode"])is int and row["inode"]>0,
                 "all six original member fields and lossless original identities")
        maps_name="installed-"+label+".maps";maps=bodies["reference-capsule/"+maps_name]
        need(table["maps"]==dict(path=maps_name,bytes=len(maps),sha256=sha(maps)),
             "whole original maps text bound by the same table")
        tables.append(table)
    before,after=tables
    need(all(before[key]==after[key]for key in schema if key!="maps"),
         "entire before/after original installed snapshots and process identities unchanged")
    process=before["actual_process"]
    need(process==inputs["actual_process"]and process["argv"]==[request["executable"]]+request["args"]
         and process["cwd"]==request["cwd"]
         and process["environment"]["HEPTA_RUNTIME_JOB_ID"]==authority_record["job_id"],
         "same original measurement process and complete exact argv")
    for key,value in request["env"].items():
        need(process["environment"][key]==value,"all original explicit reference environment")
    need(process["python"]==dict(path=str(pool/"bin/python"),bytes=31062600,mode=493,
         sha256="4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"),
         "same original official Python image")
    script=process["script"];need(script["path"]in source_inputs,"original observed script in premeasurement inputs")
    original_script=source_inputs[script["path"]]
    need(script["bytes"]==original_script["bytes"]==17887 and script["mode"]==original_script["mode"]==384
         and script["sha256"]==original_script["sha256"]==report["diagnostic_script_sha256"]
         and report["diagnostic_script_sha256"]=="0d89169d6d35622859b6d7f73ad1aecace5e8b46a4204d4d693ff0316ab11c12",
         "whole original measured observer source")
    need(report["custody"]["installed_before_members"]==report["custody"]["installed_after_members"]==12567,
         "complete original installed populations")
    semantic=read(HERE/"evidence/reference12-semantic-root-review.json",
                  ref["root_semantic_review"]["sha256"],ledger)
    need(len(semantic)==ref["root_semantic_review"]["bytes"],"whole independent original12 semantic root review")
    read(HERE/"evidence/reference12-complete-custody-root-review.json",
         ACTUAL["reference12"]["whole_installed_custody_root_sha256"],ledger)
    return dict(schema="heptatorch.where60.complete-original12-reference-admission.v1",
      original_reference_job=authority_record["job_id"],observations=ref["observations"],
      report=ref["report"],counts=report["counts"],source_inputs=42,unique_source_snapshots=34,
      installed_tables=2,installed_bytes=sum(item["bytes"]for item in ref["installed_tables"]),
      official_member_files_each=12567,official_member_bytes_each=751277549,
      original_eleven_checks=11,whole_before_after_identities_equal=True,
      original_reference_reexecuted=False,native_qualification_transferred=False),raw

def reference_binding(c,ledger):
    global cases
    cases=module(HERE/"cases.py","where60_original_reversible_dual_projection",CASES_SHA,ledger)
    raw=read(REF/"observations.jsonl",OBS_SHA,ledger)
    need(len(raw)==OBS_BYTES,"entire unchanged original48 observation stream")
    conversion,conversion_raw=verify_conversion_reference(c,ledger)
    # Both immutable corpora keep their original full records and indices.
    # Only the explicit reversible adapter maps new12 to native indices48..59.
    bound=cases.bind(raw,conversion_raw,verify_observation=False)
    expected_plan=json.loads(read(HERE/"fixed60-scope-plan.json",
        c["local_inputs"]["fixed60-scope-plan.json"]["sha256"],ledger))
    need(bound["plan"]==expected_plan["plan"]and bound["entries"]==expected_plan["entries"]
         and bound["origins"]==expected_plan["origins"]
         and bound["measured_reference_counts"]==expected_plan["measured_reference_counts"],
         "all60 original/projection/scope/origin bindings without changing either source corpus")
    previous=cases.bind_previous48(raw,verify_observation=False)
    previous_plan=json.loads(read(HERE/"fixed48-scope-plan.json",
        c["local_inputs"]["fixed48-scope-plan.json"]["sha256"],ledger))
    need(previous["plan"]==previous_plan["plan"]and previous["entries"]==previous_plan["entries"]
         and bound["original"][:48]==previous["original"]
         and bound["projected"][:48]==previous["projected"]
         and bound["entries"][:48]==previous["entries"]
         and bound["plan"]["original48_plan"]==previous["plan"],
         "all original48 whole reference/adaptation/ordering checks remain exact")
    original_report=json.loads(read(REF/"report.json",REF_REPORT,ledger))
    need(original_report["counts"]=={"observed":48,"success":45,"rejected":3,
         "by_operation":{"where.self":{"success":45,"rejected":3}},"by_stage":{"construction:condition":1,"operator":47}},
         "original45 successes/two operator refusals/one constructor refusal remain unchanged")
    return dict(schema="heptatorch.where60.fixed-dual-reference-binding.v1",
      original48=dict(observations_sha256=OBS_SHA,observations_bytes=OBS_BYTES,
          report_sha256=REF_REPORT,counts=original_report["counts"]),
      conversion12=conversion,scope_plan=bound["plan"],
      all48_original_rows_retained=True,all12_original_rows_retained=True,
      all60_upstream_compatible=False,full_upstream_contract_qualified=False,
      native_qualification_transferred=False),bound
def finish_inputs(ledger):
    for path,row in ledger.items():need(file_digest(path,row["sha256"],row["bytes"])==row,"all bound bytes and physical metadata unchanged")
