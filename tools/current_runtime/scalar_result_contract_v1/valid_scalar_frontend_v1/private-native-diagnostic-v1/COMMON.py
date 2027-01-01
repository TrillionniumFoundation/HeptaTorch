#!/usr/bin/env python3
"""Frozen input admission shared by isolated private diagnostic controls."""
import gzip,hashlib,importlib.util,json,os,re,stat,struct,sys,zlib
from pathlib import Path
PINS={
  "PARENT_COMPONENT.hepta": {
    "bytes": 30825,
    "sha256": "2c713efbc74edc7d747233eb891a98ae482c254c650496ec3f14172f4665d14c",
    "sha1": "adf74848d15bc2522c04534180ea33de91ecf1bf",
    "git_blob_sha": "ba4dfe79e2a6224a6e34656db11382226429ddea"
  },
  "PRIVATE_DIAGNOSTIC_FUNCTIONS.hepta": {
    "bytes": 7759,
    "sha256": "cfd11ac57a32ea5a7466a4a20a9f64df8fc4f7ce33cea03e6c415e04a38578ce",
    "sha1": "6435034c56edf504015381202a92bc590dcf3152",
    "git_blob_sha": "d4dc7da98f96dbab0fcec7f0bb8a3ac25675f212"
  },
  "DIAGNOSTIC_AGGREGATE.hepta": {
    "bytes": 38582,
    "sha256": "ab78e8cb944552fa9c3761e8ffd59422e3d62ca5e37e2990d2b5ec8d981e46ff",
    "sha1": "3bfd23b89c5b516161cb52704c1573e9ea3bf5f4",
    "git_blob_sha": "bceec656eff010273898936feac1d1276421d4d1"
  },
  "DIAGNOSTIC_UNIT.hepta": {
    "bytes": 39328,
    "sha256": "2e2e00e1ffffef8a223fbe0ac27c7521fa8cd49842058998aeeb99305749cccf",
    "sha1": "4be0f5f80d1df6ea7a3319cf6edb8b1fcf5c1cec",
    "git_blob_sha": "ffec2a7541596be3401dda55884bcbe222f9189e"
  },
  "COMPLETE_SOURCE_COMPOSITION.json": {
    "bytes": 125943,
    "sha256": "f4fcf1d0213679801a485a4ac91b6f438b1c4a0a9b6f6c7474226e31559f97a2",
    "sha1": "03e260634fa31e758f4cfb44f4ab8415e3e3e7a9",
    "git_blob_sha": "caf1bcdeca51107304469a37dd327ceab81fac20"
  },
  "SPEC.json": {
    "bytes": 6758,
    "sha256": "2b94fa5fece6bcdef88616b931661a1755379d5e8c7a9ba24d4112d115dbc97a",
    "sha1": "0ea92cfc5c8d8f03d0cb7bca6403aa0dd6df3579",
    "git_blob_sha": "6876928e0ed3f8c0da5227c852e0f2e84fc8ed2c"
  },
  "ORIGINAL_OWNER_ABI_SOURCE.hepta": {
    "bytes": 47552,
    "sha256": "fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb",
    "sha1": "f693412b98511316e3d95e758255b8981b51324e",
    "git_blob_sha": "8eb54d4cfcfb89a494e3bb20eff74fcddc41e9da"
  },
  "ORIGINAL_INSPECTOR.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",
    "sha1": "b9738d1d0f3e03d17a7c3174b9a8f5045e033cfa",
    "git_blob_sha": "1212da145674c3dd3f2afcd319d02a38b5cf9bc6"
  },
  "parent-component/PARENT_MODEL_CONTROLLER.py": {
    "bytes": 34602,
    "sha256": "e23bb9d8a53039d1320d3ccb12df18e40b8e2873f8f391c00b6997ea957aeac6",
    "sha1": "97be004700ecee76cbe001d59e31449d6b9f38b4",
    "git_blob_sha": "c7b6004cd3ea55eeb91616f0d334dd75dc0fb3fa"
  },
  "parent-component/TYPEMETA_SCALAR_PAIR_PROJECTION.hepta": {
    "bytes": 30825,
    "sha256": "2c713efbc74edc7d747233eb891a98ae482c254c650496ec3f14172f4665d14c",
    "sha1": "adf74848d15bc2522c04534180ea33de91ecf1bf",
    "git_blob_sha": "ba4dfe79e2a6224a6e34656db11382226429ddea"
  },
  "parent-component/COMPLETE_SOURCE_COMPOSITION.json": {
    "bytes": 65913,
    "sha256": "e3939f71e6cb6db8570d361e4d8e3f95b79c51f5834da414e1548372d49558d4",
    "sha1": "1b045576a75d5084b038376048343e6824dd3497",
    "git_blob_sha": "aa0529d8fb96caa0bc640cb199e4864be5d94f47"
  },
  "parent-component/ORIGINAL_VALUE_CLOSURE.hepta": {
    "bytes": 19512,
    "sha256": "5f6bc4948c8d6c5eb25f48f48250c98f5d80084cda1ca7e40ee66676b1f51b99",
    "sha1": "b7c41fe70cfbf4d4b5d321822320fb5dfd355551",
    "git_blob_sha": "ef9d80723532c47ac209acbb6d5596a0cbcf42cf"
  },
  "parent-component/ORIGINAL_TYPEMETA_PROJECTION_V2.hepta": {
    "bytes": 6280,
    "sha256": "501147d1b9815de7b4e7e3ae26938c4716506fa7b1eaa8b4eca67bf2f0d67292",
    "sha1": "16ebd7c196e98a8ae0783d07b02a6ec5f8916fdf",
    "git_blob_sha": "e1184a7376b0103c7b3f95cea066cd08c09e16a4"
  },
  "parent-component/SOURCE_INPUTS.json": {
    "bytes": 123491,
    "sha256": "82ed3db264be1fee5d6323321b485fcf6e66bc03e0fdb26d2e30aa86bb927519",
    "sha1": "5d647f087f70f8ecd42cebb697057357b2baa96a",
    "git_blob_sha": "90b3238cb131f51eb4bd12d5aa23956fc24f3e6f"
  },
  "parent-component/SOURCE_BINDINGS.json": {
    "bytes": 4887,
    "sha256": "7bd5e0ce8b3be8e9458d6f293bff68345f567eda09eb0b35653be2f48bdca962",
    "sha1": "8d18690a7216fd7da68284a0acf77341a0a43aba",
    "git_blob_sha": "3d084998e5318fa3ea838dd7e381221555869237"
  },
  "parent-component/ORIGINAL_VM.py": {
    "bytes": 27185,
    "sha256": "7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045",
    "sha1": "c6134e33dce007debc9ae52c511bc6aff2920d6a",
    "git_blob_sha": "3f8925cde57c5c236cfe4401269bc2e3b47f8529"
  },
  "parent-component/ORIGINAL_ABSTRACT_CONTROLLER.py": {
    "bytes": 19112,
    "sha256": "fd5fe581e610935634b244059d67ead6d350588db3709ec7d7a761b392a66e8d",
    "sha1": "0cdc9b35ddc1611744456201a1d0f05e079bc21f",
    "git_blob_sha": "404ef8975311d6c828907098a753714926bd66ff"
  },
  "parent-component/RUN_ISOLATED_DIAGNOSTIC.py": {
    "bytes": 2335,
    "sha256": "3258c3f5b50cfe208066e6fc4160816445c833758c3098214310870d890f8c59",
    "sha1": "cbf44e33f03e7be4e53405d77a6e5d4695121b64",
    "git_blob_sha": "77f9a3fa2e3ba200ba5086a2567a8101df3e51ca"
  },
  "parent-component/ORIGINAL_BUILDER.py": {
    "bytes": 18797,
    "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",
    "sha1": "6c9bd209d7b6ce8ae30dc0185591f4d9b8100040",
    "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"
  },
  "parent-component/ORIGINAL_DECLARATIONS.py": {
    "bytes": 6089,
    "sha256": "327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3",
    "sha1": "db6edd281996f7bf4a3e02c722925b90221954aa",
    "git_blob_sha": "8d4089e6c2ff3300a217c3f05368781e454b7d10"
  },
  "parent-component/ORIGINAL_CFG.py": {
    "bytes": 7827,
    "sha256": "ffdb77de03e9f1c25380d86dfe10fae242b5ce4b5fe7a9a3444b7c6df81940fd",
    "sha1": "f846be3f345bdc7e95c30223dc92f87b8c03fafd",
    "git_blob_sha": "6ba5d36b3aa366c1807739e05bed38e513ae25e9"
  },
  "parent-component/ORIGINAL_SSA.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7",
    "sha1": "136239c71e9f2f3b96b2d7f900610408b95e96a8",
    "git_blob_sha": "fdd8acf28fee1fcdbda103a949219073e50695b4"
  }
}
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
MASK=(1<<64)-1
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(raw):
 def unique(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=unique)
def ver(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(path,want=None):
 path=path.absolute();need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary input path")
 with path.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input");raw=f.read();b=os.fstat(f.fileno())
 need(ver(a)==ver(b)==ver(path.stat())and len(raw)==a.st_size,"whole stable input read")
 if want is not None:
  need(pin(raw)=={k:want[k]for k in("bytes","sha256")},"whole input digest "+str(path))
  if "git_blob_sha"in want:need(git(raw)==want["git_blob_sha"],"whole input Git body")
 return raw
def put(path,raw):
 need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary output path");path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(path)==raw,"whole new output readback");return pin(raw)
def emit(path,value):return put(path,enc(value))
def module(raw,path,name):
 spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),"exec"),obj.__dict__);return obj
def all_inputs(root):
 rows={}
 for name,w in PINS.items():rows[name]=read(root/name,w)
 return rows
def sources(root):
 inputs=all_inputs(root);parentroot=root/"parent-component";old={n:inputs["parent-component/"+n]for n in (p.split("/",1)[1]for p in PINS if p.startswith("parent-component/")and p!="parent-component/PARENT_MODEL_CONTROLLER.py")}
 O=module(inputs["parent-component/PARENT_MODEL_CONTROLLER.py"],parentroot/"PARENT_MODEL_CONTROLLER.py","original_typemeta_pair_model")
 need(O.PINS=={n:PINS["parent-component/"+n]for n in O.PINS},"all original parent model pins")
 need(O.full_inputs(parentroot)=={n:old[n]for n in O.PINS},"original parent complete source inputs")
 B=module(old["ORIGINAL_BUILDER.py"],parentroot/"ORIGINAL_BUILDER.py","fixed_private_source_builder")
 DU=module(old["ORIGINAL_DECLARATIONS.py"],parentroot/"ORIGINAL_DECLARATIONS.py","fixed_private_declarations")
 CFG=module(old["ORIGINAL_CFG.py"],parentroot/"ORIGINAL_CFG.py","fixed_private_CFG")
 SSA=module(old["ORIGINAL_SSA.py"],parentroot/"ORIGINAL_SSA.py","fixed_private_SSA")
 M=module(old["ORIGINAL_VM.py"],parentroot/"ORIGINAL_VM.py","fixed_private_original_VM")
 T=module(old["ORIGINAL_ABSTRACT_CONTROLLER.py"],parentroot/"ORIGINAL_ABSTRACT_CONTROLLER.py","fixed_private_type_intervals")
 need(B.LIMITS==LIMITS==parse(inputs["SPEC.json"])["original14_limits"],"all original fourteen caps")
 parent=inputs["PARENT_COMPONENT.hepta"];aggregate=inputs["DIAGNOSTIC_AGGREGATE.hepta"];unit=inputs["DIAGNOSTIC_UNIT.hepta"]
 need(parent==old["TYPEMETA_SCALAR_PAIR_PROJECTION.hepta"],"whole original23 component")
 parent_admission=O.original_admission(old,parentroot,parent)
 before=B.parse_source(parent);after=B.parse_source(aggregate);up=B.parse_source(unit,unit=True)
 need(len(before["definitions"])==23 and len(after["definitions"])==27,"all23 plus four private bodies")
 need(all(after["definitions"].get(n)==body for n,body in before["definitions"].items()),"every original body byte identical")
 need(after["definitions"]==up["definitions"]and up["imports"]=={}and set(up["exports"])==set(after["definitions"]),"complete closed exported unit")
 owner=B.parse_source(inputs["ORIGINAL_OWNER_ABI_SOURCE.hepta"],unit=True)
 need(after["signatures"]["step"]==owner["signatures"]["step"],"original complete four-buffer two-result entry ABI")
 relation=parse(inputs["COMPLETE_SOURCE_COMPOSITION.json"])
 need(relation["parent"]["whole_utf8"].encode()==parent and relation["new_aggregate"]["whole_utf8"].encode()==aggregate and relation["new_unit"]["whole_utf8"].encode()==unit,"all whole composition endpoints")
 oldhead=relation["header_before"].encode();newhead=relation["header_after"].encode();added=relation["complete_added_functions_utf8"].encode()
 need(aggregate==newhead+parent[len(oldhead):]+added and oldhead+aggregate[len(newhead):-len(added)]==parent,"complete aggregate forward/reverse")
 exp=b"exports("+",".join(after["definitions"]).encode()+b")\n"
 need(unit==newhead+exp+aggregate[len(newhead):],"complete unit forward/reverse")
 mutable=after["definitions"]["typemeta_diag_load_mut_word_v1"]
 need(mutable.replace(b"fn typemeta_diag_load_mut_word_v1(",b"fn getr(").replace(b":mutbuf",b":readbuf")==before["definitions"]["getr"],"entire original read algorithm specialized only by name/borrow type")
 rows=[]
 for name,body in after["definitions"].items():
  d=DU.inspect_function(body);c=CFG.inspect(body);s=SSA.highest_slot(body)
  need(d["status"]=="PASS_UNIQUE_DECLARATIONS"and not c["unreachable"]and s<=2047,"original complete source predicates "+name)
  rows.append(dict(name=name,body=pin(body),declarations=d,CFG=CFG.summary(c),highest_slot=s,signature=[[x.decode()for x in component]for component in after["signatures"][name]]))
 F=M.parse(aggregate.decode())
 need(len(F)==27 and aggregate.split(b"\n",1)[1]==b"".join(f["text"].encode()for f in F.values()),"complete27 original parser roundtrip")
 promotion,cpp=O.source_semantics(old)
 report=dict(status="PASS_ORIGINAL_PRIVATE_DIAGNOSTIC_SOURCE_GATES",all_inputs=PINS,source=pin(aggregate),unit=pin(unit),all_original23_bodies_byte_identical=True,source_counts={k:after[k]for k in("functions","blocks","instructions")},unit_counts={k:up[k]for k in("functions","blocks","instructions")},original14_limits=LIMITS,all27_complete_functions=rows,complete_parent_source_admission=parent_admission,original_step_signature=[[x.decode()for x in c]for c in after["signatures"]["step"]],mutable_word_algorithm_full_inverse=True,production_changed=False,native_executed=False,full_Cpp_qualification=False)
 return inputs,O,M,T,F,promotion,cpp,report
def complete_gzip(path,want):
 raw=read(path,want["compressed"]);need(len(raw)<=33554432,"proof compressed32MiB cap")
 d=zlib.decompressobj(16+zlib.MAX_WBITS);h=hashlib.sha256();count=0;lines=0;pending=b"";kinds={};first=None;last=None
 def consume(block):
  nonlocal count,lines,pending,first,last
  count+=len(block);need(count<=268435456,"proof decoded256MiB cap");h.update(block);pending+=block
  while b"\n"in pending:
   row,pending=pending.split(b"\n",1);need(len(row)<=1048576,"bounded complete proof row");v=parse(row);need(isinstance(v,dict),"proof object")
   kind=v.get("kind");kinds[kind]=kinds.get(kind,0)+1
   if first is None:first=v
   last=v;lines+=1
  need(len(pending)<=1048576,"bounded incomplete row")
 for start in range(0,len(raw),65536):
  data=raw[start:start+65536]
  while True:
   block=d.decompress(data,65536);data=d.unconsumed_tail;consume(block)
   if not data and len(block)<65536:break
 tail=d.flush(65536);need(not tail,"all bounded proof bytes already consumed")
 need(d.eof and not d.unused_data and not d.unconsumed_tail and not pending,"single complete gzip CRC EOF and complete rows")
 need({"bytes":count,"sha256":h.hexdigest()}==want["decoded"]and lines==want["complete_rows"],"whole exact decoded proof identity/population")
 return dict(compressed=pin(raw),decoded=dict(bytes=count,sha256=h.hexdigest()),complete_rows=lines,kinds=kinds,first=first,last=last,single_stream_CRC_EOF=True)
def parent_proof(root):
 model=root/"actual-model-v2";process=root/"actual-process-v2"
 read(root/"CHECK_COMPLETE_SOURCE_MODEL_V2.py",dict(bytes=34602,sha256="e23bb9d8a53039d1320d3ccb12df18e40b8e2873f8f391c00b6997ea957aeac6"))
 requested=parse(read(root/"REQUEST_V2.json",dict(bytes=659,sha256="393918d114ad1b97a74b5a4ebd386c77f75a8c629a98d54121c8a25c14d523bb")))
 request_record_raw=read(process/"REQUEST.json");request_record=parse(request_record_raw)
 need(set(request_record)==set(requested)|{"executable_realpath","executable","launcher"}and {k:request_record[k]for k in requested}==requested,"whole original augmented launch request")
 expected_executable=dict(bytes=13363368,sha256="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")
 need(request_record["executable"]==expected_executable and Path(request_record["executable_realpath"]).is_absolute(),"original actual executable identity")
 need(request_record["launcher"]=={"bytes":2335,"sha256":"3258c3f5b50cfe208066e6fc4160816445c833758c3098214310870d890f8c59"},"whole original launcher identity")
 stdout=read(process/"stdout.bin",dict(bytes=3802,sha256="b018cf87750e39d86d7213e67a3b7754acfae629cefe0bd92456f19e8e957db2"))
 need(read(process/"stderr.bin")==b"","original actual parent stderr empty")
 report_raw=read(model/"REPORT.json");report=parse(report_raw);need(parse(stdout)==report,"actual full parent stdout/report same value")
 need(report["status"]=="PASS_ISOLATED_TYPEMETA_SCALAR_PAIR_SOURCE_MODELS_ONLY","actual complete original model status")
 need(report["actual_executed_controller"]==dict(bytes=34602,sha256="e23bb9d8a53039d1320d3ccb12df18e40b8e2873f8f391c00b6997ea957aeac6"),"actual parent execution source")
 for k,v in {"CPU_seconds":90,"alarm_seconds":120,"outer_seconds":150,"address_space_bytes":268435456,"nice":19}.items():need(report[k]==v,"original actual source-model resources "+k)
 for k,v in {"abstract_regions":16524,"original_promotion_rows":2304,"complete_state_backed_rows":11664,"buffer_boundary_rows":31,"additional_projection_boundary_rows":4374,"actual_semantic_mutants_rejected":9}.items():need(report[k]==v,"whole original population "+k)
 for name,key in [("ORIGINAL_SOURCE_ADMISSION.json","original_source_admission"),("COMPLETE_DIRECT_SOURCE_RELATIONS.json","complete_direct_source_relations"),("COMPLETE_ACTUAL_MUTANTS.json","complete_mutants")]:read(model/name,report[key])
 complete=complete_gzip(model/"COMPLETE_PROOF.jsonl.gz",report["complete_proof"])
 for kind,n in {"whole_pair_region":16524,"complete48_promotion_source_join":2304,"complete_state_backed_source_case":11664,"complete_buffer_boundary":31,"additional_projection_boundary_only":4374,"complete_actual_semantic_mutant":9}.items():need(complete["kinds"].get(kind)==n,"every original complete proof row family "+kind)
 need(complete["first"]["kind"]=="complete_input_and_scope"and complete["last"]["kind"]=="complete_scope_and_counts","full original certificate boundaries")
 terminal=parse(read(process/"TERMINAL.json"));need(terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["process_reaped"]and terminal["process_group_gone"]and not terminal["timed_out"],"same original completed parent process")
 need(terminal["pid"]==3 and terminal["elapsed_seconds"]==16.92424062200007 and terminal["stdout"]==pin(stdout),"original measured terminal identity")
 need(terminal["executable_before"]==terminal["executable_after"]==expected_executable and terminal["aggregate_resource_admission"]is False,"original executable before/after and diagnostic scope")
 return dict(status="PASS_WHOLE_ORIGINAL_PARENT_PROOF_CUSTODY",report=pin(report_raw),stdout=pin(stdout),augmented_request=pin(request_record_raw),terminal=terminal,complete_proof=complete,model_only=True,native_qualification=False)
