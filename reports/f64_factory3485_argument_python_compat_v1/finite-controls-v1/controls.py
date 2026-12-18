"""Finite compatibility-source controls. No complete HIA source or numeric execution."""
import argparse,ast,copy,hashlib,importlib.util,json,sys,types
from pathlib import Path
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("producer","original-package","original-controls","prepared","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(exist_ok=False)
    M=load(a.producer,"compatibility_controls");lock=M.pin((a.producer.parent/"inputs.json").read_bytes())["sha256"]
    basis,own=M.bootstrap(lock);rows=[]
    def yes(name,fn):
        r=fn();rows.append(dict(name=name,kind="accept"));return r
    def no(name,fn):
        try:fn()
        except (AssertionError,ValueError,KeyError,TypeError,FileNotFoundError) as e:
            rows.append(dict(name=name,kind="reject",error=type(e).__name__,message=str(e)));return
        raise AssertionError("incorrectly accepted "+name)
    args=types.SimpleNamespace(original_package=a.original_package,original_controls=a.original_controls,
        output=a.prepared,expected_lock_sha256=lock,expected_report_sha256=M.pin((a.prepared/"report.json").read_bytes())["sha256"],verify=True)
    result=yes("entire prepared output replay with fixed report hash",lambda:M.prepare(args))
    report=result["complete_result"]
    yes("all twelve original producer and original control files retained",lambda:M.need(report["complete_original_producer_files"]==12 and report["complete_original_control_files"]==1,"13 originals"))
    source=M.read(a.prepared/"derived/producer/source.py")[0]
    control=M.read(a.prepared/"derived/tests/controls.py")[0]
    src=load(a.prepared/"derived/producer/source.py","derived_original_argument_source")
    yes("original complete configuration and twelve source paths still consumed",lambda:M.need(len(src.source_paths())==12 and len(src.configuration()["files"])==10,"original loader closure"))
    original_source=M.read(a.original_package/"source.py")[0]
    original_control=M.read(a.original_controls)[0]
    for name,raw,want,fn,new in (("source",original_source,basis["producer"]["source.py"],"main",source),("control",original_control,basis["controls"],"run",control)):
        actual,proof=M.derive(raw,want,fn)
        yes("whole "+name+" source forward inverse",lambda actual=actual,new=new:M.need(actual==new,"entire exact version-only bytes"))
        no("truncated "+name,lambda raw=raw,want=want,fn=fn:M.derive(raw[:-1],want,fn))
        no("appended "+name,lambda raw=raw,want=want,fn=fn:M.derive(raw+b"\n",want,fn))
        no("changed message "+name,lambda raw=raw,want=want,fn=fn:M.derive(raw.replace(b"CPython3.12",b"CPython-any",1),want,fn))
        no("already broadened "+name,lambda raw=raw,want=want,fn=fn:M.derive(raw.replace(M.OLD,M.NEW,1),want,fn))
        no("wrong changed function "+name,lambda raw=raw,want=want:M.derive(raw,want,"configuration"))
    for version,expected in (((3,12),True),((3,14),True),((3,11),False),((3,13),False),((3,15),False),((2,14),False),((4,12),False)):
        value=eval(compile(ast.parse(M.NEW.decode(),mode="eval"),"<explicit version predicate>","eval"),{"sys":types.SimpleNamespace(version_info=version+(0,))})
        yes("synthetic version-policy cell "+str(version),lambda value=value,expected=expected:M.need(type(value) is bool and value is expected,"exact explicit version policy"))
    for name,value in (("wrong report hash","0"*64),("missing report hash",None)):
        b=copy.copy(args);b.expected_report_sha256=value
        no(name,lambda b=b:M.prepare(b))
    no("wrong complete compatibility lock",lambda:M.bootstrap("0"*64))
    no("no unused report pin on fresh preparation",lambda:M.prepare(types.SimpleNamespace(**{**vars(args),"verify":False,"output":a.output/"must-not-exist"})))
    no("no overwrite of immutable preparation",lambda:M.prepare(types.SimpleNamespace(**{**vars(args),"verify":False,"expected_report_sha256":None})))
    physical=a.output/"physical";physical.mkdir()
    original=physical/"original";M.write(original,b"complete fixed control bytes\n")
    symlink=physical/"symlink";symlink.symlink_to(original.name)
    no("canonical original symlink refused",lambda:M.read(symlink))
    import os
    hard=physical/"hard";os.link(original,hard)
    no("aliased hardlink refused",lambda:M.read(hard))
    hard.unlink()
    original.chmod(0o600)
    no("incorrect code mode refused",lambda:M.read(original))
    _,ending=M.bootstrap(lock);M.need(M.same(own,ending),"entire compatibility producer unchanged")
    final=dict(status="PASS_FINITE_ARGUMENT_VERSION_DERIVATION_CONTROLS_ONLY",
        positive=sum(r["kind"]=="accept" for r in rows),rejected=sum(r["kind"]=="reject" for r in rows),
        cases=rows,complete_source_inputs=own,complete_preparation_report=M.read(a.prepared/"report.json")[1],
        original_static_gates_executed=False,original_semantic_controls_executed=False,
        Python314_executed=False,HIA_executed=False,Torch_executed=False,cold_qualified=False)
    M.write(a.output/"report.json",M.encoded(final))
    print(json.dumps({n:final[n] for n in ("status","positive","rejected")}),flush=True)
if __name__=="__main__":main()
