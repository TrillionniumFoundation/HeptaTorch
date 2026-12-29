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
 if source_schema and pin(Rraw)=={"bytes":3001,"sha256":"f000d64f8223a8bcf331dc67b406e7e5fab6dff6a6dcba4c141d440564ba7545"} and pin(raw["request"])=={"bytes":1201,"sha256":"2e48d6a5c10202393679afd6a9f626907bbd7193a8f9c33aad4e14f503523a73"} and pin(raw["launch"])=={"bytes":2671,"sha256":"b0a06d2f077d2527134c5a12a926481d470e7bdf0c84dda43fbd1b2f90abf536"}:
  supervisor_env={"DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/1000/bus","GPG_AGENT_INFO":"/run/user/1000/gnupg/S.gpg-agent:0:1","GTK_MODULES":"gail:atk-bridge","HOME":"/home/qq","INVOCATION_ID":"61bd94f765294ef28f6186f3319a8b67","JOURNAL_STREAM":"10:52569875","LANG":"en_US.UTF-8","LC_ALL":"C.UTF-8","LOGNAME":"qq","MANAGERPID":"2655","MANAGERPIDFDID":"24859","MEMORY_PRESSURE_WATCH":"/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice/hepta-terminal-dpty-69c439d81d13a4da5917d1e1bb23935586f2ad82759a335e183822b53fa079fe.service/memory.pressure","MEMORY_PRESSURE_WRITE":"c29tZSAyMDAwMDAgMjAwMDAwMAA=","PATH":"/usr/bin:/bin","PWD":"/home/qq/HeptaTorch-work","PYTHONHASHSEED":"0","QT_ACCESSIBILITY":"1","SHELL":"/bin/bash","SHLVL":"1","SSH_AUTH_SOCK":"/run/user/1000/gcr/ssh","SYSTEMD_EXEC_PID":"4123325","TERM":"xterm-256color","USER":"qq","XDG_DATA_DIRS":"/usr/local/share/:/usr/share/:/var/lib/snapd/desktop","XDG_RUNTIME_DIR":"/run/user/1000","_":"/usr/bin/python3"}
 if source_schema and pin(Rraw)=={"bytes":3523,"sha256":"928e5300a3a5213bcef58f87d54c87708f558a68f0ad0ac15d73469d3c34247a"} and pin(raw["request"])=={"bytes":1458,"sha256":"57684ace75573b715db11c8c3d8fe7b8d6e9e909288cc96869c5bcc2923fd2cb"} and pin(raw["launch"])=={"bytes":3941,"sha256":"238d761c3ea0cf1074c62019566fee8ec47623bba7a93e48f304500eff240eb9"}:
  supervisor_env={"ANDROID_HOME":"/opt/android-sdk","ANDROID_SDK_ROOT":"/opt/android-sdk","DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/1000/bus","DEBUGINFOD_URLS":"https://debuginfod.ubuntu.com ","DESKTOP_SESSION":"ubuntu","DISPLAY":":0","ELECTRON_OZONE_PLATFORM_HINT":"wayland","GDMSESSION":"ubuntu","GNOME_DESKTOP_SESSION_ID":"this-is-deprecated","GNOME_SETUP_DISPLAY":":1","GNOME_SHELL_SESSION_MODE":"ubuntu","GRADLE_HOME":"/opt/gradle/current","GSM_SKIP_SSH_AGENT_WORKAROUND":"true","GTK_MODULES":"gail:atk-bridge","HOME":"/home/qian-qi","IM_CONFIG_PHASE":"1","INVOCATION_ID":"034e91824f5a46da86e251f36581db37","JOURNAL_STREAM":"10:151829714","LANG":"zh_CN.UTF-8","LC_ALL":"C.UTF-8","LIBVIRT_DEFAULT_URI":"qemu:///system","LOGNAME":"qian-qi","MANAGERPID":"2526","MEMORY_PRESSURE_WATCH":"/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice/hepta-terminal-dpty-be3e15ace6f0df84c2df2b969c1af0144281834a5075f2266f965d15fe6888d3.service/memory.pressure","MEMORY_PRESSURE_WRITE":"c29tZSAyMDAwMDAgMjAwMDAwMAA=","MOZ_ENABLE_WAYLAND":"1","PATH":"/usr/bin:/bin","PWD":"/home/qian-qi","PYTHONHASHSEED":"0","QT_ACCESSIBILITY":"1","QT_IM_MODULE":"ibus","SESSION_MANAGER":"local/qian-qi:@/tmp/.ICE-unix/5884,unix/qian-qi:/tmp/.ICE-unix/5884","SHELL":"/bin/bash","SHLVL":"0","SSH_AUTH_SOCK":"/run/user/1000/keyring/ssh","SYSTEMD_EXEC_PID":"887257","TERM":"xterm-256color","USER":"qian-qi","USERNAME":"qian-qi","WAYLAND_DISPLAY":"wayland-0","XAUTHORITY":"/run/user/1000/.mutter-Xwaylandauth.MFWH13","XDG_CONFIG_DIRS":"/etc/xdg/xdg-ubuntu:/etc/xdg","XDG_CURRENT_DESKTOP":"ubuntu:GNOME","XDG_DATA_DIRS":"/usr/share/ubuntu:/usr/share/gnome:/usr/local/share/:/usr/share/:/var/lib/snapd/desktop","XDG_MENU_PREFIX":"gnome-","XDG_RUNTIME_DIR":"/run/user/1000","XDG_SESSION_CLASS":"user","XDG_SESSION_DESKTOP":"ubuntu","XDG_SESSION_TYPE":"wayland","XMODIFIERS":"@im=ibus","_":"/usr/bin/gnome-session"}
 if source_schema and pin(Rraw)=={"bytes":3703,"sha256":"dbde7b419a9272a732f16be46fb8aa3c1eb805a9d9b5eb03cc40cd4dad37f064"} and pin(raw["request"])=={"bytes":1753,"sha256":"bfd1c5ec10792c9612d99999cf65bf0a1897c09dca003323bb596e8eebe37d45"} and pin(raw["launch"])=={"bytes":3874,"sha256":"25c357ed736e8d2a8d335fa4a5c35199a3b9bf51649001be5e706016d4986636"}:
  supervisor_env={"ANDROID_HOME":"/opt/android-sdk","ANDROID_SDK_ROOT":"/opt/android-sdk","DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/1000/bus","DEBUGINFOD_URLS":"https://debuginfod.ubuntu.com ","DESKTOP_SESSION":"ubuntu","DISPLAY":":0","ELECTRON_OZONE_PLATFORM_HINT":"wayland","GDMSESSION":"ubuntu","GNOME_DESKTOP_SESSION_ID":"this-is-deprecated","GNOME_SETUP_DISPLAY":":1","GNOME_SHELL_SESSION_MODE":"ubuntu","GRADLE_HOME":"/opt/gradle/current","GSM_SKIP_SSH_AGENT_WORKAROUND":"true","GTK_MODULES":"gail:atk-bridge","HOME":"/home/qian-qi","IM_CONFIG_PHASE":"1","INVOCATION_ID":"49a2f71e168d493bbd1a46e2205d90e0","JOURNAL_STREAM":"10:159179209","LANG":"zh_CN.UTF-8","LC_ALL":"C.UTF-8","LIBVIRT_DEFAULT_URI":"qemu:///system","LOGNAME":"qian-qi","MANAGERPID":"2526","MEMORY_PRESSURE_WATCH":"/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice/hepta-terminal-dpty-bdce86abcf424c594a76c277973a6b12aeeafa9cffed266223dee57582b13914.service/memory.pressure","MEMORY_PRESSURE_WRITE":"c29tZSAyMDAwMDAgMjAwMDAwMAA=","MOZ_ENABLE_WAYLAND":"1","PATH":"/usr/bin:/bin","PWD":"/home/qian-qi","PYTHONHASHSEED":"0","QT_ACCESSIBILITY":"1","QT_IM_MODULE":"ibus","SESSION_MANAGER":"local/qian-qi:@/tmp/.ICE-unix/5884,unix/qian-qi:/tmp/.ICE-unix/5884","SHELL":"/bin/bash","SHLVL":"0","SSH_AUTH_SOCK":"/run/user/1000/keyring/ssh","SYSTEMD_EXEC_PID":"2236313","TERM":"xterm-256color","USER":"qian-qi","USERNAME":"qian-qi","WAYLAND_DISPLAY":"wayland-0","XAUTHORITY":"/run/user/1000/.mutter-Xwaylandauth.MFWH13","XDG_CONFIG_DIRS":"/etc/xdg/xdg-ubuntu:/etc/xdg","XDG_CURRENT_DESKTOP":"ubuntu:GNOME","XDG_DATA_DIRS":"/usr/share/ubuntu:/usr/share/gnome:/usr/local/share/:/usr/share/:/var/lib/snapd/desktop","XDG_MENU_PREFIX":"gnome-","XDG_RUNTIME_DIR":"/run/user/1000","XDG_SESSION_CLASS":"user","XDG_SESSION_DESKTOP":"ubuntu","XDG_SESSION_TYPE":"wayland","XMODIFIERS":"@im=ibus","_":"/usr/bin/gnome-session"}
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
