"""Create a fresh explicit Range-cache Oracle profile; preserve every original predicate."""
import ast,hashlib,importlib.util,json,os,shutil,stat,sys,traceback,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v1")
NEW=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v5")
RANGE=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v4")
PIP_WHEEL=Path("/usr/share/python-wheels/pip-24.0-py3-none-any.whl")
OLD_PINS={"install.py":"6a7689871577e79845e926cdaf6457a01e0223ae2fdec95f5af90f706ca812d6",
          "verify.py":"6cf8dd32e87a9866de4dcf71f07a74ecdce91bb123b94d9b78e7272174cc4655"}
def need(ok,message):
    if not ok:raise ValueError(message)
def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as out:json.dump(value,out,indent=2,sort_keys=True);out.write("\n")
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);return v
def derive_wrappers(original,api):
    old_wheel="/tmp/HeptaTorch-common2764-hosted-rolling-v3/selected/cas/0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3-0644"
    new_wheel=str(RANGE/api.FILENAME)
    original_torch='("official-torch-install", common+["--report",str(SOURCE/"build/pytorch-install.json"),lock["oracle"]["wheel"]["url"]],600,False),'
    new_torch='("official-torch-install", [python,"-I","-B",str(HERE/"pip_transport.py"),"install","--disable-pip-version-check","--no-input","--no-cache-dir","--no-compile"]+["--report",str(SOURCE/"build/pytorch-install.json"),lock["oracle"]["wheel"]["url"]],600,False),'
    old_freeze='for name in ("install.py","verify.py","fixed-inputs.json","source-restoration.json")})'
    new_freeze='for name in ("install.py","verify.py","fixed-inputs.json","source-restoration.json","pip_transport.py","cache_admission.py","pip-source-lock.json","range-cache-lock.json","original-pip-download.py","cache_provenance.py","prepare.py","check.py","provenance_check.py","source_derivation.py","source-edits.json","v3_inverse.py","v3-changes.json","v4_inverse.py","original/cache_admission.py","original/pip_transport.py","original/prepare.py","original/check.py")})'
    old_plan='native_executed=False, new_numeric_qualification_granted=False)\n    if not args.execute:'
    new_plan='native_executed=False, new_numeric_qualification_granted=False,\n        transport_profile=dict(name="explicit_verified_v4_final_five_with_original_v3_and_v2_failures_and_all_attempts_retained",\n            old_direct_network_download_succeeded=False,real_pip_metadata_generation_unchanged=True,\n            original_eleven_provenance_predicates_unchanged=True))\n    if not args.execute:'
    old_report='sources_unchanged=True,native_executed=False,new_numeric_qualification_granted=False))'
    new_report='sources_unchanged=True,transport_profile=plan["transport_profile"],native_executed=False,new_numeric_qualification_granted=False))'
    edits={
      "install.py":[
       ('"""Fresh primary Oracle install; no native/HIA execution or qualification."""',
        '"""Fresh desktop Oracle with explicit verified Range transport; original predicates retained."""'),
       ('BASE_PYTHON = "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12"','BASE_PYTHON = "/usr/bin/python3"'),
       (old_wheel,new_wheel),(original_torch,new_torch),(old_freeze,new_freeze),(old_plan,new_plan),(old_report,new_report)],
      "verify.py":[(old_wheel,new_wheel)]}
    wrappers={};proof={}
    for name,raw in original.items():
        text=raw.decode()
        for before,after in edits[name]:
            need(text.count(before)==1 and after not in text,"one explicit installation transport/path adaptation "+name)
            text=text.replace(before,after)
        inverse=text
        for before,after in reversed(edits[name]):
            need(inverse.count(after)==1,"one exact full installer inverse "+name);inverse=inverse.replace(after,before)
        need(inverse.encode()==raw,"whole original installation wrapper recovered "+name)
        compile(text,str(NEW/name),"exec")
        old_defs={n.name:ast.get_source_segment(raw.decode(),n) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        new_defs={n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        changed=[n for n in old_defs if old_defs[n]!=new_defs[n]]
        need(old_defs.keys()==new_defs.keys() and changed==(["main"] if name=="install.py" else []),
             "whole original supervision/resources/verification predicates remain byte-identical")
        wrappers[name]=text
        proof[name]=dict(original_bytes=len(raw),original_sha256=OLD_PINS[name],
            effective_bytes=len(text.encode()),effective_sha256=hashlib.sha256(text.encode()).hexdigest(),
            changes=edits[name],changed_function_bodies=changed,complete_original_inverse=True,
            original_resource_thresholds_unchanged=True,all_original_eleven_provenance_and_installed_library_checks_unchanged=True)
    return wrappers,proof

def main():
    need(not NEW.exists(),"fresh cache installation prefix; earlier attempts remain intact")
    api=load(HERE/"cache_admission.py","new_explicit_range_cache")
    transport=load(HERE/"pip_transport.py","complete_real_pip_cache_source")
    source_check=json.loads((HERE/"source-check/report.json").read_bytes())
    need(source_check["status"]=="PASS_COMPLETE_PIP_INVERSE_SIX_CACHE_REFUSALS_AND_TWO_UNKNOWN_URL_ORIGINAL_ROUTES"
         and len(source_check["controls"])==8 and source_check["HTTP_requests"]==0,"actual complete offline controls")
    for path,pin in source_check["source_inputs"].items():api.validate_file(Path(path),pin)
    range_report=json.loads((RANGE/"report.json").read_bytes())
    need(range_report["status"]=="PASS_BOUNDED_EXACT_URL_RANGE_TRANSPORT"
         and (RANGE/"resource-final.json").is_file() and not (RANGE/"failure.json").exists(),
         "successful complete bounded Range transport before preparation")
    derivation=load(HERE/"source_derivation.py","complete_cache_v3_source_inverse")
    all_sources=derivation.verify(HERE)
    original={name:(OLD/"original"/name).read_bytes() for name in OLD_PINS}
    need(all(hashlib.sha256(raw).hexdigest()==OLD_PINS[name] for name,raw in original.items()),
         "both entire original primary installation wrappers remain exact")
    wrappers,proof=derive_wrappers(original,api)
    NEW.mkdir()
    try:
        (NEW/"original").mkdir()
        for name,raw in original.items():(NEW/"original"/name).write_bytes(raw)
        (NEW/"source").mkdir()
        old_fixed=(OLD/"fixed-inputs.json").read_bytes()
        fixed=json.loads(old_fixed);restoration=[]
        for row in fixed["files"]:
            src=OLD/"source"/row["path"];raw=src.read_bytes()
            blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
            need(len(raw)==row["bytes"] and blob==row["git_blob"],"whole original fixed Git source")
            dest=NEW/"source"/row["path"];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
            os.chmod(dest,stat.S_IMODE(src.stat().st_mode))
            restoration.append(dict(path=row["path"],actual_source=str(src),bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest(),git_blob=blob,mode=stat.S_IMODE(dest.stat().st_mode)))
        (NEW/"fixed-inputs.json").write_bytes(old_fixed)
        save(NEW/"source-restoration.json",dict(schema="heptatorch.reference2778.desktop-cache-source-restoration.v5",
             source_ref=fixed["source_ref"],files=restoration,all_complete_fixed_Git_bytes=True))
        for name,text in wrappers.items():(NEW/name).write_text(text)
        for name in ("cache_admission.py","pip_transport.py","original-pip-download.py","cache_provenance.py","prepare.py","check.py","provenance_check.py","source_derivation.py","source-edits.json","v3_inverse.py","v3-changes.json","v4_inverse.py","original/cache_admission.py","original/pip_transport.py","original/prepare.py","original/check.py"):
            (NEW/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(HERE/name,NEW/name)
        save(NEW/"complete-cache-v5-source-derivation.json",all_sources)
        pip_wheel=api.identity(PIP_WHEEL)
        need((pip_wheel["bytes"],pip_wheel["sha256"])==(transport.PIP_WHEEL_BYTES,transport.PIP_WHEEL_SHA),
             "complete actual bundled pip wheel")
        members={}
        with zipfile.ZipFile(PIP_WHEEL) as z:
            infos=z.infolist();need(len({i.filename for i in infos})==len(infos),"complete unique original pip ZIP")
            for i in infos:
                if i.is_dir():members[i.filename]=dict(kind="directory",mode=(i.external_attr>>16)&0o777);continue
                with z.open(i) as stream:sha=hashlib.file_digest(stream,"sha256").hexdigest()
                members[i.filename]=dict(kind="file",bytes=i.file_size,sha256=sha,mode=(i.external_attr>>16)&0o777)
        need(api.identity(PIP_WHEEL)==pip_wheel,"whole bundled pip unchanged after all member CRC")
        original_download=api.identity(NEW/"original-pip-download.py")
        need(original_download["bytes"]==6086 and original_download["sha256"]==transport.DOWNLOAD_SHA,"whole original pip download module")
        save(NEW/"pip-source-lock.json",dict(schema="heptatorch.common2778.real-pip-source.lock.v1",
             pip_version="24.0",pip_wheel=pip_wheel,all_original_pip_ZIP_members=members,
             original_download=original_download,all_ZIP_members_CRC=True,
             no_pip_metadata_or_original_source_file_rewriting=True))
        paths=api.source_map(RANGE);cache_files={name:api.identity(p) for name,p in sorted(paths.items())}
        externals=range_report["source_inputs"]
        for path,pin in externals.items():api.validate_file(Path(path),pin)
        need(cache_files[api.FILENAME]==range_report["result"]["whole_wheel"],"exact whole cache wheel physical identity")
        save(NEW/"range-cache-lock.json",dict(schema="heptatorch.common2778.verified-range-cache.lock.v4",
             root=str(RANGE),official_url=api.URL,etag=api.ETAG,whole_wheel=cache_files[api.FILENAME],
             files=cache_files,external_source_inputs=externals))
        need(api.source_map(RANGE)==paths and all(api.identity(p)==cache_files[n] for n,p in paths.items()),
             "complete Range cache stable across whole lock generation")
        actual=api.validate_cache(NEW/"range-cache-lock.json",api.URL)
        save(NEW/"complete-range-cache-readback.json",actual)
        save(NEW/"complete-wrapper-derivation.json",proof)
        save(NEW/"source-preflight.json",dict(status="PASS_FRESH_CACHE_PROFILE_FULL_WRAPPER_INVERSES_AND_ACTUAL_RANGE_CUSTODY",
             new_prefix=str(NEW),old_prefix_unchanged=str(OLD),cache_root=str(RANGE),files=len(restoration),
             original_full_installer_inverses=proof,complete_cache_v5_source_derivation=all_sources,actual_source_controls=source_check,
             pip_whole_wheel=pip_wheel,cache_files=len(cache_files),ranges=actual["ranges"],
             new_installation_executed=False,new_numeric_qualification=False))
        print(json.dumps(dict(status="PASS_FRESH_CACHE_PROFILE_FULL_WRAPPER_INVERSES_AND_ACTUAL_RANGE_CUSTODY",
             prefix=str(NEW),ranges=actual["ranges"],fixed_original_sources=len(restoration))),flush=True)
    except BaseException:
        save(NEW/"preparation-failure.json",dict(status="FAIL_FRESH_CACHE_PREPARATION_PRESERVED",traceback=traceback.format_exc()))
        raise
if __name__=="__main__":main()
