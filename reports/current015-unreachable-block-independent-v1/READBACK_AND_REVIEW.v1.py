#!/usr/bin/env python3
"""Read-only independent review of the original 015 refusal and exact-block probe."""
import ast, base64, gzip, hashlib, json, os, re, resource, signal, stat, struct, sys, time, traceback, types
from pathlib import Path
ROOT = Path(__file__).resolve().parent
BASE = Path("/workspace/library-files/heptatorch-execution-cp175")
ORIGINAL = BASE / "native-lowprecision015-v1"
PACKAGE = BASE / "precision/lowprecision-rankn-sgd-v5/actual-package-v3/source/package"
PARENT = BASE / "precision/metadata-address-cache-v1/actual-package-v2/source/package"
OUT = ROOT / "actual-v1"
NATIVE = ORIGINAL / "native015469e5-lowprecision-local-v1"
DIAG = ORIGINAL / "function-diagnostic-v1"
REPAIR = ORIGINAL / "unreachable-block-diagnostic-v1"
TOOLDIR = Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/native/result/cold/toolchain")
TARGET = "r57_sgd_lowp_node_valid_v5"
UNIT = "source82/tools/current_runtime/source/units/scan3920v1_24.hepta"
LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,
          "instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,
          "parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
          "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
INPUTS = {}
CHECKS = 0
CPU0, WALL0 = time.process_time(), time.monotonic()
NAME = r"[A-Za-z_][A-Za-z_0-9]*"
HEADER = re.compile(r"fn ("+NAME+r")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(("+NAME+r")\))\n")
BLOCK = re.compile(r"^block ("+NAME+r")\(([^\n]*)\)\n", re.M)
ASSIGN = re.compile(r"  ("+NAME+r"):("+NAME+r") = ([A-Za-z_][A-Za-z_0-9.]*)\(([^\n()]*)\)(?: (\{[^\n]*\}))?\n")
EDGE = re.compile(r"("+NAME+r")\(([^()]*)\)")
FORBIDDEN = []

def need(ok, message):
    global CHECKS
    CHECKS += 1
    if not ok: raise ValueError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def enc(x):
    return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def fields(st):
    return [st.st_dev,st.st_ino,st.st_mode,st.st_uid,st.st_gid,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns]

def read(path, expected=None):
    path=Path(path)
    need(not any(p.is_symlink() for p in (path,*path.parents)), "ordinary input path components")
    before=path.stat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input")
    raw=path.read_bytes()
    need(fields(before)==fields(path.stat()) and len(raw)==before.st_size, "stable complete file EOF")
    if expected is not None:
        for k in ("bytes","sha256","git_blob_sha"):
            if k in expected: need(pin(raw)[k]==expected[k], "whole fixed input "+str(path)+" "+k)
    old=INPUTS.get(str(path))
    need(old is None or (old[0]==fields(before) and old[1]==raw), "bound input remains same identity/body")
    INPUTS[str(path)]=(fields(before),raw)
    return raw

def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f: need(f.write(raw)==len(raw),"whole create-only review output")
    need(path.read_bytes()==raw,"complete output reread")

def audit(event,args):
    if event=="subprocess.Popen" or event.startswith(("os.exec","os.spawn","socket.")) or event in ("os.fork","os.forkpty"):
        FORBIDDEN.append(event)
        raise RuntimeError("read-only review forbids execution: "+event)

def alarm(_sig,_frame):
    raise TimeoutError("independent review original60-second wall")

def params(text):
    if not text: return []
    rows=[]
    for p in text.split(","):
        m=re.fullmatch("("+NAME+"):("+NAME+")",p)
        need(m is not None,"complete typed parameter")
        rows.append((m[1],m[2]))
    need(len({p[0] for p in rows})==len(rows),"distinct block parameters")
    return rows

def parse_cfg(unit):
    text=unit.decode("ascii")
    headers=list(HEADER.finditer(text))
    signatures={}
    for m in headers:
        need(m[1] not in signatures,"unique function header")
        signatures[m[1]]=([t for _,t in params(m[2])],m[3].split(",") if m[3] else [],m[4].split(","))
    definitions=[m for m in headers if m[6]]
    need(len(definitions)==1 and definitions[0][1]==TARGET,"sole target function")
    fn=definitions[0]
    need(text.endswith("end\n"),"complete function ending")
    body=text[fn.end():-4]
    matches=list(BLOCK.finditer(body))
    need(matches and matches[0].start()==0,"all function body begins at block")
    blocks={}
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else len(body)
        need(m[1] not in blocks,"distinct CFG block names")
        blockraw=body[m.start():end]
        ps=params(m[2]); env=dict(ps); used=[]; assignments=[]; calls=[]; term=None
        lines=body[m.end():end].splitlines(keepends=True)
        for line in lines:
            a=ASSIGN.fullmatch(line)
            if a:
                need(term is None,"no instructions after terminator")
                name,typ,op,argtext,attrs=a.groups()
                need(name not in env,"single local SSA definition")
                args=argtext.split(",") if argtext else []
                need(all(x in env for x in args),"all RHS SSA variables bound")
                types_=[env[x] for x in args]
                attr=json.loads(attrs) if attrs else None
                if op=="const":
                    need(not args and typ=="u64" and set(attr)=={"value"} and type(attr["value"]) is int and 0<=attr["value"]<1<<64,
                         "total unsigned constant")
                elif op=="call":
                    need(attr is not None and set(attr)=={"function"} and attr["function"] in signatures,"declared call signature")
                    callee=attr["function"]
                    need(types_==signatures[callee][0] and [typ]==signatures[callee][1],"call exact types/results")
                    calls.append({"callee":callee,"args":args,"result":name,"type":typ,"raw":line})
                elif op.startswith("compare."):
                    need(op in ("compare.eq","compare.le") and len(args)==2 and types_[0]==types_[1]=="u64" and typ=="bool" and attr is None,
                         "existing typed comparison")
                elif op in ("bool.or","bool.and"):
                    need(types_==["bool","bool"] and typ=="bool" and attr is None,"existing Boolean operation")
                elif op=="int.add.wrap":
                    need(types_==["u64","u64"] and typ=="u64" and attr is None,"existing wrapped address operation")
                else: raise ValueError("unsupported CFG instruction "+op)
                used+=args;env[name]=typ;assignments.append({"name":name,"type":typ,"op":op,"args":args,"attrs":attr,"raw":line})
                continue
            need(term is None,"one terminal per block")
            ret=re.fullmatch(r"  ret\(([^()]*)\)\n",line)
            jump=re.fullmatch(r"  jump ("+NAME+r"\([^()]*\))\n",line)
            branch=re.fullmatch(r"  branch ("+NAME+r") ("+NAME+r"\([^()]*\)) ("+NAME+r"\([^()]*\))\n",line)
            edges=[]
            if ret:
                args=ret[1].split(",") if ret[1] else []
                need(all(a in env for a in args) and [env[a] for a in args]==signatures[TARGET][1],"complete typed return")
                used+=args;kind="ret"
            elif jump:
                target=EDGE.fullmatch(jump[1]);edges=[(target[1],target[2].split(",") if target[2] else [])];kind="jump"
            elif branch:
                need(branch[1] in env and env[branch[1]]=="bool","bound Boolean branch")
                used.append(branch[1]);kind="branch"
                for value in (branch[2],branch[3]):
                    target=EDGE.fullmatch(value);edges.append((target[1],target[2].split(",") if target[2] else []))
            else: raise ValueError("unparsed full CFG line "+repr(line))
            for target,args in edges:
                need(all(a in env for a in args),"all edge arguments bound")
                used+=args
            term={"kind":kind,"edges":edges,"raw":line}
        need(term is not None,"each block has a complete terminator")
        blocks[m[1]]={"parameters":ps,"raw":blockraw,"env":env,"uses":used,"assignments":assignments,"calls":calls,"terminator":term}
    need(fn[6] in blocks,"entry target defined")
    need([t for _,t in blocks[fn[6]]["parameters"]]==signatures[TARGET][0],"entry exact parameter types")
    predecessors={name:[] for name in blocks}
    for name,b in blocks.items():
        for target,args in b["terminator"]["edges"]:
            need(target in blocks,"all CFG targets remain defined")
            need([b["env"][a] for a in args]==[t for _,t in blocks[target]["parameters"]],"edge full parallel parameter types/arity")
            predecessors[target].append(name)
    reached=set();todo=[fn[6]]
    while todo:
        name=todo.pop()
        if name in reached:continue
        reached.add(name)
        todo += [n for n,_ in blocks[name]["terminator"]["edges"]]
    return {"entry":fn[6],"blocks":blocks,"predecessors":predecessors,"reachable":sorted(reached),
            "unreachable":sorted(set(blocks)-reached),"headers":text[:fn.end()],"signatures":signatures}

def check_elimination(before,after):
    a,b=parse_cfg(before),parse_cfg(after)
    need(a["entry"]==b["entry"]=="start","same nonremoved entry")
    need(a["headers"]==b["headers"],"entire imports/function signature/entry preserved")
    need("old" in a["blocks"] and "old" not in b["blocks"],"delete only named old block")
    need(a["predecessors"]["old"]==[],"old has zero incoming CFG edges")
    need(a["unreachable"]==["old"] and not b["unreachable"],"exact sole unreachable block")
    need(set(a["blocks"])-{"old"}==set(b["blocks"]),"all other blocks retained")
    need(a["reachable"]==b["reachable"],"entire reachable population identical")
    removed=a["blocks"]["old"]["raw"].encode()
    need(before.count(removed)==1 and before.replace(removed,b"",1)==after,"complete exact134-byte deletion only")
    for name in b["blocks"]:
        need(a["blocks"][name]==b["blocks"][name],"full reachable block/instruction/edge/use identity "+name)
    need(all("old" not in [n for n,_ in x["terminator"]["edges"]] for x in b["blocks"].values()),"no dangling old target")
    return a,b,removed

def elf(raw, source, expected_function=None):
    need(len(raw)>=64 and raw[:16]==b"\x7fELF\x02\x01\x01"+b"\0"*9,"complete little-endian64 ELF identity")
    h=struct.unpack_from("<16sHHIQQQIHHHHHH",raw)
    need(h[1:4]==(1,62,1) and h[4]==0 and h[5]==0 and h[8]==64 and h[9]==0 and h[10]==0 and h[11]==64,
         "original x86-64 relocatable object header")
    need(0<h[12]<128 and h[6]+h[12]*64==len(raw) and h[13]<h[12],"complete section table through object EOF")
    sections=[struct.unpack_from("<IIQQQQIIQQ",raw,h[6]+64*i) for i in range(h[12])]
    def extent(s):
        need(s[4]<=len(raw) and s[5]<=len(raw)-s[4],"whole section extent")
        return raw[s[4]:s[4]+s[5]]
    for s in sections:
        if s[1]!=8:extent(s)
    strings=extent(sections[h[13]])
    def name(data,at):
        need(at<len(data),"bounded string offset")
        end=data.find(b"\0",at);need(end>=0,"complete string terminator")
        return data[at:end].decode("ascii")
    names=[name(strings,s[0]) for s in sections]
    need(len(set(names))==len(names),"distinct section names")
    si={name:i for i,name in enumerate(names)}
    need({".text",".symtab",".strtab",".rela.text",".hia.interface",".hia.stack"}<=set(names),"original complete object sections")
    st=sections[si[".symtab"]]
    need(st[9]==24 and st[5]%24==0 and st[6]<len(sections),"whole symbol table")
    symdata=extent(st);strs=extent(sections[st[6]])
    symbols=[]
    for at in range(0,len(symdata),24):
        s=struct.unpack_from("<IBBHQQ",symdata,at);nm=name(strs,s[0])
        need(s[3]<len(sections),"symbol defined-section bound")
        if s[3] and s[1]&15==2:
            need(s[3]==si[".text"] and s[4]+s[5]<=sections[s[3]][5],"complete function text extent")
        symbols.append({"name":nm,"info":s[1],"other":s[2],"section":s[3],"value":s[4],"size":s[5]})
    body_functions=[]
    for m in HEADER.finditer(source.decode()):
        if m[6]:body_functions.append(m[1])
    defined=[s["name"] for s in symbols if s["section"] and s["info"]&15==2]
    need(defined==body_functions,"complete exact defined-function symbols")
    if expected_function is not None:need(defined==[expected_function],"one target object function")
    rel=sections[si[".rela.text"]]
    need(rel[9]==24 and rel[5]%24==0 and rel[6]==si[".symtab"] and rel[7]==si[".text"],"complete original relocation table")
    relocations=[]
    for at in range(0,rel[5],24):
        off,info,addend=struct.unpack_from("<QQq",raw,rel[4]+at)
        target=info>>32;kind=info&0xffffffff
        need(target<len(symbols) and kind==4 and addend==-4 and off+4<=sections[si[".text"]][5],"complete direct-call relocation")
        relocations.append({"offset":off,"symbol":symbols[target]["name"],"kind":kind,"addend":addend})
    source_calls=[m.decode() for m in re.findall(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',source)]
    need([r["symbol"] for r in relocations]==source_calls,"every source call in full original ELF relocation order")
    imports=[m[1] for m in HEADER.finditer(source.decode()) if not m[6]]
    undefined=[s["name"] for s in symbols if not s["section"] and s["name"]]
    need(set(undefined)==set(imports),"exact declared external ELF symbols including retained unused import")
    return {"object":pin(raw),"text_bytes":sections[si[".text"]][5],"functions":defined,
            "sections":[{"name":n,"type":s[1],"offset":s[4],"bytes":s[5]} for n,s in zip(names,sections)],
            "symbols":symbols,"ordered_call_relocations":relocations,
            "whole_machine_disassembly_or_stack_qualification":False}

def main():
    resource.setrlimit(resource.RLIMIT_CPU,(30,30))
    resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
    signal.signal(signal.SIGALRM,alarm);signal.alarm(60)
    sys.dont_write_bytecode=True;sys.addaudithook(audit)
    need(not OUT.exists(),"new independent readback identity");OUT.mkdir()
    read(Path(__file__).resolve())
    references=json.loads(read(ROOT/"COMPLETE_GIT_REFERENCE_BODIES.json"))
    profile_raw=read(PACKAGE/"PROFILE.json",{"bytes":56333,"sha256":"c4c13181021c816c785d9fcbe7bd41f03a56cd2bfafb422e4c9026f8ed890b18"})
    profile=json.loads(profile_raw)
    need(profile["source_origin_index"] is None and profile["expected_native_sha256"] is None,
         "no historical provenance or image qualification invented")
    need(profile["original14_limits"]==LIMITS and profile["original_tool_calls"]=={"compiler":64,"linker":1,"per_call_timeout_seconds":120} and
         profile["original_supervised_gate"]=={"memory_max_bytes":4294967296,"timeout_seconds":600},"unchanged original14/native bounds")
    need(read(ORIGINAL/"FROZEN_INPUT_PROFILE.json")==profile_raw,"whole frozen original profile equal")
    pre_raw=read(NATIVE/"PRE_BUILD_INPUT_BINDING.json");pre=json.loads(pre_raw)
    report_raw=read(NATIVE/"REPORT.json");native_report=json.loads(report_raw)
    need(pre["whole_inputs_before"]==native_report["whole_inputs_before"],"full original116 input bindings identical")
    need(len(pre["whole_inputs_before"])==116 and pre["status"]=="STARTED","exact original pre-execution record")
    recorded_physical_matches=[]
    for path,wanted in pre["whole_inputs_before"].items():
        read(Path(path),wanted)
        recorded_physical_matches.append(INPUTS[path][0]==wanted["physical_fields"])
    need(all(recorded_physical_matches),"all116 recorded physical identities and complete bodies still match")
    wanted={**profile["files"],profile["builder"]["path"]:profile["builder"],
            profile["stack_inspector"]["path"]:profile["stack_inspector"],"PROFILE.json":pin(profile_raw)}
    need(len(wanted)==113 and {p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*") if p.is_file()}==set(wanted),
         "all and only113 original package files")
    for name,w in wanted.items():read(PACKAGE/name,w)
    compiler=read(TOOLDIR/"stack-module-compiler",{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"})
    linker=read(TOOLDIR/"stack-linker-session",{"bytes":450560,"sha256":"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"})
    need(read(NATIVE/"cold/toolchain/stack-module-compiler")==compiler and read(NATIVE/"cold/toolchain/stack-linker-session")==linker,
         "full actually snapshotted native tools equal original tools")
    controls={}
    for name in ("DIAGNOSE_FUNCTION_COMPILATION.py","CHECK_UNREACHABLE_BLOCK_REPAIR.py","RUN_NATIVE65.py",
                 "PREPARE_NATIVE65.py","CONTROLLER_SOURCE_RELATION.json","PREPARATION_EXEC.json",
                 "FUNCTION_DIAGNOSTIC_EXEC.json","UNREACHABLE_REPAIR_EXEC.json","NATIVE_EXEC_FIRST.json","NATIVE_EXEC_FINAL.json"):
        controls[name]=read(ORIGINAL/name)
        if name.endswith(".py"):ast.parse(controls[name])
    parser_path=PACKAGE/"source82/tools/current_runtime/build.py"
    parser_raw=read(parser_path,{"bytes":18797,"sha256":"96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051"})
    need(parser_raw==references["original_parser"]["utf8"].encode(),"entire parser equals independently read Git body")
    B=types.ModuleType("independent_original_source_parser");B.__file__=str(parser_path)
    exec(compile(parser_raw,str(parser_path),"exec",dont_inherit=True,optimize=0),B.__dict__)
    need(B.LIMITS==LIMITS,"original parser all14 limits")
    source_root=PACKAGE/"source82/tools/current_runtime/source"
    manifest_raw=read(source_root/"manifest.json")
    manifest=json.loads(manifest_raw)
    def bind(path,expected=None):
        return read(path,None if expected is None else {"sha256":expected})
    runtime,units,summary=B.check_sources(manifest,source_root,bind)
    need(summary["source_sha256"]=="015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095" and
         {k:summary[k] for k in ("functions","blocks","instructions","units_planned")}==profile["source_counts"],
         "complete original runtime64 source/core/import/signature/DAG relation")
    for entry,raw,parsed in units:
        need(read(NATIVE/"cold"/(entry["name"]+".hepta"))==raw,"entire actually emitted original source unit")
    need(read(NATIVE/"cold/runtime.hepta")==runtime and read(NATIVE/"cold/manifest.json")==manifest_raw,
         "full actual runtime/manifest snapshots")
    parsed=next(p for e,r,p in units if e["name"]=="scan3920v1_24")
    unit_raw=read(PACKAGE/UNIT,{"bytes":268885,"sha256":"397383113207cd9f78605f5cb7c6cdcbbacf051e0cd28a63792b4b7477776057"})
    need(unit_raw==references["unit24"]["utf8"].encode(),"failed unit24 complete newly archived Git body")
    old_profile_raw=read(PARENT/"PROFILE.json",{"bytes":52455,"sha256":"56110f047fb1bc7118d6bbfd755cd2d356c312f03d5b9c6b1e31bdcd06cbcefb"})
    need(old_profile_raw==references["parent_profile"]["utf8"].encode(),"independent full parent profile Git body")
    old_profile=json.loads(old_profile_raw)
    old_unit=read(PARENT/UNIT,old_profile["files"][UNIT])
    need(old_unit==references["parent_unit24"]["utf8"].encode(),"independent full parent unit24 Git body")
    old_parsed=B.parse_source(old_unit,unit=True)
    names=sorted(set(parsed["definitions"])-set(old_parsed["definitions"]))
    filtered=sorted(n for n in parsed["definitions"] if n.startswith("r57_sgd_lowp_") or n=="r67_sgd_zero_stride_overlap_v4")
    need(names==filtered and len(names)==14 and set(old_parsed["definitions"])<=set(parsed["definitions"]),
         "all and only14 new unit24 definitions from complete parent comparison")
    build_raw=read(NATIVE/"cold/build.json",native_report["preserved_build"]);build=json.loads(build_raw)
    need(build["status"]=="FAIL" and build["error_type"]=="ValueError" and build["error"]=="native tool refused: scan3920v1_24",
         "original complete build failure preserved exactly")
    need(build["limits"]==LIMITS and build["source_sha256"]==summary["source_sha256"] and
         all(build[k]==summary[k] for k in summary),"original build counts/import graph bind complete original source")
    need(build["compiler_sha256"]==pin(compiler)["sha256"] and build["linker_sha256"]==pin(linker)["sha256"] and not build["objects_reused"],
         "original same native tools and no reuse")
    need(len(build["processes"])==26 and len(build["units"])==25 and build["units_planned"]==64,
         "original failure stopped after26 compiler processes, before64/link")
    partial_products=[]
    for i,process in enumerate(build["processes"]):
        entry,source,source_parsed=units[i]
        need(process["name"]==entry["name"] and process["input_bytes"]==len(source) and
             process["input_sha256"]==pin(source)["sha256"],"exact original actual compiler source input")
        need(process["started"] is True and process["stdout_EOF"] is True and process["stderr_EOF"] is True and
             not process.get("timed_out",False) and process["elapsed_seconds"]<120,"recorded original child wait/EOF/time bound")
        obj=read(NATIVE/"cold"/(entry["name"]+".o"),{"bytes":process["stdout_bytes"],"sha256":process["stdout_sha256"]})
        stderr=read(NATIVE/"cold"/(entry["name"]+".stderr"),{"bytes":process["stderr_bytes"],"sha256":process["stderr_sha256"]})
        need(not stderr,"all original compiler stderr empty")
        if i<25:
            u=build["units"][i]
            need(process["exit_code"]==0 and obj[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<HH",obj,16)==(1,62),
                 "original preceding25 successful relocatable objects")
            need(len(obj)<=LIMITS["object_bytes"] and u["object_sha256"]==pin(obj)["sha256"] and
                 u["source_sha256"]==pin(source)["sha256"] and u["name"]==entry["name"],"whole original successful object record")
        else:
            need(entry["name"]=="scan3920v1_24" and process["exit_code"]==2 and obj==b"","original unit24 zero-output exit2")
        partial_products.append({"name":entry["name"],"source":pin(source),"object":pin(obj),"stderr":pin(stderr),"exit_code":process["exit_code"]})
    need(not (NATIVE/"cold/heptatorch").exists() and not (NATIVE/"cold/link.request.bin").exists(),"no image/link from failed original run")
    bs=read(NATIVE/"builder.stdout",native_report["builder_stdout"]);be=read(NATIVE/"builder.stderr",native_report["builder_stderr"])
    need(not bs and json.loads(be)=={"status":"FAIL","error":"native tool refused: scan3920v1_24"},"whole original builder failure streams")
    need(native_report["status"]=="FAIL_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC" and native_report["exit_code"]==1 and
         native_report["cleanup_exit_code"]==1 and native_report["stdout_EOF"] is True and native_report["stderr_EOF"] is True and
         native_report["elapsed_seconds"]<600,"whole original outer failure and normal complete streams")
    for key in ("runtime_qualified","native_application_executed","whole_machine_readback","aggregate_cgroup_enforced","hard_resource_qualification"):
        need(native_report[key] is False,"original qualification false "+key)
    terminal=json.loads(controls["NATIVE_EXEC_FINAL.json"])
    terminal_output=json.loads(terminal["output"])
    need(terminal["exit_code"]==1 and terminal_output["status"]==native_report["status"] and terminal_output["image"] is None and
         {k:terminal_output["report"][k] for k in ("bytes","sha256","git_blob_sha")}==pin(report_raw),
         "complete original external terminal report join")
    plan_raw=read(DIAG/"FROZEN_CASES.json");plan=json.loads(plan_raw)
    diag_report_raw=read(DIAG/"REPORT.json");diag_report=json.loads(diag_report_raw)
    need(plan["original_failed_unit"]==pin(unit_raw) and plan["compiler"]==pin(compiler),"whole diagnostic frozen original inputs")
    need(plan["limits"]=={"per_tool_wall":10,"per_tool_CPU":30,"per_tool_AS":4294967296,"diagnostic_wall":180},"unaltered bounded isolated diagnostic limits")
    need(plan["original_failed_unit_reexecuted"] is False and plan["new_runtime_build"] is False,"new diagnostic identities distinguished")
    headers={m[1].decode():m[0] for m in B.HEADER.finditer(unit_raw)}
    need([p["function"] for p in plan["cases"]]==names and len(diag_report["cases"])==14,"complete14 cases exact population")
    probe_relations=[];objects=[]
    for index,name in enumerate(names):
        item=plan["cases"][index]
        body=parsed["definitions"][name]
        callees=sorted({m.decode() for m in B.CALL.findall(body)}-{name})
        imports=b""
        for callee in callees:
            header=headers[callee]
            decoded=HEADER.fullmatch(header.decode())
            need(decoded is not None,"whole original callee header syntax")
            replacement=header if decoded[5]=="external()" else header[:header.rindex(b"entry(")]+b"external()\n"
            imports+=replacement
        expected=(b"hia-asm.v1 hepta.hia.program.v8 lowp_compile_probe_"+str(index).encode()+b"\nexports("+name.encode()+b")\n"+imports+body)
        path=DIAG/("case-%02d.hepta"%index);source=read(path,item["source"])
        need(item["index"]==index and item["source"]["path"]==str(path) and expected==source,"whole isolated unit independently derived")
        checked=B.parse_source(source,unit=True)
        need(checked["definitions"]=={name:body} and checked["exports"]==[name] and
             set(checked["imports"])==set(callees),"exact original body/export/direct callee signatures only")
        need(item["full_original_function"]==pin(body) and item["imported_headers"]==callees and item["original_body_byte_identical"] is True,
             "frozen plan entire body and complete imported header set")
        for callee in callees:need(checked["signatures"][callee]==parsed["signatures"][callee],"complete imported original ABI/effects")
        row_raw=read(DIAG/("case-%02d.TERMINAL.json"%index));row=json.loads(row_raw)
        need(row==diag_report["cases"][index] and row["input"]==item["source"] and row["function"]==name,"full original per-case terminal/report join")
        out=read(DIAG/("case-%02d.stdout"%index),row["stdout"]);err=read(DIAG/("case-%02d.stderr"%index),row["stderr"])
        need(row["started"] is True and row["retries"]==0 and row["normal_wait"] is True and row["stdout_EOF"] is True and
             row["stderr_EOF"] is True and row["timeout"] is False and row["elapsed_seconds"]<10 and not err,"recorded complete diagnostic terminal and both streams")
        if name==TARGET:need(index==11 and row["exit_code"]==2 and out==b"","exact unique helper zero-output refusal")
        else:
            need(row["exit_code"]==0 and len(out)<=LIMITS["object_bytes"],"all other13 helpers accepted within original object cap")
            objects.append({"case":index,"function":name,"ELF":elf(out,source,name)})
        probe_relations.append({"index":index,"function":name,"body_utf8":body.decode(),"source_utf8":source.decode(),
                                "whole_body":pin(body),"source":pin(source),"imported_header_bytes":imports.decode(),
                                "callees":callees,"terminal":row,"original_output":pin(out)})
    need(diag_report["refusals"]==[TARGET] and diag_report["successes"]==[n for n in names if n!=TARGET] and
         diag_report["status"]=="DIAGNOSTIC_COMPLETE" and diag_report["elapsed_seconds"]<180,"complete13 success/one refusal population")
    diag_exec=json.loads(controls["FUNCTION_DIAGNOSTIC_EXEC.json"])
    need(diag_exec["exit_code"]==0 and json.loads(diag_exec["output"])==
         {k:diag_report[k] for k in ("status","case_count","successes","refusals","elapsed_seconds")},"full outer diagnostic receipt join")
    before=read(DIAG/"case-11.hepta");after=read(REPAIR/"candidate.hepta")
    relation_raw=read(REPAIR/"SOURCE_RELATION.json");relation=json.loads(relation_raw)
    need(relation["before"]==pin(before) and relation["after"]==pin(after) and relation["before_utf8"].encode()==before and
         relation["after_utf8"].encode()==after,"complete repair source/relation body join")
    a,b,removed=check_elimination(before,after)
    need(len(removed)==134 and before.index(removed)==relation["removed_offset"]==1183 and
         removed==relation["removed_block_utf8"].encode(),"exact removed old block and original byte offset")
    after_parsed=B.parse_source(after,unit=True)
    need(after_parsed["imports"]==B.parse_source(before,unit=True)["imports"] and after_parsed["exports"]==[TARGET],
         "same complete external ABI/exports after deletion")
    repair_report_raw=read(REPAIR/"REPORT.json");repair_report=json.loads(repair_report_raw)
    newobj=read(REPAIR/"stdout.original",repair_report["stdout"]);newerr=read(REPAIR/"stderr.original",repair_report["stderr"])
    need(repair_report["status"]=="PASS_EXACT_UNREACHABLE_BLOCK_REPAIR" and repair_report["exit_code"]==0 and
         repair_report["normal_wait"] is True and repair_report["dual_EOF"] is True and
         repair_report["elapsed_seconds"]<10 and not newerr and len(newobj)==7848,"recorded repaired target acceptance and complete streams")
    need(repair_report["source_relation"]==pin(relation_raw),"repair report complete source relation pin")
    repair_exec=json.loads(controls["UNREACHABLE_REPAIR_EXEC.json"])
    need(repair_exec["exit_code"]==0 and json.loads(repair_exec["output"])==repair_report,"complete actual outer repair probe receipt join")
    repaired_elf=elf(newobj,after,TARGET)
    need("r43_sgd_node_valid_v2" in b["signatures"] and
         "r43_sgd_node_valid_v2" not in [r["symbol"] for r in repaired_elf["ordered_call_relocations"]],
         "unused external declaration retained but unreachable call absent from object relocations")

    def change(raw,old,new):
        old,new=old.encode(),new.encode()
        need(raw.count(old)==1,"one precise negative mutation")
        result=raw.replace(old,new,1);need(result!=raw,"actual source mutation")
        return result
    mutants=[
        ("entry-is-old",change(before,"entry(start)","entry(old)"),after),
        ("entry-jumps-to-old",change(before,"jump extended(s,node,dtype,role,rank)","jump old(s,node,dtype,role)"),after),
        ("layout-incoming-old",change(before,"branch layout_ok yes() lp_deferred_layout(ys,yn)",
                                      "branch layout_ok old(ys,yn,nonoverlap,one_y) lp_deferred_layout(ys,yn)"),after),
        ("old-self-predecessor",change(before,"  ret(inherited)\n","  jump old(os,on,od,orr)\n"),after),
        ("removed-value-used",before,change(after,"  ret(one)\n","  ret(inherited)\n")),
        ("undefined-target",before,change(after,"jump extended(s,node,dtype,role,rank)","jump missing(s,node,dtype,role,rank)")),
        ("wrong-edge-arity",before,change(after,"jump extended(s,node,dtype,role,rank)","jump extended(s,node,dtype,role)")),
        ("nonboolean-branch",before,change(after,"branch supported validate(es,en,ed,er) argument(es)",
                                         "branch rank_e validate(es,en,ed,er) argument(es)")),
        ("changed-reachable-call",before,change(after,'  p:u64 = call(s,node) {"function":"dptr"}\n',
                                               '  p:u64 = call(s,node) {"function":"terror"}\n')),
        ("changed-reachable-constant",before,change(after,'  cap:u64 = const() {"value":64}\n',
                                                   '  cap:u64 = const() {"value":65}\n')),
        ("extra-import-deletion",before,change(after,
             "fn r43_sgd_node_valid_v2(start_s:mutbuf,start_node:u64,start_dtype:u64,start_leaf:u64) -> (u64) effects(read,write,trap) external()\n","")),
        ("additional-reachable-block-deletion",before,after.replace(b["blocks"]["yes"]["raw"].encode(),b"",1)),
        ("duplicate-original-old-block",before.replace(removed,removed+removed,1),after),
        ("no-block-deletion",before,before),
    ]
    negatives=[]
    for name,x,y in mutants:
        try:check_elimination(x,y)
        except ValueError as error:
            negatives.append({"name":name,"rejected":True,"reason":str(error),"before":pin(x),"after":pin(y)})
        else:raise ValueError("negative source mutation accepted: "+name)
    need(len(negatives)==14,"all14 exact structural/SSA/CFG negative controls reject")
    call_before=[call for name in a["reachable"] for call in a["blocks"][name]["calls"]]
    call_after=[call for name in b["reachable"] for call in b["blocks"][name]["calls"]]
    need(call_before==call_after,"all ordered calls within identical reachable blocks")
    for path,(identity,body) in list(INPUTS.items()):
        need(fields(Path(path).stat())==identity and Path(path).read_bytes()==body and fields(Path(path).stat())==identity,
             "complete review inputs remain same physical identity and exact bytes")
    need(not FORBIDDEN,"no compiler/linker/native/source-VM subprocess attempt")
    write(OUT/"COMPLETE_PROBE_SOURCE_RELATIONS.json",enc(probe_relations))
    cfg={"schema":"heptatorch.lowp015.target.complete-CFG-deletion-proof.v1",
         "before_unit":pin(before),"after_unit":pin(after),"removed_utf8":removed.decode(),
         "removed_bytes":len(removed),"before_CFG":a,"after_CFG":b,
         "same_reachable_block_population":True,"same_full_reachable_bytes_and_operations":True,
         "same_typed_edges_and_call_order":True,"no_removed_variable_or_target_reference":True,
         "negative_controls":negatives}
    write(OUT/"COMPLETE_CFG_AND_NEGATIVE_CONTROLS.json",enc(cfg))
    write(OUT/"COMPLETE_ISOLATED_ELF_READBACK.json",enc({"original13":objects,"repaired":repaired_elf}))
    census=[{"path":path,"physical_fields_excluding_atime":identity,**pin(raw)} for path,(identity,raw) in sorted(INPUTS.items())]
    write(OUT/"COMPLETE_INPUT_CENSUS.json",enc(census))
    selected=[]
    exact_extra={str(PACKAGE/UNIT),str(PARENT/UNIT),str(PACKAGE/"PROFILE.json"),str(PARENT/"PROFILE.json"),
                 str(parser_path),str(PACKAGE/"tools/current_runtime/build.py"),
                 str(ORIGINAL/"FROZEN_INPUT_PROFILE.json"),str(NATIVE/"REPORT.json"),
                 str(NATIVE/"PRE_BUILD_INPUT_BINDING.json"),str(NATIVE/"cold/build.json"),
                 str(NATIVE/"cold/scan3920v1_24.o"),str(NATIVE/"cold/scan3920v1_24.stderr"),
                 str(NATIVE/"builder.stdout"),str(NATIVE/"builder.stderr")}
    for path,(_,raw) in sorted(INPUTS.items()):
        p=Path(path)
        if p.is_relative_to(DIAG) or p.is_relative_to(REPAIR) or p.parent==ORIGINAL or path in exact_extra:
            selected.append({"path":path,**pin(raw),"base64":base64.b64encode(raw).decode()})
    original_container=enc({"schema":"heptatorch.lowp015.original-critical-files.v1","files":selected})
    compressed=gzip.compress(original_container,compresslevel=6,mtime=0)
    import zlib
    decoder=zlib.decompressobj(31);decoded=decoder.decompress(compressed)+decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoded==original_container,
         "complete exact critical carrier gzip EOF")
    crc,size=struct.unpack("<II",compressed[-8:])
    need(crc==zlib.crc32(decoded)&0xffffffff and size==len(decoded)&0xffffffff,"full carrier CRC/ISIZE")
    for item in json.loads(decoded)["files"]:
        body=base64.b64decode(item["base64"],validate=True)
        need(pin(body)=={k:item[k] for k in ("bytes","sha256","git_blob_sha")} and body==INPUTS[item["path"]][1],
             "every original selected body exact carrier inverse")
    carrier={"schema":"heptatorch.lowp015.original-critical-files.exact-gzip-carrier.v1",
             "file_count":len(selected),"file_bytes":sum(item["bytes"] for item in selected),
             "compressed":pin(compressed),"decoded":pin(decoded),"base64":base64.b64encode(compressed).decode(),
             "all_member_bodies_inverse_verified":True,"gzip_CRC_ISIZE_EOF_verified":True,
             "original_native_partial25_object_bodies_not_rearchived_here":True,
             "whole_compiler_linker_bodies_verified_but_not_rearchived_here":True}
    carrier_raw=enc(carrier);write(OUT/"ORIGINAL_CRITICAL_FILES_CARRIER.json",carrier_raw)
    cpu,wall=time.process_time()-CPU0,time.monotonic()-WALL0
    need(cpu<30 and wall<60,"own independent read-only resource observation")
    report={"schema":"heptatorch.lowp015.unreachable-block.independent-readback-review.v1",
            "status":"PASS_COMPLETE_READBACK_EXACT_SOURCE_CFG_DELETION_ONLY",
            "assertions":CHECKS,"CPU_seconds":cpu,"wall_seconds":wall,
            "own_review_limits":{"CPU":30,"wall":60,"AS":512<<20},
            "maximum_RSS_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "input_files":len(INPUTS),"input_bytes":sum(len(raw) for _,raw in INPUTS.values()),
            "original_input_bindings":116,"all116_whole_body_and_recorded_physical_identity_equal":True,
            "original_complete_package_files":113,"original64_source_summary":summary,
            "fixed_compiler":pin(compiler),"fixed_linker":pin(linker),
            "original_failed_unit":pin(unit_raw),"original_runtime":pin(runtime),
            "original_full_native_failure":{"report":pin(report_raw),"build":pin(build_raw),"status":build["status"],
                "started_compiler_processes":26,"accepted_preceding_objects":25,"first_refused_unit":"scan3920v1_24",
                "first_refusal_exit":2,"first_refusal_stdout_bytes":0,"first_refusal_stderr_bytes":0,
                "builder_exit":1,"outer_exit":terminal["exit_code"],"recorded_dual_EOF":True,
                "link_or_image_produced":False,"partial_products":partial_products},
            "isolated_function_diagnostic":{"functions":names,"successes":diag_report["successes"],"refusals":[TARGET],
                "all14_exact_original_body_units_and_original_header_signatures":True,
                "full_actual_13_ELF_outputs_read":True,"all14_full_terminal_and_outer_receipt_join":True,
                "limits":plan["limits"],"original_elapsed_seconds":diag_report["elapsed_seconds"]},
            "repair":{"before":pin(before),"after":pin(after),"removed_block":"old","removed_bytes":len(removed),
                "removed_offset":1183,"entry":"start","before_blocks":len(a["blocks"]),"after_blocks":len(b["blocks"]),
                "sole_unreachable_before":["old"],"incoming_old_edges":[],"no_dangling_target_or_SSA_reference":True,
                "complete_reachable_bytes_and_typed_edges_unchanged":True,
                "recorded_original_probe_exit":0,"recorded_normal_wait_dual_EOF":True,"recorded_elapsed_seconds":repair_report["elapsed_seconds"],
                "complete_original_repaired_object":pin(newobj),"ELF_text_bytes":repaired_elf["text_bytes"],
                "ordered_call_relocations":len(repaired_elf["ordered_call_relocations"]),
                "unused_r43_import_preserved":True,"negative_controls":negatives},
            "critical_files_carrier":{"pin":pin(carrier_raw),"file_count":len(selected),"file_bytes":carrier["file_bytes"],
                                      "compressed":pin(compressed),"decoded":pin(decoded)},
            "new_native_execution":False,"new_VM_execution":False,"new_compiler_or_linker_execution":False,
            "whole_machine_readback_qualification":False,"whole_runtime_native_qualification":False,
            "application_execution_qualification":False,"numerical_or_Owner_qualification":False,
            "hard_resource_qualification":False,"original_inputs_modified":False,
            "limits_preserved":LIMITS,
            "interpretation":"For the exact captured helper probe and compiler, deleting the sole unreachable old block was sufficient for compiler acceptance. Full reachable HIA blocks, entry, declarations, ordered operations and typed edges are unchanged.",
            "limitations":["The compiler supplied no diagnostic text for exit2; no broader compiler-internal cause is claimed.",
                           "Original subprocess.run successful terminal records and outer receipts were joined read-only; no historical process was rerun.",
                           "The successful isolated object does not qualify a repaired complete113 package, fresh65 image, full machine/stack reader or public/native numerical execution.",
                           "The complete113/source envelope was rechecked with the original parser only; no source VM was run.",
                           "All preceding25 full object bytes were read and bound, but this carrier embeds only critical diagnostic and failure evidence; no complete original-native archive custody claim is added."]}
    write(OUT/"REPORT.json",enc(report))
    need(time.process_time()-CPU0<30 and time.monotonic()-WALL0<60,"final own review original budget")
    signal.alarm(0)
    print(json.dumps({"status":report["status"],"assertions":report["assertions"],"input_files":len(INPUTS),
                      "CPU_seconds":cpu,"wall_seconds":wall,"CFG_before":len(a["blocks"]),"CFG_after":len(b["blocks"]),
                      "source_mutants_rejected":len(negatives),"report":pin((OUT/"REPORT.json").read_bytes())},sort_keys=True),flush=True)

if __name__=="__main__":
    try:main()
    except BaseException as error:
        signal.alarm(0)
        failure={"status":"FAIL","error_type":type(error).__name__,"error":str(error),"traceback":traceback.format_exc(),
                 "assertions":CHECKS,"CPU_seconds":time.process_time()-CPU0,"wall_seconds":time.monotonic()-WALL0,
                 "new_compiler_native_VM_execution":False}
        if OUT.exists() and not (OUT/"FAILURE.json").exists():write(OUT/"FAILURE.json",enc(failure))
        print(json.dumps(failure,sort_keys=True),flush=True)
        raise
