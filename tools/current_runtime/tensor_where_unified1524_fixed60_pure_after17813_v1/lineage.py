#!/usr/bin/env python3
"""Complete fixed60 pure provenance; original20 and all267 producer sources remain exact."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BINDINGS_SHA="953293aba3ef1d4723f8b0cd84d0417aa9cd7def72224a570582206ac0c4f145"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)
def read(path):
    p=Path(path).absolute()
    need(p.resolve(strict=True)==p,"ordinary exact path: "+str(p))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd)
        need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
        pieces=[]
        while True:
            block=os.read(fd,1<<20)
            if not block:break
            pieces.append(block)
        after=os.fstat(fd)
    finally:os.close(fd)
    identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    raw=b"".join(pieces)
    need(identity(before)==identity(after)and len(raw)==before.st_size,"stable whole source read")
    return raw,stat.S_IMODE(before.st_mode)
def module(path,name,pin):
    raw,_=read(path);need(sha(raw)==pin,"whole module identity")
    spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result
def census(root):
    root=Path(root).absolute();need(root.resolve(strict=True)==root and root.is_dir(),"ordinary source root")
    result=set()
    for p in root.rglob("*"):
        s=p.lstat()
        if stat.S_ISDIR(s.st_mode):continue
        need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"no symlink or special source member")
        result.add(p.relative_to(root).as_posix())
    return result
def relative(name):
    p=Path(name)
    need(type(name)is str and not p.is_absolute()and p.as_posix()==name and p.parts
         and all(x not in(".","..","")for x in p.parts),"exact ordinary relative source name")
    return p
_binding_raw,_binding_mode=read(HERE/"bindings.json")
need(sha(_binding_raw)==BINDINGS_SHA and _binding_mode==0o600,"whole non-circular actual binding payload")
BINDINGS=json.loads(_binding_raw)
PRODUCER=Path(BINDINGS["producer"]["directory"])
PRODUCER_SHA=BINDINGS["producer"]["contract"]["sha256"]
FIXED=dict(schema="heptatorch.where1524.fixed60-independent-pure-source-contract.v1",
           source_files=43,parent_files=20,producer_files=267,bindings_sha256=BINDINGS_SHA,
           source_control_suite="fixed60-234-whole-source-authority-format-v1")
def verify_contract(c):
    need(type(c)is dict and set(c)==set(FIXED)|{"local_inputs"},"complete pure contract keys")
    for key,value in FIXED.items():need(canonical(c[key])==canonical(value),"fixed pure contract "+key)
    need(type(c["local_inputs"])is dict
         and set(c["local_inputs"])==set(BINDINGS["package_files"])-{"source-contract.json"},"all42 local rows")
    for name,row in c["local_inputs"].items():
        relative(name)
        need(type(row)is dict and set(row)=={"bytes","sha256","mode"}
             and type(row["bytes"])is int and row["bytes"]>=0
             and type(row["mode"])is int and row["mode"]==BINDINGS["package_modes"][name]
             and type(row["sha256"])is str and len(row["sha256"])==64
             and all(x in"0123456789abcdef"for x in row["sha256"]),"exact whole source row "+name)
    return c
def validate_source_map(c,values):
    verify_contract(c)
    need(type(values)is dict and set(values)==set(BINDINGS["package_files"]),"entire43 pure source population")
    for name,row in c["local_inputs"].items():
        actual=values[name]
        need(type(actual)is dict and set(actual)=={"text","mode"}and type(actual["text"])is str
             and type(actual["mode"])is int,"full source text and explicit mode")
        raw=actual["text"].encode()
        need(row==dict(bytes=len(raw),sha256=sha(raw),mode=actual["mode"]),"complete local bytes/mode "+name)
    need(values["source-contract.json"]["mode"]==0o600,"fixed whole contract mode")
    return True
def verify_parent20(values):
    manifest=json.loads(values["parent20-manifest.json"]["text"])
    need(set(manifest)=={n[len("parent-mask160/"):]for n in BINDINGS["package_files"]if n.startswith("parent-mask160/")}
         and len(manifest)==20,"complete retained parent20 names")
    for name,row in manifest.items():
        current=values["parent-mask160/"+name];raw=current["text"].encode()
        need(row==dict(bytes=len(raw),sha256=sha(raw),mode=current["mode"]),"whole retained parent "+name)
    raw=values["parent-mask160/source-contract.json"]["text"].encode()
    need(sha(raw)==BINDINGS["parent"]["contract"]["sha256"]and len(raw)==BINDINGS["parent"]["contract"]["bytes"],
         "whole actual closed masked160 contract")
    parent=json.loads(raw)
    need(set(parent["local_inputs"])==set(manifest)-{"source-contract.json"},"all19 original parent local rows")
    for name,row in parent["local_inputs"].items():need(row==manifest[name],"entire original parent row")
    for name,row in BINDINGS["unchanged_decoders"].items():
        need(name in("evidence.py","replay.py","boundary.py","transport.py")
             and values[name]==values["parent-mask160/"+name]and row==manifest[name],
             "four complete closed decoders remain byte-identical")
    return manifest
def restore_chunks(chunks,side):
    need(type(chunks)is list and chunks,"complete ordered source derivation")
    result=[]
    for row in chunks:
        need(type(row)is dict and set(row)=={"before","after"}
             and type(row["before"])is str and type(row["after"])is str,"whole derivation segment")
        result.append(row[side])
    return "".join(result)
def verify_derivations(values):
    d=json.loads(values["source-derivation.json"]["text"])
    need(d["schema"]=="heptatorch.where1524.fixed60-pure-complete-source-derivation.v1"
         and set(d["modules"])=={"lineage.py","read_record.py","source_controls.py"},
         "three entire active module derivations from complete actual parent")
    for name,row in d["modules"].items():
        old=values["parent-mask160/"+name]["text"];new=values[name]["text"]
        need(row["before_text"]==old and row["after_text"]==new
             and row["before_sha256"]==sha(old.encode())and row["after_sha256"]==sha(new.encode())
             and restore_chunks(row["chunks"],"before")==old and restore_chunks(row["chunks"],"after")==new,
             "entire forward/inverse source including every original line "+name)
    a=d["authority_helper"]
    old=values["parent-mask160/evidence.py"]["text"]
    need(old.count(a["extracted_before"])==1 and a["original_evidence_file_unchanged"]is True,
         "new append-only helper has an exact complete original function source")
    cur=a["extracted_before"]
    for edit in a["edits"]:
        need(edit["count"]==1 and cur.count(edit["before"])==1,"one exact H helper edit")
        cur=cur.replace(edit["before"],edit["after"],1)
    need(cur==a["derived_function"],"entire append-only H helper forward")
    for edit in reversed(a["edits"]):
        need(cur.count(edit["after"])==1,"one exact H helper inverse")
        cur=cur.replace(edit["after"],edit["before"],1)
    need(cur==a["extracted_before"]and a["new_module"]==values["authority.py"]["text"],
         "whole original helper recovered and complete new wrapper retained")
    return True
def verify_request(request,intent):
    need(type(intent)is dict and type(request)is dict
         and canonical(request)==canonical(intent["request"])==canonical(BINDINGS["native"]["request"]),
         "entire actual request equals complete reviewed intent")
    need(sha(canonical(request).encode())==BINDINGS["native"]["request_canonical_sha256"],
         "original whole request canonical SHA")
    return True
def verify_source_gate(E,A):
    cfg=BINDINGS["producer_source"];values={}
    for name,row in cfg["physical_files"].items():
        raw=E.read(row["path"],row["sha256"])
        need(len(raw)==row["bytes"]and E.FILES[str(Path(row["path"]).absolute())]["mode"]==row["mode"],
             "complete original qualifier SOURCE output "+name)
        values[name]=json.loads(raw)
    need(set(values)=={"report.json","reference-binding.json","changed-observer-controls.json",
                      "protocol-source-plan.json","source-proof.json","input-inventory.json"},
         "six exact actual qualifier SOURCE outputs")
    report=values["report.json"]
    need(set(report["output_files"])==set(values)-{"report.json"}and len(values["input-inventory.json"])==3349,
         "whole original SOURCE output/input populations")
    for name,row in report["output_files"].items():
        E.validate_file_record(row);p=cfg["physical_files"][name]
        need({k:row[k]for k in("bytes","sha256","mode")}=={k:p[k]for k in("bytes","sha256","mode")},
             "whole original output rows with all historical physical metadata retained")
    value=E.jsonfile(HERE/"producer-SOURCE-original-H.json",cfg["root_standard_original_authority"]["sha256"])
    proof=A.producer_source(value,report,BINDINGS,E)
    return proof
def verify_sources(expected):
    need(str(HERE)==BINDINGS["pure_directory"],"one exact new pure source namespace")
    raw,mode=read(HERE/"source-contract.json")
    need(sha(raw)==expected and mode==0o600,"exact external pure contract SHA and mode")
    c=verify_contract(json.loads(raw))
    need(census(HERE)==set(BINDINGS["package_files"]),"strict complete source census, no ignored members")
    values={}
    for name in BINDINGS["package_files"]:
        b,m=read(HERE/relative(name));values[name]=dict(text=b.decode("utf-8"),mode=m)
    validate_source_map(c,values);verify_parent20(values);verify_derivations(values)
    pc_raw,pc_mode=read(PRODUCER/"source-contract.json")
    cfg=BINDINGS["producer"]
    need(pc_raw==values["producer-source-contract.json"]["text"].encode()
         and sha(pc_raw)==cfg["contract"]["sha256"]and len(pc_raw)==cfg["contract"]["bytes"]
         and pc_mode==cfg["contract"]["mode"],"whole actual producer contract and original0644 mode")
    producer_contract=json.loads(pc_raw);manifest=json.loads(values["producer-source-manifest.json"]["text"])
    need(type(manifest)is list and len(manifest)==267 and len(producer_contract["local_inputs"])==266,
         "whole267 producer source population")
    names=set()
    for row in manifest:
        name=row["path"];relative(name)
        need(name not in names and row["source_path"]==str(PRODUCER/name),"unique exact original source path")
        names.add(name);b,m=read(PRODUCER/name)
        need(len(b)==row["bytes"]and sha(b)==row["sha256"]and m==row["mode"]
             and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"],
             "complete original producer bytes/mode/Git "+name)
        if name!="source-contract.json":
            need(producer_contract["local_inputs"][name]=={k:row[k]for k in("bytes","sha256","mode")},
                 "every complete original producer contract row")
    need(census(PRODUCER)==names==set(producer_contract["local_inputs"])|{"source-contract.json"},
         "all267 actual producer sources, no projection or edit")
    intent=json.loads(values["reviewed-native-intent.json"]["text"])
    need(sha(values["reviewed-native-intent.json"]["text"].encode())==BINDINGS["native"]["intent"]["sha256"],
         "whole actual original native intent")
    verify_request(intent["request"],intent)
    need(intent["producer"]["directory"]==str(PRODUCER)
         and intent["producer"]["source_contract"]==cfg["contract"]
         and intent["actual_own_SOURCE"]["physical_files"]==BINDINGS["producer_source"]["physical_files"],
         "whole original producer and own SOURCE relationship")
    approval=json.loads(values["root-native-H-approval.json"]["text"])
    need(approval["decision"]=="ALLOW_ONE_EXACT_FRESH_FIXED60_NATIVE_JOB"
         and approval["intent"]==BINDINGS["native"]["intent"]
         and canonical(approval["request"])==canonical(intent["request"])
         and approval["source_edits"]==0 and approval["original_failed16d87_preserved"]is True,
         "complete exact root native H approval")
    roots=[("root-native-H-approval.json",BINDINGS["native"]["root_H_approval"]),
           ("root-native-result-review.json",BINDINGS["native"]["root_result"]),
           ("producer-SOURCE-root-review.json",BINDINGS["producer_source"]["root_closure"]),
           ("root-restoration-review.json",BINDINGS["root_history"]["restoration"]),
           ("root-metadata-semantics-review.json",BINDINGS["root_history"]["metadata_semantics"])]
    for name,pin in roots:
        b=values[name]["text"].encode()
        need(len(b)==pin["bytes"]and sha(b)==pin["sha256"],"complete literal root evidence "+name)
    need(json.loads(values["root-native-result-review.json"]["text"])["job_id"]==BINDINGS["native"]["job_id"],
         "same original current native result root")
    E=module(HERE/"evidence.py","where60_pure_source_E",c["local_inputs"]["evidence.py"]["sha256"])
    A=module(HERE/"authority.py","where60_complete_original_H",c["local_inputs"]["authority.py"]["sha256"])
    verify_source_gate(E,A)
    return c
def verify_reference_bound(bound,scope):
    need(type(bound)is dict and len(bound["original"])==len(bound["projected"])==len(bound["entries"])==len(bound["origins"])==60,
         "all60 original observations and explicit projections")
    value=dict(entries=bound["entries"],plan=bound["plan"],origins=bound["origins"])
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    need(value==scope and len(raw)==BINDINGS["native"]["physical_scope"]["bytes"]
         and sha(raw)==BINDINGS["native"]["physical_scope"]["sha256"],"whole exact original finite scope")
    need(bound["measured_reference_counts"]==BINDINGS["reference_measured_counts"],"all actual reference counts")
    for index,(original,projected,entry,origin)in enumerate(zip(bound["original"],bound["projected"],bound["entries"],bound["origins"])):
        local=index if index<48 else index-48
        need(original["spec"]["index"]==local and entry["index"]==index
             and origin["native_case_index"]==index and origin["reference_case_index"]==local,
             "every original row/order and explicit corpus origin")
        if index==40:
            need(projected is None and entry["qualification_scope"]=="REFERENCE_ONLY_CONSTRUCTOR_BOUNDARY",
                 "original constructor40 stays outside native numerical qualification")
        else:
            need(type(projected)is dict and projected["spec"]["index"]==index
                 and projected["qualification_scope"]==entry["qualification_scope"]
                 and sha(canonical(projected["spec"]).encode())==entry["projected_spec_sha256"],
                 "complete original projected spec and scope")
    return True
def verify_actual_identity(a,c,E):
    n=BINDINGS["native"]
    need(str(a.record)==n["record_directory"]and str(a.authority)==n["authority"]["path"]
         and a.expected_native_job_id==n["job_id"]
         and a.expected_native_report_sha256==n["report"]["sha256"]
         and a.expected_authority_sha256==n["authority"]["sha256"],"all explicit original native bindings")
    need(a.record not in a.authority.parents,"original H is outside the sealed native record root")
    intent=json.loads(read(HERE/"reviewed-native-intent.json")[0])
    value=E.jsonfile(a.authority,a.expected_authority_sha256);verify_request(value["request"],intent)
    need(value["job_id"]==n["job_id"],"one exact original native job")
    return dict(schema="heptatorch.where1524.fixed60-pure-exact-native-request.v1",
                job_id=n["job_id"],reviewed_intent_sha256=n["intent"]["sha256"],
                entire_actual_request_equals_reviewed_intent=True,request=value["request"])
