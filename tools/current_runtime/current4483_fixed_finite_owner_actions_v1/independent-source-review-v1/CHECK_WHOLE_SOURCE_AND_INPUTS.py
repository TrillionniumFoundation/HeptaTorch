#!/usr/bin/env python3
"""Independent whole input and AST review. No reviewed module or model is run."""
import argparse,ast,base64,hashlib,io,itertools,json,re,subprocess,sys,time,zipfile,zlib
from pathlib import Path
import yaml
IDS={"main":"75289afb9e6701d0463df391af1c33b19e885355","finite":"2ca105433b4c9c1ad0ed9cd3d900318a246daf80","origin":"2e24b892a0ed2afe99c94c9aa8b406fadb1df7e9","zip":"650af28702646d3ca123c4c8a30e87ff2fcc839b","runner":"8de44c7efe6e5f44e46f082ac77df6cc0e342c3e","old_model":"0262b2bef57303ad656412ddc00413683753168b","model":"8b2e4546efdf2e35bb7c1683973cb55493a34b1b","derive":"aab179d61c89d8a6465e0267c4a19ae4d37c27e3","relation":"9c5ac940f99ec3aec61347bad12de83c825b9554","bridge":"1c85b40ba835899f5f024ddc803ca5575352278b","capture":"3b1e3e7ba84091b03e4b85b3db54a2b48950b211","workflow":"8ddf9f172541ea7d3163713959f2343f84db06fa","builder":"bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376","gate":"6b6b27cae814524d9ae1a6306364d39ecc55a92f"}
WORDS=("getw","getr","putw","so_uget","so_uput","object_address","dptr")
QUERY=("native_f32_graph_external_owner_r46_v1","rankn_previous_public_node","native_half_complex_owned_graph_type_admit_r47_v1","to_view_base_node")
def need(x,m):
    if not x:raise AssertionError(m)
def pin(x):return {"bytes":len(x),"sha256":hashlib.sha256(x).hexdigest()}
def lit(x):
    if isinstance(x,ast.BinOp)and isinstance(x.op,ast.LShift):return lit(x.left)<<lit(x.right)
    if isinstance(x,ast.Call)and ast.unparse(x.func)=="dict":return {n.arg:lit(n.value)for n in x.keywords}
    if isinstance(x,ast.Call)and ast.unparse(x.func)=="json.loads":return json.loads(lit(x.args[0]))
    if isinstance(x,ast.Dict):return {lit(k):lit(v)for k,v in zip(x.keys,x.values)}
    if isinstance(x,(ast.Tuple,ast.List)):
        r=[lit(n)for n in x.elts];return tuple(r)if isinstance(x,ast.Tuple)else r
    return ast.literal_eval(x)
def assignment(t,n):
    a=[x.value for x in t.body if isinstance(x,ast.Assign)and any(isinstance(v,ast.Name)and v.id==n for v in x.targets)]
    need(len(a)==1,"one assignment "+n);return lit(a[0])
def definition(t,n):return next(x for x in t.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name==n)
def loop(t,n,iterator=None):
    a=[x for x in t.body if isinstance(x,ast.For)and ast.unparse(x.target)==n and(iterator is None or ast.unparse(x.iter)==iterator)];need(len(a)==1,"one loop "+n);return a[0]
def hia(raw):
    out={}
    for m in re.finditer(rb"^fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\([^\n]*\) entry\((\w+)\)\n([\s\S]*?)^end\n",raw,re.M):
        n=m[1].decode();need(n not in out,"no duplicate HIA function "+n);out[n]=m[0]
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("--blobs",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();started=time.monotonic()
    cache={};reads=[]
    def read(sha,want=None):
        if sha not in cache:
            w=json.loads((a.blobs/(sha+".json")).read_bytes());raw=w["content"].encode()
            need(w["git_blob_sha"]==sha and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==sha,"complete Git body identity")
            cache[sha]=raw;reads.append({"git_blob_sha":sha,**pin(raw),"whole_bytes_rehashed":True})
        if want is not None:need(pin(cache[sha])=={k:want[k]for k in("bytes","sha256")},"complete expected size and SHA256")
        return cache[sha]
    src={k:read(v).decode()for k,v in IDS.items()}
    finite=json.loads(src["finite"]);origin=json.loads(src["origin"]);zr=json.loads(src["zip"])
    for ledger,count in((finite,15),(origin,93)):
        need(len(ledger["files"])==count and len({x["name"]for x in ledger["files"]})==count,"entire closed delivery")
        for r in ledger["files"]:read(r["git_blob_sha"],r)
    trees={k:ast.parse(src[k])for k in("main","runner","old_model","model","bridge","capture","builder","gate")}
    ast_rows=[]
    for row in finite["files"]+origin["files"]:
        if row["name"].endswith(".py"):
            tree=ast.parse(read(row["git_blob_sha"]));ast_rows.append({"name":row["name"],"git_blob_sha":row["git_blob_sha"],"nodes":sum(1 for _ in ast.walk(tree))})
    pins=assignment(trees["main"],"PINS")
    for role,key in(("finite","finite_delivery"),("origin","origin_delivery"),("zip","zip_readback")):need(pins[key]=={"git_blob_sha":IDS[role],**pin(read(IDS[role]))},"main complete frozen input root")
    runtime_pin=pins["runtime"];need(runtime_pin==assignment(trees["runner"],"RUNTIME")==assignment(trees["model"],"RUNTIME"),"same exact current runtime")
    controls=assignment(trees["runner"],"CONTROLS")
    expected={r["name"][9:]:{k:r[k]for k in("bytes","sha256","git_blob_sha")}for r in finite["files"]if r["name"].startswith("controls/")}
    need(len(controls)==8 and controls==expected,"all eight exact original controls")
    need(assignment(trees["runner"],"WORDS")==WORDS and assignment(trees["runner"],"ROOT_CUTS")==QUERY,"all original 7word and4Query cuts")
    limits=assignment(trees["builder"],"LIMITS");need(len(limits)==14 and limits==assignment(trees["gate"],"LIMITS"),"original fourteen source/native budgets")
    derive=json.loads(src["derive"]);need(derive["before"]["whole_utf8"]==src["old_model"]and derive["after"]["whole_utf8"]==src["model"],"whole model endpoints")
    body=src["old_model"];steps=[]
    for before,after in assignment(trees["bridge"],"EXPECTED_EDITS"):
        need(body.count(before)==1,"unique allowed model edit");at=body.index(before);steps.append({"offset":len(body[:at].encode()),"before_utf8":before,"after_utf8":after});body=body[:at]+after+body[at+len(before):]
    need(len(steps)==2 and steps==derive["exact_edits"]and body==src["model"],"only runtime pin and function population edits")
    inverse=body.encode()
    for step in reversed(steps):
        at=step["offset"];b=step["after_utf8"].encode();need(inverse[at:at+len(b)]==b,"complete inverse span");inverse=inverse[:at]+step["before_utf8"].encode()+inverse[at+len(b):]
    need(inverse==src["old_model"].encode(),"entire original model exact inverse")
    need(ast.dump(definition(trees["old_model"],"VM"),include_attributes=False)==ast.dump(definition(trees["model"],"VM"),include_attributes=False),"entire original VM AST unchanged")
    m=definition(trees["model"],"main");node=loop(m,"action");axes=[]
    for name,values in(("action",(2,3)),("error",(0,5,6,7)),("family",(0,217,220)),("view",(False,True))):
        need(ast.unparse(node.target)==name and lit(node.iter)==values,"all nested original case values");axes.append(values)
        if name!="view":node=loop(node,{"action":"error","error":"family","family":"view"}[name])
    normal=list(itertools.product(*axes));adverse=lit(loop(m,"error").iter);headers=lit(loop(m,"(label, limit, mode)").iter);mutants=lit(loop(m,"(label, previous, replacement)").iter)
    need(len(normal)==48 and adverse==(3,5,6,7),"all52 normal and adversarial entries")
    need(headers==[("ordinary",4,"one"),("empty-first",4,"empty"),("partial-empty",513,"hole"),("duplicate-pages",513,"duplicate"),("max-all-empty",65536,"empty"),("max-partial",65536,"one"),("max-duplicate-pages",65536,"duplicate")],"all7 complete original headers")
    need(ast.unparse(loop(m,"n","range(96)").iter)=="range(96)"and[x[0]for x in mutants]==["omit-scratch","omit-reply"],"all96 truncations and2 actual-mutant obligations")
    max_spans=("w=bytearray(base);init.put(w,8,65536)","for i in range(256):init.put(w,4096+8*i,baseptr);init.put(w,6144+8*i,basehandle)","b=bytearray(529472)","v.run('owner_inspect_journal_transfer',[w,o,r,b,65536,False])","v.run('owner_inspect_journal_transfer',[w,o,r,b,65536,True])","before==(bytes(w),bytes(o),bytes(r))","descriptor_words=65535,pages=256","self.steps<20000000")
    need(all(x in src["model"]for x in max_spans),"all original65536alias maximum save/restore and whole buffers retained")
    cut_names=[]
    for node in definition(definition(trees["model"],"VM"),"run").body:
        if isinstance(node,ast.If)and isinstance(node.test,ast.Compare)and isinstance(node.test.left,ast.Name)and node.test.left.id=="name":
            x=lit(node.test.comparators[0]);cut_names.extend(x if isinstance(x,tuple)else[x])
    need(len(cut_names)==11 and set(cut_names)==set(WORDS+QUERY),"exact original word and Query dispatch cuts")
    parts=sorted([x for x in origin["files"]if x["name"].startswith("original-zip-transport/")],key=lambda x:x["index"]);need(len(parts)==61,"all61 original transport parts")
    decoded=[];offset=0;part_rows=[]
    for i,row in enumerate(parts):
        obj=json.loads(read(row["git_blob_sha"]));body=base64.b64decode(obj["base64"],validate=True)
        need(base64.b64encode(body).decode()==obj["base64"]and obj["index"]==i and obj["offset"]==offset and obj["is_final_part"]is(i==60),"whole ordered canonical part")
        need(obj["run_id"]==53040658054 and obj["artifact_id"]==18365299989 and pin(body)=={k:obj[k]for k in("bytes","sha256")}and obj["full_zip_bytes"]==pins["zip"]["bytes"]and obj["full_zip_sha256"]==pins["zip"]["sha256"],"original role part and full archive pin")
        part_rows.append({"index":i,"offset":offset,**pin(body)});offset+=len(body);decoded.append(body)
    archive=b"".join(decoded);del decoded;need(pin(archive)==pins["zip"]==origin["original_zip"]==zr["zip"],"entire originalZIP identity")
    expected={x["name"]:x for x in zr["files"]};members=[];runtime=None
    with zipfile.ZipFile(io.BytesIO(archive))as z:
        infos=z.infolist();need(len(infos)==263 and len({x.filename for x in infos})==263 and set(x.filename for x in infos)==set(expected),"whole263 central-member population")
        for info in infos:
            want=expected[info.filename];need(not info.is_dir()and not(info.flag_bits&1)and info.compress_type in(0,8),"original regular unencrypted member")
            need(info.file_size==want["bytes"]and info.compress_size==want["compressed_bytes"]and info.CRC==int(want["crc32"],16),"complete expected central metadata")
            with z.open(info)as f:body=f.read();need(f.read()==b"","complete member EOF")
            need(pin(body)=={k:want[k]for k in("bytes","sha256")}and zlib.crc32(body)==info.CRC,"whole member CRC and SHA256")
            members.append({"name":info.filename,**pin(body),"CRC32":format(info.CRC,"08x"),"whole_EOF":True})
            if info.filename=="preparation/composition/package/source82/tools/current_runtime/source/runtime.hepta":runtime=body
    need(sum(x["bytes"]for x in members)==68798769 and runtime is not None and pin(runtime)==runtime_pin,"whole exact expanded original and currentruntime")
    rel=json.loads(src["relation"]);old=rel["before"]["whole_utf8"].encode();new=rel["after"]["whole_utf8"].encode()
    need(pin(old)==assignment(trees["runner"],"OLD")and pin(new)==assignment(trees["runner"],"NEW"),"entire original/currentOwner bodies")
    core=hia(runtime);oldf=hia(old);newf=hia(new);need(len(core)==4483 and len(oldf)==10 and len(newf)==12 and not(set(core)&set(newf)),"complete distinct body populations4483+12")
    need(set(oldf).issubset(newf)and all(oldf[n]==newf[n]for n in oldf if n!="step_impl"),"nine originalOwner bodies unchanged")
    inventory=[{"role":role,"function":n,**pin(body)}for role,fs in(("runtime",core),("old_Owner",oldf),("current_Owner",newf))for n,body in sorted(fs.items())]
    for role,target in(("main","component.main"),("runner","model.main")):
        need(len([x for x in ast.walk(trees[role])if isinstance(x,ast.Call)and ast.unparse(x.func)==target])==1,"one same-process call")
        rl={ast.unparse(x.args[0]):lit(x.args[1])for x in ast.walk(trees[role])if isinstance(x,ast.Call)and ast.unparse(x.func)=="resource.setrlimit"}
        need(rl["resource.RLIMIT_CPU"]==(90,90)and rl["resource.RLIMIT_AS"]==(2147483648,2147483648),"original90CPU2GiB exact limits")
    bound_spans=('pairs["MemoryMax"]=="2147483648"','manager_seconds(pairs["RuntimeMaxUSec"])==120','pairs["LimitCPU"]=="90"','pairs["LimitAS"]=="2147483648"','pairs["KillMode"]=="control-group"','values["memory.max"].strip()=="2147483648"','cpu_stat["usage_usec"]<90000000','elapsed<120 and cpu<90','pairs["MainPID"])==os.getpid()','pairs["ExecMainPID"])==os.getpid()','first["properties"]["InvocationID"]==last["properties"]["InvocationID"]')
    need(all(x in src["main"]for x in bound_spans),"all actual same-unit cgroup/resource predicates retained")
    scope_spans=('"full_SOURCE_admission":None','"Core_gate_grant_issued":False','"runtime_qualified":False','"native_executed":False','"whole_Owner_semantic_equivalence":None','"full_pytorch_rewrite_complete":False')
    need(all(x in src[r]for r in("main","runner")for x in scope_spans),"all original finite-only scope denials retained")
    wf=yaml.safe_load(src["workflow"]);need(wf["on"]=={"push":{"branches":["main"],"paths":["tools/current_runtime/current4483_fixed_finite_owner_actions_v1/TRIGGER.json"]}},"fixed trigger alone")
    need(wf["permissions"]=={"contents":"read"}and len(wf["jobs"])==1,"one read-only job")
    job=wf["jobs"]["finite-owner"];need(job["if"]=="$"+"{{ github.event_name == 'push' && github.run_attempt == 1 }}"and job["timeout-minutes"]==10,"first new attempt only")
    scripts=[x["run"]for x in job["steps"]if"run"in x];need(len(scripts)==3,"all3 shell stages");shell=[];heredocs=[]
    for i,script in enumerate(scripts):
        proc=subprocess.run(["/bin/bash","-n"],input=script.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE);need(proc.returncode==0 and proc.stdout==proc.stderr==b"","shell syntax only")
        shell.append({"stage":i,"bash_n_exit":0,"bytes":len(script.encode())})
        for j,body in enumerate(re.findall(r"<<'PY'\n([\s\S]*?)^PY$",script,re.M)):
            t=ast.parse(body);heredocs.append({"stage":i,"index":j,"bytes":len(body.encode()),"nodes":sum(1 for _ in ast.walk(t))})
    need(len(heredocs)==5 and scripts[1].count("/usr/bin/systemd-run")==1,"all5 Python heredocs, one service start")
    need(all(x in scripts[1]for x in("--wait --pipe --quiet","--property=MemoryMax=2147483648","--property=RuntimeMaxSec=120s","--property=KillMode=control-group","--property=LimitCPU=90","--property=LimitAS=2147483648")),"whole service original budgets")
    need(assignment(trees["capture"],"FIXED_CONTROLLER")==pin(read(IDS["main"])),"final capture exact main pin")
    report={"schema":"heptatorch.current4483.finite-owner.independent-whole-source-review.v1","status":"PASS_WHOLE_INPUT_AND_STATIC_SOURCE_REVIEW","reviewer":pin(Path(__file__).read_bytes()),"fixed_roles":IDS,"all_whole_Git_input_pins":sorted(reads,key=lambda x:x["git_blob_sha"]),"complete_delivery_counts":{"finite":15,"origin":93,"controls":8},"original_control_AST":ast_rows,"original14_limits":limits,"complete_model_edits":steps,"whole_VM_AST_identical":True,"source_derived_obligations":{"normal48":normal,"adversarial4":adverse,"entry_count":52,"headers7":headers,"truncation96":list(range(96)),"mutants2":mutants,"maximum_aliases":65536,"descriptor_words":65535,"pages":256,"journal_bytes":529472,"full_maximum_source_spans":max_spans,"word7":WORDS,"Query4":QUERY,"extra_whole_entry_cut_in_adversarial4":True},"full_originalZIP":{"pin":pin(archive),"parts61":part_rows,"members263":members,"expanded_bytes":68798769,"old_physical_identity_inherited":False},"complete_body_inventory":inventory,"body_counts":{"core":4483,"oldOwner":10,"newOwner":12,"combined_current":4495},"resource_contract":{"CPU_seconds":90,"wall_seconds":120,"cgroup_and_AS_bytes":2147483648,"whole_checked_predicates":bound_spans,"inner_SIGALRM_replaced_and_cleared":True,"outer_RuntimeMaxSec_required":True},"workflow_syntax":{"shell":shell,"Python_heredocs":heredocs,"only_fixed_trigger":True},"actual_elapsed_seconds":time.monotonic()-started,"Python":sys.version,"model_imported":False,"model_executed":False,"HIA_VM_executed":False,"systemd_started":False,"native_executed":False,"main_ref_changed":False,"full_SOURCE_admission":None,"Core_gate_grant_issued":False,"whole_Owner_semantic_equivalence":None,"runtime_qualified":False,"limits":["Case counts are source/AST obligations, not fresh actual model outcomes.","7word and4Query cuts remain; four adversarial cases add an entry cut.","Complete old bytes do not transfer physical identity or grant SOURCE/Core admission.","The exact outer120s service guard is mandatory because the unchanged inner runner replaces and clears SIGALRM."]}
    need(not a.output.exists(),"create-only own report");out=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();a.output.write_bytes(out);need(a.output.read_bytes()==out,"whole report readback")
    print(json.dumps({"status":report["status"],"report":pin(out),"inputs":len(reads),"members":len(members),"source_bodies":len(inventory),"model_executed":False},sort_keys=True))
if __name__=="__main__":main()
