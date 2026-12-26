"""Offline verification and exact application of the omitted-Mean backward repair."""
import argparse,base64,hashlib,json,os,re,stat,struct,sys,types,zlib
from pathlib import Path
PREFIX="tools/current_runtime/source/"
RR=PREFIX+"runtime.hepta"
UR=PREFIX+"units/scan3920v1_02.hepta"
MR=PREFIX+"manifest.json"
BR="tools/current_runtime/build.py"
STATUS="PASS_MEAN_OMITTED_BACKWARD_MARKER_PORTABLE_STATIC_AND_RECORDED_EVIDENCE"

def need(v,m):
    if not v: raise ValueError(m)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def enc(v):
    return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def read(path):
    p=Path(path)
    need(not any(x.is_symlink() for x in (p,*p.parents)),"symlink input")
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb") as f:
        a=os.fstat(f.fileno())
        need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link input")
        b=f.read();z=os.fstat(f.fileno())
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==
         (z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"changed input")
    return b

def rel(n):
    p=Path(n)
    need(n and not p.is_absolute() and ".." not in p.parts and "\\" not in n and p.as_posix()==n,"relative member")
    return p

def module(raw,name):
    m=types.ModuleType(name);m.__file__=name+".py"
    exec(compile(raw,m.__file__,"exec"),m.__dict__)
    return m

def package(root):
    root=Path(root).absolute()
    lock=json.loads(read(root/"LOCK.json"))
    raw=read(root/"PACKAGE_MANIFEST.json")
    need(pin(raw)==lock["manifest"],"package manifest")
    members=json.loads(raw)["files"]
    need({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}==
         set(members)|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete package membership")
    files={n:read(root/rel(n)) for n in members}
    for n,b in files.items(): need(pin(b)==members[n],"package pin "+n)
    projection=json.loads(files["METADATA_PROJECTION.json"])
    count=0
    for row in projection["files"]:
        raw=files[row["file"]]
        need(pin(raw)==row["public"],"public projection file")
        if row["structured_json"]:
            obj=json.loads(raw)
            for item in row["tensor_fields"]:
                parent=obj
                for key in item["path"][:-1]:parent=parent[key]
                need(parent["dtype"]=="torch.float32" and parent["shape"]==[1,2,1,2],"fixed F32 tensor context")
                value=parent[item["path"][-1]]
                need(set(value)=={"encoding","octets","original_hex_pin"} and
                     value["encoding"]=="original-F32-hex-octets.v1" and
                     value["octets"]==item["octets"] and len(value["octets"])==16 and
                     all(type(x) is int and 0<=x<=255 for x in value["octets"]),"complete original16 octets")
                text=bytes(value["octets"]).hex()
                need(pin(text.encode())==value["original_hex_pin"]==item["original_hex_pin"],"exact original hexadecimal bytes")
                parent[item["path"][-1]]=text
                count+=1
            need(pin(enc(obj))==row["identity_projected"],"whole JSON representation inverse")
        else:
            need(not row["tensor_fields"] and pin(raw)==row["identity_projected"],"plain projected text")
    need(count==15,"all fifteen typed numerical representations")
    return files,lock

def unpack(files,index):
    row=json.loads(files[index]);parts=[]
    for p in row["chunks"]:
        b64=files[p["file"]]
        need(pin(b64)==p["encoded"],"encoded object chunk")
        compressed=base64.b64decode(b64,validate=True)
        need(pin(compressed)==p["compressed"],"compressed object chunk")
        z=zlib.decompressobj()
        raw=z.decompress(compressed,524289)
        need(z.eof and not z.unused_data and not z.unconsumed_tail and len(raw)<=524288,
             "bounded complete object chunk")
        need(pin(raw)==p["raw"] and p["offset"]==sum(map(len,parts)),"raw object chunk")
        parts.append(raw)
    raw=b"".join(parts);need(pin(raw)==row["whole"],"complete object")
    return raw

def elf(raw):
    need(len(raw)>=64 and raw[:6]==b"\x7fELF\x02\x01","ELF64 little endian")
    hdr=struct.unpack_from("<16sHHIQQQIHHHHHH",raw)
    need(hdr[1]==1 and hdr[2]==62 and hdr[11]==64,"x86-64 relocatable")
    off,n,strings=hdr[6],hdr[12],hdr[13]
    need(0<n and off+64*n<=len(raw) and strings<n,"section header bounds")
    rows=[struct.unpack_from("<IIQQQQIIQQ",raw,off+64*i) for i in range(n)]
    tab=rows[strings];names=raw[tab[4]:tab[4]+tab[5]]
    def name(i):
        end=names.find(b"\0",i);need(0<=i<end<=len(names),"section name")
        return names[i:end].decode("ascii")
    textbytes=0;relocations=0
    for r in rows:
        if r[1]!=8:need(r[4]+r[5]<=len(raw),"section content bounds")
        s=name(r[0]) if r[0] else ""
        if s==".text":textbytes+=r[5]
        if r[1] in (4,9):
            need(r[9] in (24,16) and r[5]%r[9]==0,"relocation entry size")
            relocations+=r[5]//r[9]
    return {"bytes":len(raw),"text_bytes":textbytes,"relocations":relocations}

def local_proof(files):
    T=module(files["TRANSFORM.py"],"original_marker_transform")
    V=module(files["INDEPENDENT_VERIFIER.py"],"original_marker_verifier")
    M=module(files["original/build.py"],"original_builder")
    b=files["source/sd_validate_metadata.before.hepta"]
    a=files["source/sd_validate_metadata.after.hepta"]
    ob=files["source/scan3920v1_02.before.hepta"]
    oa=files["source/scan3920v1_02.after.hepta"]
    dimensions=files["source/sd_validate_original_dimensions.hepta"]
    need(T.transform(b)==a and T.inverse(a)==b,"original whole function forward/reverse")
    need(ob.count(b)==oa.count(a)==1 and ob.replace(b,a)==oa and oa.replace(a,b)==ob,
         "complete owner forward/reverse")
    pb,pa=M.parse_source(ob,unit=True),M.parse_source(oa,unit=True)
    need(pb["definitions"][T.TARGET]==b and pa["definitions"][T.TARGET]==a,"owner target")
    dimension_name="sd_validate_original_dimensions"
    dimension_parsed=M.parse_source(b"hia-asm.v1 hepta.hia.program.v8 marker_dimension_contract\n"+dimensions)
    dimension_scope=json.loads(files["evidence/complete-caller-scope.json"])["original_dimension_validator"]
    need(set(dimension_parsed["definitions"])=={dimension_name} and
         pin(dimensions)=={k:dimension_scope[k] for k in("bytes","sha256")},"complete original common validator body")
    need(dimension_name not in pb["definitions"] and dimension_name not in pa["definitions"] and
         pb["imports"][dimension_name]==pa["imports"][dimension_name]==
         dimension_parsed["signatures"][dimension_name],"unchanged external common validator typed ABI")
    for k in ("signatures","imports","exports","calls"):
        need(pb[k]==pa[k],"complete unchanged owner "+k)
    need(set(pb["definitions"])==set(pa["definitions"]) and
         [n for n in pb["definitions"] if pb["definitions"][n]!=pa["definitions"][n]]==[T.TARGET],
         "only the intended original function changes")
    proof=json.loads(files["evidence/typed-symbolic.json"])
    actual=proof["actual_original_sample"]["input"]
    census=json.loads(files["evidence/actual-failure-census.json"])
    node=census["all_live_descriptors84"][str(actual["node_index"])]
    need(node[5]==actual["kind"]==63324 and node[23]==actual["word184"]==
         72057594049462272 and node[0]==actual["rank"]==0,"original observed failure")
    repeated=V.verify(b,a,pa["signatures"],dimensions,actual)
    need(enc(repeated)==enc(proof),"complete original independent proof repeated")
    inverse=json.loads(files["evidence/complete82-14-inverse.json"])
    for k,v in (("whole_function_before",b),("whole_function_after",a),
                ("whole_owner_before",ob),("whole_owner_after",oa)):
        need(inverse[k].encode()==v,"original inverse "+k)
    need(inverse["whole_manifest_before"].encode()==files["source/manifest.before.json"] and
         inverse["whole_manifest_after"].encode()==files["source/manifest.after.json"],"whole manifests")
    before=json.loads(files["BEFORE96.json"]);after=json.loads(files["AFTER96.json"])
    need(before["source82"]==inverse["before_source82"] and after["source82"]==inverse["after_source82"],
         "all82 original inverse pins")
    need(before["client14"]==after["client14"]==inverse["client14_before"]==
         inverse["client14_after"] and len(after["client14"])==14,"all14 unchanged")
    need(len(before["source82"])==len(after["source82"])==82 and
         {r for r in before["source82"] if before["source82"][r]!=after["source82"][r]}=={RR,UR,MR},
         "exact three complete source changes")
    scope=json.loads(files["evidence/complete-caller-scope.json"])
    need(set(scope["incoming"])=={"sd_backward","sd_expand_gradient_layout","triangle60011_previous_partial_check_node"},
         "all actual incoming functions")
    calls=0
    for n,row in scope["incoming"].items():
        body=row["whole_body"].encode()
        need(pin(body)==row["pin"],"whole incoming function")
        parsed=M.parse_source(b"hia-asm.v1 hepta.hia.program.v8 marker_caller_contract\n"+body)
        need([[x.decode() for x in v] for v in parsed["signatures"][n]]==row["ABI"],"incoming ABI")
        count=M.CALL.findall(body).count(T.TARGET.encode())
        need(count==row["exact_calls"],"exact incoming calls")
        if row["owner"]==T.OWNER:need(pb["definitions"][n]==pa["definitions"][n]==body,"local caller preserved")
        calls+=count
    need(calls==4 and M.LIMITS==after["original14_limits"]==before["original14_limits"],"original scope/14limits")
    need(pa["functions"]==159 and len(pa["signatures"])==205,"owner definitions/signatures")
    return {"before":pin(b),"after":pin(a),"owner_before":pin(ob),"owner_after":pin(oa),
            "typed_blocks_before":proof["typed_before"]["blocks"],"typed_blocks_after":proof["typed_after"]["blocks"],
            "all_u64_symbolic_paths":len(proof["repaired_region_paths"]),
            "concrete_bit_partitions":proof["all_u64_contract"][0]["partition_count"],
            "illegal_counterexamples":len(proof["illegal_high_bit_and_other_node_counterexamples"]),
            "incoming_functions":3,"incoming_calls":4,"whole_owner_inverse":True,
            "original14_limits":M.LIMITS},M,T

def recorded_evidence(files):
    authority=json.loads(files["evidence/six-behavior-authority.json"])
    need(authority["status"]=="SIX_SEPARATE_ACTUAL_COMPLETIONS_ALL_FULL0" and len(authority["jobs"])==6,
         "six recorded actual jobs")
    summaries={}
    for job in authority["jobs"]:
        actual=job["actual_status"];streams=job["full_api"]
        need(actual["state"]=="succeeded" and actual["exit_code"]==0 and actual["output_complete"]
             and actual["output_durable"] and not actual["cancelled"] and not actual["timed_out"],"actual full0")
        need(streams["stdout"]["eof"] and streams["stderr"]["eof"] and streams["stderr"]["text"]=="","full original streams")
        need(len(job["original_runtime_files"])==5,"true argv-mode five durable files")
        durable={Path(x["path"]).name:x for x in job["original_runtime_files"]}
        request=json.loads(durable["request.json"]["utf8"])
        end=json.loads(durable["exit.json"]["utf8"])
        need(request["job_id"]==job["job_id"] and request["launch_nonce"]==job["nonce"] and end["exit_code"]==0,
             "runtime identity and exit")
        need(durable["stdout.log"]["utf8"]==streams["stdout"]["text"] and durable["stderr.log"]["utf8"]=="",
             "durable and API streams")
        r=json.loads(job["whole_main_report"])
        name=job["name"]
        need(r["status"]==job["status"],"original main report status")
        if name!="setter13":
            need(r["native"]["sha256"]==json.loads(files["RECORDED_RESULTS.json"])["native"]["sha256"],"same recorded image")
            for stage,value in r["stages"].items():
                p=value["process"]
                need(p["started"] and p["exit_code"]==0 and p["timeout_seconds"]==300 and p["stdout_EOF"]
                     and p["stderr_EOF"] and p["stderr_bytes"]==0 and not p["forced_cleanup"]
                     and not p["running_descendants_after_cleanup"],"each original bounded child")
            need(request["timeout_seconds"]==1200 and request["memory_max_bytes"] is None,"original suite outer resource")
        else:need(request["timeout_seconds"]==300 and request["memory_max_bytes"] is None and len(r["cases"])==13,"setter original budget/cases")
        summaries[name]={"status":r["status"],"recorded_stdout_bytes":actual["log_bytes"]["stdout"]["stored"]}
    g=json.loads(files["evidence/behavior/gradient20/main.json"])
    need(g["original_sample_specifications"]==20 and g["native_mean_calls"]==60 and
         g["native_backward_calls"]==40 and g["original_native_assertions"]==40 and g["numerical_success"],"original20 counts")
    gn=json.loads(files["evidence/behavior/gradient20/native.json"])
    need(gn["replay"]=={"all_wire_bytes_equal":True,"frames":7314,"owner_reads":203} and gn["audit"]
         and gn["owner"]["all_eight_tables_checked"] and gn["owner"]["only_descriptor_pages_remain"],"gradient Owner and replay")
    gc=json.loads(files["evidence/behavior/gradient20/original_comparison.json"])
    need(gc["status"]=="OBSERVED_ORIGINAL_MEAN_GRADIENT_COMPARISON","original gradient comparer")
    build=json.loads(files["evidence/cold-build.json"])
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"] and not build["objects_reused"]
         and len(build["processes"])==65 and len(build["units"])==64,"recorded complete65")
    for p in build["processes"]:
        need(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0,
             "every recorded compiler/linker result")
    need(build["limits"]==json.loads(files["AFTER96.json"])["original14_limits"],"recorded cold limits")
    source=json.loads(files["evidence/source-proof.json"])
    need(source["status"]=="PASS_SOURCE_ONLY" and len(source["obligations"])==7 and
         "mean_omitted_backward_marker" in source["obligations"] and source["functions"]==4415,
         "recorded new source and marker obligation")
    need(source["external_calls_after"]==24227,"recorded calls")
    b,a=unpack(files,"objects/before.json"),unpack(files,"objects/after.json")
    objects={"before":elf(b),"after":elf(a)}
    need(pin(a)["sha256"]==next(x["object_sha256"] for x in build["units"] if x["name"]=="scan3920v1_02"),
         "new object and original65 report")
    return {"recorded_suites":summaries,"objects":objects,"recorded_compiler_processes":64,
            "recorded_linker_processes":1,"compiler_or_native_or_Torch_reexecuted":False,
            "full3918_or35_qualification_inferred":False}

def verify_local(root):
    files,lock=package(root)
    local,M,T=local_proof(files)
    observed=recorded_evidence(files)
    return {"status":STATUS,"local_replay":local,"recorded_evidence":observed,
            "SOURCE_admission_executed":False,"compiler_executed":False,"native_executed":False,
            "Torch_executed":False,"all_package_files_verified":len(files)+2,
            "complete_PyTorch_rewrite":False}

def apply_to_source(source,clients,root):
    files,lock=package(root)
    local,M,T=local_proof(files)
    before=json.loads(files["BEFORE96.json"]);after=json.loads(files["AFTER96.json"])
    need(set(source)==set(before["source82"]) and set(clients)==set(before["client14"]),"complete actual input96")
    for n,b in source.items():need(pin(b)==before["source82"][n],"whole before source "+n)
    for n,b in clients.items():need(pin(b)==before["client14"][n],"whole before client "+n)
    need(source[BR]==files["original/build.py"],"original builder exact")
    b=files["source/sd_validate_metadata.before.hepta"];a=T.transform(b)
    need(source[UR]==files["source/scan3920v1_02.before.hepta"] and source[RR].count(b)==1,"exact owner/runtime parent")
    result=dict(source)
    result[UR]=source[UR].replace(b,a,1)
    result[RR]=source[RR].replace(b,a,1)
    result[MR]=files["source/manifest.after.json"]
    for n,raw in result.items():need(pin(raw)==after["source82"][n],"whole after source "+n)
    need({n for n in result if result[n]!=source[n]}=={RR,UR,MR},"exact source changes")
    reverse=dict(result)
    for n in(UR,RR):
        need(reverse[n].count(a)==1,"unique inverse "+n)
        reverse[n]=reverse[n].replace(a,T.inverse(a),1)
    reverse[MR]=files["source/manifest.before.json"]
    need(reverse==source and before["client14"]==after["client14"],"complete 82+14 inverse")
    rootpath=Path("/fixed-marker-source")
    def rd(path,sha=None):
        n=PREFIX+Path(path).relative_to(rootpath).as_posix();raw=result[n]
        if sha is not None:need(pin(raw)["sha256"]==sha,"manifest complete source pin")
        return raw
    runtime,units,summary=M.check_sources(json.loads(result[MR]),rootpath,rd)
    need(summary==after["summary"] and runtime==result[RR] and len(units)==64,"all64 actual typed/owner/ABI/DAG")
    external={e["name"]:sum(t.decode() in p["imports"] for body in p["definitions"].values()
                for t in M.CALL.findall(body)) for e,raw,p in units}
    need(external==after["per_unit_external_calls"] and sum(external.values())==24227,"all actual call boundaries")
    aggregate=M.parse_source(runtime)
    need(aggregate["definitions"]["sd_validate_original_dimensions"]==
         files["source/sd_validate_original_dimensions.hepta"],"actual complete-runtime common validator unchanged")
    for name,row in json.loads(files["evidence/complete-caller-scope.json"])["incoming"].items():
        need(aggregate["definitions"][name]==row["whole_body"].encode(),"all actual caller bodies")
    return result,dict(clients),{"status":"PASS_EXACT_CURRENT96_OMITTED_MEAN_MARKER_APPLICATION",
             "complete82_14_inverse":True,"all64_typed_owner_ABI_DAG":True,
             "summary":summary,"per_unit_external_calls":external,"local":local}
