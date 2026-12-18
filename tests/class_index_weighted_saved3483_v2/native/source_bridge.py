"""Bind the complete weighted candidate before reusing unchanged original observation contracts."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={'bytes': 11372821, 'sha256': '5d5d7f951cc5193d2f61d491ceaf4f222b0ab7955591badc6b71b9ef2f7d244d'}
PARENT=dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"complete ordinary source")
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable source")
    return b
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def recover(raw):
    need(pin(raw)==SOURCE,"entire new weighted source; never a parent native qualification")
    current=module(HERE/"current-source/compose.py","weighted_observer_complete_source")
    inputs=current.source_inputs()
    checker=module(HERE/"current-source/basis-v1/basis-call-checker.py","weighted_observer_complete_parser")
    bodies=checker.functions(raw.decode())
    names=sorted(n for n in bodies if n.startswith("classweight3471_"))
    need(len(bodies)==3483 and len(names)==12,"all complete original and new functions")
    suffix="".join(bodies[n] for n in names)
    text=raw.decode();need(text.endswith(suffix),"whole declared weighted suffix")
    parent=text[:-len(suffix)]
    for name in reversed(current.WRAPPED):
        alias="classweight3471_previous_"+name
        before="fn "+alias+"(";after="fn "+name+"("
        need(bodies[alias].count(before)==1 and parent.count(bodies[name])==1,"unique whole predecessor alias and replacement")
        original=bodies[alias].replace(before,after,1)
        parent=parent.replace(bodies[name],original,1)
    parent=parent.encode();need(pin(parent)==PARENT,"whole original3471 source byte inverse")
    rebuilt,proof,parsed=current.generate(parent)
    need(rebuilt==raw and parsed==bodies and proof["whole_parent_inverse"] is True,"whole current producer independently reproduces observed source")
    controls=current.negative_controls(parent,raw,bodies)
    need(len(controls)==19 and all(r["status"]=="REJECTED" for r in controls),"all original/current mathematical source corruption controls")
    for n,b in inputs.items():need(read(HERE/"current-source"/n)==b,"all complete source inputs unchanged")
    return parent,dict(source=SOURCE,parent=PARENT,complete_producer_proof=proof,negative_controls=controls,
        original203_and12_qualification_transferred=False,native_executed=False,Torch_executed=False)
def verify(raw,kind):
    parent,current=recover(raw)
    need(kind in ("ownership_source","protocol_contract"),"explicit original observer source contract")
    old=module(HERE/"basis-native3483-v1/basis-native3471"/(kind+".py"),"weighted_original_"+kind)
    result=old.verify(parent)
    return dict(status="PASS_COMPLETE_WEIGHTED_SOURCE_AND_ORIGINAL_OBSERVER_CONTRACT",source=SOURCE,
        complete_current_source=current,complete_original_contract=result,
        numerical_qualification_transferred=False,native_executed=False,Torch_executed=False)
