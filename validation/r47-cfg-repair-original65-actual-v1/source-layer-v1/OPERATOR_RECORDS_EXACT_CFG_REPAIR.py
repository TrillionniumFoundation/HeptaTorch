"""Read complete genuine local cgroup receipts; never fabricate H jobs or execute native."""
import hashlib,json,pathlib,re
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def properties(raw):
 rows=raw.splitlines();out={}
 for row in rows:
  need("="in row,"complete systemd property line")
  k,v=row.split("=",1);need(k not in out,"unique systemd property");out[k]=v
 return out
def seconds(text):
 units={"us":0.000001,"ms":0.001,"s":1,"min":60,"h":3600,"d":86400}
 rows=re.findall(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)",text)
 need(rows and "".join(n+u for n,u in rows)==text.replace(" ",""),"complete systemd duration")
 return sum(float(n)*units[u]for n,u in rows)
def verify(read,declaration,expected):
 Rraw=read(declaration["receipt"]);R=json.loads(Rraw)
 source_schema=R["schema"]=="r47.c188.actual-local-source-stage.v1"
 need(source_schema or R["schema"]=="r47.original318.actual-local-task.v1","explicit genuine local receipt schema")
 kind="source"if source_schema else R["task_kind"]
 need(kind==expected["task_kind"]and kind in("source","cold","native318"),"exact local task kind")
 resources={"source":(180,2147483648),"cold":(600,4294967296),"native318":(1200,4294967296)}
 timeout,memory=resources[kind]
 need((expected["timeout_seconds"],expected["memory_max_bytes"])==(timeout,memory),"unchanged original task resources")
 need(R["timeout_seconds"]==timeout and R["memory_max_bytes"]==memory,"actual receipt resources")
 need(R["new_local_execution"]is True and R["GitHub_execution"]is False and R["old_H_job_replayed"]is False,"genuine new operator scope")
 need(not any(k in R for k in("job_id","launch_nonce","six","witness")),"do not fabricate historical H identity")
 required=("request","launch","unit_before","unit_after","stdout","stderr","observed_cgroup")
 need(all(R.get(k)is not None for k in required),"all actual local record files exist")
 raw={k:read(R[k])for k in required};Q=json.loads(raw["request"]);L=json.loads(raw["launch"]);O=json.loads(raw["observed_cgroup"])
 before=json.loads(raw["unit_before"]);after=json.loads(raw["unit_after"])
 request_schema="r47.c188.local-source-stage-request.v1"if source_schema else"r47.original318.local-task-request.v1"
 observed_schema="r47.c188.local-source-observed-cgroup.v1"if source_schema else"r47.original318.local-task-observed-cgroup.v1"
 need(Q["schema"]==request_schema and O["schema"]==observed_schema,"explicit original/new local schemas")
 need(Q["new_local_execution"]is True and Q["GitHub_execution"]is False and Q["historical_H_job_restarted"]is False,"request scope")
 if not source_schema:need(Q["task_kind"]==kind and O["task_kind"]==kind,"observed exact task kind")
 for field in("command","cwd","timeout_seconds","memory_max_bytes"):
  need(Q[field]==R[field]==expected[field],"exact declared/actual "+field)
 unit=Q["unit"];need(re.fullmatch(r"[A-Za-z0-9_.-]+\.service",unit)and unit==R["unit"]==O["unit"],"one explicit local unit")
 if "unit"in expected:need(unit==expected["unit"],"frozen expected unit")
 need(Q["env"]==expected["env"],"original command environment")
 need(O["uid"]==Q["uid"]and O["gid"]==Q["gid"]and type(O["pid"])is int and O["pid"]>0,"actual account/process")
 need(O["actual_command"]==Q["command"]and O["cwd"]==Q["cwd"]and O["request"]==pin(raw["request"]),"observation binds full request")
 need(O["new_local_execution"]is True and O["GitHub_execution"]is False and O["old_H_job_replayed"]is False,"observation scope")
 need(re.fullmatch(r"[0-9a-f-]{36}",O["boot_id"])and type(O["observed_time_ns"])is int and O["observed_time_ns"]>0,"actual boot/time")
 observer=declaration["observer"]
 observer_pin={"bytes":4251,"sha256":"dce282c3d5cf4eb871511ea4c8b8b8b2e2c8278325f8fad0203daeb95e8ee653"}if source_schema else{"bytes":7160,"sha256":"b1d513a7ed74894776c28d4f483fd93f58822ba5e118f3461c95f7ac40a8445f"}
 need(pin(read(observer))==ident(observer)==observer_pin,"complete fixed observer source")
 controller=read(expected["controller"]);command=Q["command"]
 if source_schema:
  need(command[:4]==["/usr/bin/python3","-I","-S","-B"]and command[4]==expected["controller"]["path"],"exact source script execution")
  need(Q["source_script"]==pin(controller),"source script complete identity")
 else:
  need(command[1:4]==["-I","-S","-B"]and Q["controller"]==expected["controller"],"exact isolated controller")
  need(Q["execution_mode"]==expected["execution_mode"]and Q["interpreter"]==expected["interpreter"],"explicit original execution interface")
  read(Q["interpreter"])
  need(command[0]==Q["interpreter_invocation_path"]==O["interpreter_invocation_path"]and O["resolved_interpreter"]==Q["interpreter"],"exact invocation and observed resolved interpreter")
  need(Q["original_launch"]==expected["original_launch"]==O["original_launch"]and Q["controller"]==O["controller"],"original complete launch/controller custody")
  original=json.loads(read(Q["original_launch"]))
  need(command==[original["executable"],*original["args"]]and Q["cwd"]==original["cwd"]and Q["env"]==original["env"],"whole original command/cwd/env")
  need(original["timeout_seconds"]==timeout and original["memory_max_bytes"]==memory and original.get("nice",0)==0 and original.get("cpu_quota_percent")is None,"whole original resource declaration")
  if kind=="cold":
   need(Q["execution_mode"]=="code"and len(command)==6 and command[4]=="-c"and command[5].encode()==controller,"cold sys.orig_argv[-1] whole controller")
  else:
   need(Q["execution_mode"]=="script"and len(command)==5 and command[4]==expected["controller"]["path"],"original318 script argv")
 stdin=expected["stdin"]
 if stdin is None:
  need(Q["stdin"]is None and R["stdin"]is None and L["stdin"]is None,"actual no stdin")
  input_raw=None
 else:
  need(Q["stdin"]==R["stdin"]==L["stdin"]==stdin,"exact full stdin identity")
  input_raw=read(stdin)
  if not source_schema:
   need(input_raw==original["stdin"].encode()and O["stdin"]==stdin and O["stdin_bytes"]==len(input_raw),"observed complete original stdin bytes")
   need(Q["stdin_delivery"]==O["stdin_delivery"]==L["stdin_transport"]=="verified-original-regular-file-fd0"and L["supervisor_stdin"]=="/dev/null","explicit actual stdin transport adaptation")
   f=O["stdin_physical"];need(f["bytes"]==len(input_raw)and f["nlink"]==1 and f["offset"]==0 and type(f["device"])is int and type(f["inode"])is int,"complete observed fd0 input identity")
 uid=Q["uid"];bus="/run/user/"+str(uid)
 supervisor_env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","XDG_RUNTIME_DIR":bus,"DBUS_SESSION_BUS_ADDRESS":"unix:path="+bus+"/bus"}
 if source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-inherited-source-v1":
  need(pin(Rraw)=={"bytes":3156,"sha256":"208736c00f7fb555b3a7aa5fb8cc70524671c2afff533e0870107b9476d3cde2"}and pin(raw["launch"])=={"bytes":2731,"sha256":"23fbcc3c2a0dd23cc9651fb004baa890314aff87b7436fbfeb9b94a5b1c95375"}and pin(raw["request"])=={"bytes":1279,"sha256":"feb06b095bc300a20b9e8edb3a547baf26b7c477bff084e62ad86a594e909bf5"},"only the exact recorded complex-leaf source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned source supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged source manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited source supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-capacity-source-v1":
  need(pin(Rraw)=={"bytes":3030,"sha256":"51ab62f26654ae7a0f66636973d0da2dbda8777b0a31a85fc76cd8ac10e69aa7"}and pin(raw["launch"])=={"bytes":2675,"sha256":"7c29c24c52a59712ac3ab6fa3d8650f0d1eb753a14b5ca348fd70bb4e8d8de99"}and pin(raw["request"])=={"bytes":1223,"sha256":"952b32bd2b2bd571411ea0149ea7d83cfc20cfcfbc9800176d67b3ba1e00ae89"},"only the exact recorded capacity V3 source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned capacity supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged capacity manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited capacity supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-census-source-v1":
  need(pin(Rraw)=={"bytes":3114,"sha256":"2fdc9e2ffcaffab7ec1d248b32c729b5e631e75110ef0049b318eee2da517ccd"}and pin(raw["launch"])=={"bytes":2737,"sha256":"b3cadcd60cf23762dee62d72db103e04ba6c7c05d2f3932d5743f9263701a1b6"}and pin(raw["request"])=={"bytes":1239,"sha256":"9dfdc61bb545f36c726f47db91d07cfe15ed2a4ac4671cb424cc1a656fed3df3"},"only exact recorded typed-half census source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned census supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged census manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited census supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-case397400-source-v1":
  need(pin(Rraw)=={"bytes":3164,"sha256":"02dc25e42f3566021bc6ed319dfdf1226b1020ba9d481ab8ab6605b5e5db1de1"}and pin(raw["launch"])=={"bytes":2751,"sha256":"9d442e917f79786553bd70e4c05d7624d9cb1f4ef4ab5a87a219352ea9b7e04a"}and pin(raw["request"])=={"bytes":1266,"sha256":"0925d352d6b61d868cd4d38ab932321e1c68fe34a549da03481525ab28ebe8ab"},"only exact recorded two-function case397400 source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned case397400 supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged case397400 manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited case397400 supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-case397400-source-v2":
  need(pin(Rraw)=={"bytes":3201,"sha256":"80fbbf7c2044158590d3bf20b3a6a811989262ba0a1458fc32ca70ce5a42f208"}and pin(raw["launch"])=={"bytes":2767,"sha256":"cd2fd13cff0fe2c1904ea12da86fc9176f0471625eeb50300762c27490b1d05f"}and pin(raw["request"])=={"bytes":1270,"sha256":"8271a5f35d54a1406d75df5728db8d28ced876c4bc1f29b9e19a70c066bedfb1"},"only exact recorded SSA-corrected case397400 V2 source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned case397400 supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged case397400 manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited case397400 supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-composed318-source-v1":
  need(pin(Rraw)=={"bytes":3275,"sha256":"9ca0c72fb76c13474f2b3c42a8fd4f60fa87625db1e4cdd413c615ede3aad1ea"}and pin(raw["launch"])=={"bytes":2801,"sha256":"b475b951d0cd650ec21c820521a06058d578821059a2095863acbdc36abc98a3"}and pin(raw["request"])=={"bytes":1282,"sha256":"733c6659aa62f16ff0eae666422cedabf74930580631757ee7bb050e9238a9c4"},"only exact recorded composed318 source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned composed source supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged composed source manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited composed source supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-composed318-ssa-source-v1":
  need(pin(Rraw)=={"bytes":3169,"sha256":"20d29946c0cb50fc74275d5019b3e4829fd0d6f01c4d4bf6bbc7bd7aa516d854"}and pin(raw["launch"])=={"bytes":2751,"sha256":"a487a39aaf206811c186593676b6311468158f646b25289655ef03b9cb8185de"}and pin(raw["request"])=={"bytes":1270,"sha256":"2417c5db0fafaf7f45aa7965dbcb6b69643d88b9de4926b0c953ee4707532b16"},"only exact recorded composed318 SSA source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned composed source supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged composed source manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited composed source supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-retained93-high196267-source-v1":
  need(pin(Rraw)=={"bytes":3086,"sha256":"6fb2dfe559fa37eef9158872360c101a37438f7f8ed496015826a14488fe4c71"}and pin(raw["launch"])=={"bytes":1765,"sha256":"a2641f97812fa35d2030ed95736aa28cc8f688b6ed26f7b61a4d23ab2cd25ca5"}and pin(raw["request"])=={"bytes":1226,"sha256":"b5c89e2ddc038a86c58669aac4b983f2f2e952543b1a9a9614cf05a90a67ac96"},"only the exact recorded retained93/high196267 source execution")
  full=dict(supervisor_env,PYTHONHASHSEED="0")
  need(expected["supervisor_environment"]==full and L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"complete exact five-key retained93/high196267 source supervisor environment")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-high-half-release-source-v1":
  need(pin(Rraw)=={"bytes":2973,"sha256":"f5c5b55c50fc4673554751d0c855147b41587cf4e1b2f7c8bf11f4b147e3c84e"}and pin(raw["launch"])=={"bytes":1713,"sha256":"87d943c979e34d54ac8a0879a2ec2dec453b04a1e80cd9904870f5b4b4b3c854"}and pin(raw["request"])=={"bytes":1188,"sha256":"03acbbcb79985153fe11ef8aea9f1156d1df4c51e8bbda6e428651e8ec642731"},"only the exact recorded high-half-release source execution")
  full=dict(supervisor_env,PYTHONHASHSEED="0")
  need(expected["supervisor_environment"]==full and L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"complete exact five-key high-half-release source supervisor environment")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-real344-complex-source-v4":
  need(pin(Rraw)=={"bytes":2996,"sha256":"75d088e7b67c1759926f2dde43a20cfcf88c1d6d5f28ca9a4aa9014d3453efc5"}and pin(raw["launch"])=={"bytes":1743,"sha256":"41273c6faec1eed597fa2e92862fb2405dc1ff88f61d2fbdf0e9c8bdf5617f7e"}and pin(raw["request"])=={"bytes":1203,"sha256":"7ae475e30b5c822eb4b9a74686d6924c655cb5b51fa2962012bdf1cc1cdcc773"},"only the exact recorded real344 complex V4 source execution")
  full=dict(supervisor_env,PYTHONHASHSEED="0")
  need(expected["supervisor_environment"]==full and L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"complete exact five-key real344 complex V4 source supervisor environment")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-complex-leaf-cfg-repair-source-v2":
  need(pin(Rraw)=={"bytes":3055,"sha256":"afc6c2499178c46df2eb82e9f5e5e7d0f9dc4973493fb5f5bd0f3cc7e0b4d71f"}and pin(raw["launch"])=={"bytes":2693,"sha256":"6cfa630b598fdd57b268ca2df2bfa11ac0d36c35e33e162b279746a98e6ad44e"}and pin(raw["request"])=={"bytes":1229,"sha256":"1a29be7e04e86f777209f0d7c742b8b2a39ea4083a823e80ee4788340835e255"},"only exact recorded complex-leaf CFG repair V2 source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned complex-leaf repair source supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged source manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited complex-leaf repair supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-latest7f-public-bridge-source-v1":
  need(pin(Rraw)=={"bytes":3205,"sha256":"29411213aa3f859e3ef65f051318471699771fef4cbd1846e0d68125bc1e9f6d"}and pin(raw["launch"])=={"bytes":2782,"sha256":"47fe152619a1915cf3066a39fefb985c1bd8459f2c56944cabcac22584af9723"}and pin(raw["request"])=={"bytes":1272,"sha256":"0c02b0ef6d523af1361e7495211d45f4e531c0427c0190c1a23d993501e95f26"},"only exact recorded latest7f public-bridge/complex/forward source execution")
  full=expected["supervisor_environment"]
  need(type(full)is dict and all(type(k)is str and type(v)is str for k,v in full.items()),"complete pinned latest7f source supervisor environment")
  need({k:full.get(k)for k in supervisor_env}==supervisor_env,"unchanged source manager environment requirements")
  need(L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"exact complete inherited latest7f supervisor launch")
 elif source_schema and expected.get("supervisor_environment_mode")=="exact-recorded-real224-source-v2":
  need(pin(Rraw)=={"bytes":2912,"sha256":"8fac9a2eecfa6b2605a5697fdf2bb965a81c9e28401c51356a7c306ae9195516"}and pin(raw["launch"])=={"bytes":1688,"sha256":"80bb8fd07a4aaa4a3f52e3c959a0f6bb7f5614151b1e12e8622cfb740fea462f"}and pin(raw["request"])=={"bytes":1212,"sha256":"70556a89e9f437cce428d17e48446f168966617aa2012c3b3dad7195ed0cd3bf"},"only the exact recorded real224 source V2 execution")
  full=dict(supervisor_env,PYTHONHASHSEED="0")
  need(expected["supervisor_environment"]==full and L["environment"]==full and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"complete exact five-key real224 source supervisor environment")
 else:
  need(L["environment"]==supervisor_env and L["cwd"]==Q["cwd"]and L["new_local_execution"]is True and L["unit_before"]==R["unit_before"],"complete actual supervisor launch")
 argv=["/usr/bin/systemd-run","--user","--quiet","--wait","--pipe","--service-type=exec","--unit="+unit,
  "--working-directory="+Q["cwd"],"--property=MemoryAccounting=yes","--property=MemoryMax="+str(memory),
  "--property=RuntimeMaxSec="+str(timeout),"--property=Nice=0","--property=KillMode=control-group",
  "--property=TimeoutStopSec=15s","--property=OOMPolicy=stop",
  "--setenv=XDG_RUNTIME_DIR="+bus,"--setenv=DBUS_SESSION_BUS_ADDRESS=unix:path="+bus+"/bus",
  "/usr/bin/python3","-I","-S","-B",observer["path"],R["request"]["path"],R["observed_cgroup"]["path"]]
 need(L["argv"]==argv,"whole actual systemd argv")
 query=["/usr/bin/systemctl","--user","show",unit,"--property=Id,LoadState,ActiveState,SubState,Result,ExecMainCode,ExecMainStatus,MainPID,ControlGroup,MemoryMax,RuntimeMaxUSec"]
 need(before["argv"]==after["argv"]==query and before["exit_code"]in(0,1,4)and after["exit_code"]in(0,1,4),"both original manager queries")
 need(not before["stderr"]and not after["stderr"],"complete manager stderr")
 bp=properties(before["stdout"]);ap=properties(after["stdout"])
 need(bp["Id"]==ap["Id"]==unit and bp["LoadState"]=="not-found"and bp["MainPID"]=="0","fresh never-reused unit before execution")
 need(O["memory_max"]==str(memory)and O["runtime_max_seconds"]==timeout,"actual observed memory and deadline")
 p=O["systemd_properties"];need(properties(O["systemd_query_stdout"])==p,"complete observed systemd raw properties")
 need(O["systemd_query"]==["/usr/bin/systemctl","--user","show",unit,"--property=RuntimeMaxUSec,MemoryMax,ControlGroup,Nice,CPUQuotaPerSecUSec,MainPID,ExecStart,LoadState"],"exact observation query")
 group=O["cgroup_path"];root=pathlib.PurePosixPath("/sys/fs/cgroup")
 need(group.startswith("/")and ".."not in pathlib.PurePosixPath(group).parts and pathlib.PurePosixPath(group).name==unit,"exact service cgroup")
 leaf=root/group.lstrip("/")
 need(p["LoadState"]=="loaded"and p["ControlGroup"]==group and p["MemoryMax"]==str(memory),"actual cgroup membership")
 need(p["Nice"]=="0"and p["CPUQuotaPerSecUSec"]=="infinity"and int(p["MainPID"])==O["pid"],"original CPU policy/process")
 need(seconds(p["RuntimeMaxUSec"])==timeout and O["memory_max_file"]==str(leaf/"memory.max"),"actual resource files")
 observer_argv=argv[-7:]
 need(("argv[]="+" ".join(observer_argv)+" ; ignore_errors=no ;")in p["ExecStart"],"actual observer argv")
 flags=O["flags"]
 for key,value in(("optimize",0),("dont_write_bytecode",1),("no_site",1),("isolated",1)):
  need(re.search(r"(?:\(|, )"+key+"="+str(value)+r"(?:,|\))",flags)is not None,"actual isolated observer flags")
 ancestors=O["ancestor_cgroups"];paths=[];cursor=leaf
 while True:
  paths.append(str(cursor))
  if cursor==root:break
  need(root in cursor.parents,"finite exact ancestor path");cursor=cursor.parent
 need([r["path"]for r in ancestors]==paths,"complete contiguous cgroup ancestor chain")
 finite=[]
 for row in ancestors:
  value=row.get("memory.max","max")
  if value!="max":need(re.fullmatch("[0-9]+",value)is not None,"numeric ancestor memory");finite.append(int(value))
  if "cpu.max"in row:need(re.fullmatch(r"max [1-9][0-9]*",row["cpu.max"])is not None,"no ancestor CPU quota reduction")
 need(finite and min(finite)==memory and ancestors[0].get("memory.max")==str(memory),"effective original memory cap")
 need(R["output_complete"]is True and R["observation_check"]is True and R["supervisor_timeout"]is False and R["error"]is None and R["cleanup"]==[],"complete unmodified actual terminal record")
 need(type(R["exit_code"])is int and R["exit_code"]==expected["exit_code"],"actual requested terminal exit")
 need(type(R["supervisor_pid"])is int and R["supervisor_pid"]>0 and R["elapsed_seconds"]>=0,"real supervisor identity and elapsed")
 if ap["LoadState"]=="loaded":
  need(ap["MainPID"]=="0"and ap["ActiveState"]in("inactive","failed")and int(ap["ExecMainCode"])==1 and int(ap["ExecMainStatus"])==R["exit_code"],"actual service exited consistently")
  need(ap["MemoryMax"]==str(memory)and seconds(ap["RuntimeMaxUSec"])==timeout,"terminal unit original limits")
 elif ap["LoadState"]=="not-found":
  need(R["exit_code"]==0 and ap["MainPID"]=="0"and ap["ActiveState"]=="inactive","successful service garbage-collected by manager")
 else:raise ValueError("unexpected unit terminal load state")
 return dict(schema="r47.original318.complete-local-receipt-check.v1",status="PASS_ACTUAL_RECORD_VERIFICATION_ONLY",
  task_kind=kind,actual_exit_code=R["exit_code"],original_task_passed=R["exit_code"]==0,receipt=declaration["receipt"],
  observer=observer,actual_unit=unit,boot_id=O["boot_id"],pid=O["pid"],request=R["request"],launch=R["launch"],
  whole_stdin=stdin,whole_stdout=R["stdout"],whole_stderr=R["stderr"],observed_cgroup=R["observed_cgroup"],
  actual_original_resources={"timeout_seconds":timeout,"memory_max_bytes":memory,"nice":0,"cpu_quota_percent":None,"env":Q["env"],"cwd":Q["cwd"]},
  complete_raw_records_read=True,H_job_identity=None,native_executed_by_verifier=False,new_native_qualification=None)
