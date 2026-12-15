#!/usr/bin/env python3
"""Archive complete new reader evidence and a compact comparison subset."""
import argparse,gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
def fact(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path):
    before=path.lstat()
    assert path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1
    raw=path.read_bytes();assert physical(before)==physical(path.lstat()) and len(raw)==before.st_size
    return raw,dict(**fact(raw),mode=stat.S_IMODE(before.st_mode),physical=physical(before))
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("repository","evidence","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--recovered",type=Path,default=Path("/tmp/heptatorch_corrected2364_archive_recovery_ci_v1"))
    a=p.parse_args();out=a.output.absolute();out.mkdir(mode=0o700,parents=True,exist_ok=False)
    files={};seen=set()
    def add(name,path):
        assert name not in files and not Path(name).is_absolute() and ".." not in Path(name).parts
        raw,observed=read(path)
        pair=tuple(observed["physical"][:2]);assert pair not in seen
        seen.add(pair);files[name]=(path,observed)
    for label,root in (("run",a.evidence.absolute()),("corrected2364",a.recovered.absolute())):
        if not root.exists():continue
        assert root.resolve(strict=True)==root and root.is_dir()
        for path in sorted(root.rglob("*")):
            if path.is_dir() and not path.is_symlink():continue
            add(label+"/"+str(path.relative_to(root)),path)
    package="tools/ci/select60003_corrected2364_recomparison_v1"
    lock=json.loads((a.repository/package/"source-lock.json").read_bytes())
    for rel in sorted(set(lock["inputs"])|{package+"/source-lock.json"}):
        add("source/"+rel,(a.repository/rel).resolve(strict=True))
    census={name:row for name,(_,row) in files.items()}
    save(out/"input-census.json",dict(schema="heptatorch.select60003.recomparison-evidence-census.v1",
        files=len(census),bytes=sum(x["bytes"] for x in census.values()),entries=census))
    census_raw=(out/"input-census.json").read_bytes()
    def compact(name):
        if name.startswith("source/"):return True
        if name.startswith("run/strict/") or name.startswith("run/source-only/") or name.startswith("run/processes/"):return True
        if name.startswith("run/") and name.count("/")==1:return True
        if name in ("run/official/recovery-report.json","run/official/recovery-failure.json",
                    "run/official/compact/payload/reference-comparison.json",
                    "run/official/compact/payload/capture/reference/observations.jsonl.gz",
                    "run/official/compact/payload/capture/reference/report.json",
                    "corrected2364/recovery-report.json","corrected2364/recovery-failure.json"):return True
        prefix="corrected2364/stages/"
        if name in (prefix+"select144-execution-v1/native/cases.jsonl",
                    prefix+"select144-execution-v1/native/report.json",
                    prefix+"select144-pure-v1/native/report.json",
                    prefix+"cold/own-cold-v1/report.json",
                    prefix+"cold/own-cold-v1/native/build.json"):return True
        return name.startswith(prefix+"select144-execution-v1/native/case-") and name.endswith("/frames.jsonl")
    reports={}
    for label,names in (("complete",sorted(files)),("compact",sorted(n for n in files if compact(n)))):
        target=out/(label+".tar.gz")
        with target.open("xb") as stream,gzip.GzipFile(fileobj=stream,mode="wb",mtime=0,filename="",compresslevel=6) as compressed:
            with tarfile.open(fileobj=compressed,mode="w") as tar:
                for name in names:
                    path,expected=files[name];raw,actual=read(path);assert actual==expected
                    info=tarfile.TarInfo("payload/"+name);info.size=len(raw);info.mode=expected["mode"];info.mtime=0
                    tar.addfile(info,io.BytesIO(raw))
                info=tarfile.TarInfo("input-census.json");info.size=len(census_raw);info.mode=0o644;info.mtime=0
                tar.addfile(info,io.BytesIO(census_raw))
        expected_names={"payload/"+name for name in names}|{"input-census.json"}
        actual_names=set()
        with tarfile.open(target,"r:gz") as tar:
            for member in tar:
                assert member.isfile() and member.name in expected_names and member.name not in actual_names
                raw=tar.extractfile(member).read()
                if member.name=="input-census.json":assert raw==census_raw
                else:
                    expected=files[member.name[len("payload/"):]][1]
                    assert fact(raw)=={k:expected[k] for k in ("bytes","sha256")} and member.mode==expected["mode"]
                actual_names.add(member.name)
        assert actual_names==expected_names
        reports[label]=dict(file=target.name,**fact(target.read_bytes()),members=len(actual_names),
                            payload_files=len(names),all_members_whole_reread=True)
    for name,(path,expected) in files.items():assert read(path)[1]==expected
    report=dict(schema="heptatorch.select60003.recomparison-complete-artifacts.v1",
        status="PASS_EXACT_NEW_READER_ARCHIVES_ONLY",archives=reports,
        input_files=len(files),input_bytes=sum(v["bytes"] for _,v in files.values()),
        complete_source_and_raw_process_bytes_retained=True,
        original_bytes_unchanged=True,native_executed=False,Torch_executed=False)
    save(out/"archive-report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
