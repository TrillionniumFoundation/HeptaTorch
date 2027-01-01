#!/usr/bin/env python3
"""Install fixed ten wheels and bind every new site byte to frozen wheel/old-site bytes."""
import argparse
import base64
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import platform
import resource
import signal
import stat
import subprocess
import sys
import time
import zipfile

COMMON_SHA256="94d474a33333ff2edf207ad90462a18f2069183012187343a1a8d7dc595e2682"
OLD_INSTALL={"bytes":103290,"sha256":"70679df2e08c1f6f6d17ce1e6199ca1a508d0946cd52b092d1aed893a2bd76f3"}

def helper():
    p=Path(__file__).with_name("REFERENCE_COMMON.py");raw=p.read_bytes()
    if len(raw)!=4733 or hashlib.sha256(raw).hexdigest()!=COMMON_SHA256:
        raise ValueError("fixed complete common helper")
    spec=importlib.util.spec_from_file_location("_fixed_reference_common",p)
    m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(p),"exec"),m.__dict__)
    return m,raw

def wheel_target(C,name):
    C.member_name(name);parts=name.split("/")
    if parts[0].endswith(".data"):
        C.need(len(parts)>=3,"wheel .data scheme")
        scheme=parts[1];rest="/".join(parts[2:])
        C.need(scheme in ("purelib","platlib","scripts","data"),"explicit wheel install schemes only")
        return C.member_name("bin/"+rest if scheme=="scripts" else rest)
    return name

def inspect_wheel(C,path,expected):
    _,physical=C.read(path,expected,retain=False)
    members={};targets={};records=[];decoded=0
    with zipfile.ZipFile(path) as archive:
        C.need(archive.comment==b"","wheel archive comment")
        for item in archive.infolist():
            C.need(item.filename not in members,"duplicate wheel ZIP path")
            isdir=item.is_dir();name=item.filename[:-1] if isdir else item.filename
            C.member_name(name)
            mode=(item.external_attr>>16)&0xffff
            C.need(stat.S_IFMT(mode) in (0,stat.S_IFREG,stat.S_IFDIR),"non-link wheel member")
            C.need(not (item.flag_bits&1),"unencrypted wheel")
            C.need(0<=item.file_size<=1073741824,"bounded wheel member")
            h=hashlib.sha256();n=0
            with archive.open(item) as source:
                while True:
                    block=source.read(1048576)
                    if not block: break
                    h.update(block);n+=len(block)
            C.need(n==item.file_size,"whole wheel member EOF")
            decoded+=n;C.need(decoded<=2147483648,"whole wheel decoded cap")
            row={"bytes":n,"sha256":h.hexdigest(),"CRC32":item.CRC,"full_EOF":True,"directory":isdir}
            members[item.filename]=row
            if not isdir:
                target=wheel_target(C,name)
                C.need(target not in targets,"duplicate installed wheel target")
                targets[target]={"wheel_member":name,**row}
                if name.count("/")==1 and name.endswith(".dist-info/RECORD"):
                    C.need(n<=16777216,"bounded wheel RECORD")
                    records.append((name,archive.read(item)))
        C.need(len(records)==1,"one wheel distribution RECORD")
        record_name,record_raw=records[0]
        record_members=set()
        for name,digest,size in C.record_rows(record_raw):
            C.member_name(name);C.need(name in members and not members[name]["directory"],"wheel RECORD member exists")
            C.need(name not in record_members,"wheel RECORD uniqueness")
            record_members.add(name);row=members[name]
            if name==record_name:
                C.need(digest=="" and size=="","wheel RECORD self entry")
            else:
                C.need(size==str(row["bytes"]),"wheel RECORD full size")
                encoded=base64.urlsafe_b64encode(bytes.fromhex(row["sha256"])).decode().rstrip("=")
                C.need(digest=="sha256="+encoded,"wheel RECORD full digest")
        C.need(record_members=={n for n,v in members.items() if not v["directory"]},"every wheel file recorded")
    _,last=C.read(path,expected,retain=False);C.need(last==physical,"whole wheel physical final read")
    return {"archive":expected,"physical":physical,"members":members,"installed_targets":targets,
            "decoded_bytes":decoded,"record_name":record_name}

def validate_direct_url(C,old_source,new_raw,wheel_path,expected):
    old_raw=old_source.encode();old=C.parse(old_raw);new=C.parse(new_raw)
    C.need(set(old)==set(new)=={"archive_info","url"},"exact direct URL fields")
    C.need(C.canonical(old["archive_info"])==C.canonical(new["archive_info"]),"archive identity unchanged")
    C.need(old["archive_info"]=={"hash":"sha256="+expected["sha256"],"hashes":{"sha256":expected["sha256"]}},"fixed archive hash metadata")
    C.need(new["url"]==wheel_path.resolve().as_uri(),"new exact local wheel URI")
    wanted=dict(old,url=new["url"])
    C.need(new_raw==json.dumps(wanted,sort_keys=True,allow_nan=False).encode(),"only direct URL path bytes may differ")
    return old_raw

def validate_script(C,old_source,new_raw):
    old_raw=old_source.encode()
    old_head,old_tail=old_raw.split(b"\n",1)
    new_head,new_tail=new_raw.split(b"\n",1)
    C.need(old_head.startswith(b"#!") and new_head==b"#!"+os.fsencode(sys.executable),"actual Python shebang only")
    C.need(new_tail==old_tail,"complete generated script body identical")
    return old_raw

def installed_record_key(C,name,lock):
    if name in lock["record_relocations"]:
        return lock["record_relocations"][name]
    return C.member_name(name)

def inspect_site(C,site,old,lock,wheels,output):
    current=C.inventory(site)
    C.need(set(current)==set(old) and len(current)==15400,"exact complete old/new path population")
    changed={name for name in old if C.content_only({name:current[name]})!=C.content_only({name:old[name]})}
    allowed=set(lock["allowed_old_new_byte_change_paths"])
    C.need(changed<=allowed,"unapproved installed content change: "+str(sorted(changed-allowed)[:10]))
    originals={};details=[]
    archive_by_name={x["name"].lower().replace("-","_"):x for x in lock["archives"]}
    for item in lock["generated_metadata_reconstruction"]["direct_urls"]:
        name=item["path"];old_raw=item["source"].encode()
        C.need(C.pin(old_raw)=={k:old[name][k] for k in ("bytes","sha256")},"exact old direct URL bytes")
        raw,_=C.read(site/name,current[name])
        dist=name.split("/",1)[0].split("-")[0].lower().replace("-","_")
        archive=archive_by_name[dist]
        validate_direct_url(C,item["source"],raw,Path(wheels)/archive["file"],archive)
        originals[name]=old_raw
        details.append({"path":name,"rule":"only exact local archive URI changes","old":C.pin(old_raw),"new":C.pin(raw)})
    for item in lock["generated_metadata_reconstruction"]["scripts"]:
        name=item["path"];old_raw=item["source"].encode()
        C.need(C.pin(old_raw)=={k:old[name][k] for k in ("bytes","sha256")},"exact old script bytes")
        raw,_=C.read(site/name,current[name])
        validate_script(C,item["source"],raw)
        originals[name]=old_raw
        details.append({"path":name,"rule":"only first shebang line changes","old":C.pin(old_raw),"new":C.pin(raw)})
    owned={};record_reports=[]
    record_paths=sorted(n for n in current if n.count("/")==1 and n.endswith(".dist-info/RECORD"))
    C.need(len(record_paths)==10,"ten installed RECORD files")
    for name in record_paths:
        raw,_=C.read(site/name,current[name])
        rows=C.record_rows(raw);old_rows=[];record_owned=[]
        for path,digest,size in rows:
            key=installed_record_key(C,path,lock)
            C.need(key in current and key not in owned,"one real installed file per RECORD row")
            owned[key]=name;record_owned.append(key)
            if key==name:
                C.need(path==name and digest=="" and size=="","only RECORD self may omit digest")
                old_rows.append([path,"",""])
            else:
                C.need(size==str(current[key]["bytes"]),"installed RECORD exact size")
                encoded=base64.urlsafe_b64encode(bytes.fromhex(current[key]["sha256"])).decode().rstrip("=")
                C.need(digest=="sha256="+encoded,"installed RECORD exact bytes")
                old_digest=base64.urlsafe_b64encode(bytes.fromhex(old[key]["sha256"])).decode().rstrip("=")
                old_rows.append([path,"sha256="+old_digest,str(old[key]["bytes"])])
        old_raw=C.record_bytes(old_rows)
        C.need(C.pin(old_raw)=={k:old[name][k] for k in ("bytes","sha256")},"exact original whole RECORD reconstructed")
        # The new installer may reorder rows; all paths/digests are validated above.
        # Its full bytes and exact order remain preserved independently.
        originals[name]=old_raw
        old_file=C.put(output/"old-metadata-reconstructed"/name,old_raw)
        new_file=C.put(output/"new-metadata-observed"/name,raw)
        record_reports.append({"path":name,"old":old_file,"new":new_file,
                               "rows":len(rows),"owned_paths":record_owned,
                               "old_complete_bytes_matched":True})
    C.need(set(owned)==set(current),"all15400 actual files RECORD owned")
    for name,raw in originals.items():
        if not name.endswith(".dist-info/RECORD"):
            C.put(output/"old-metadata-reconstructed"/name,raw)
            new_raw,_=C.read(site/name,current[name])
            C.put(output/"new-metadata-observed"/name,new_raw)
    C.need(set(originals)==allowed,"all and only explicit metadata boundaries reconstructed")
    # All unlisted file bodies, including INSTALLER, REQUESTED, package .py and .so,
    # are exactly the old fixed bodies. Metadata is not exempt as a category.
    for name in current:
        if name not in allowed:
            C.need({k:current[name][k] for k in ("bytes","sha256")}=={k:old[name][k] for k in ("bytes","sha256")},"exact fixed installed body")
    return current,{"changed_paths":sorted(changed),"allowed_paths":sorted(allowed),
                    "generated_metadata_relations":details,"complete_record_relations":record_reports,
                    "path_population":15400,"all_unlisted_bodies_exact":True,
                    "old_physical_identity_inherited":False}

def check_wheel_site_relation(C,site,current,wheel_reports,lock):
    mapped={}
    for wheel in wheel_reports:
        for name,row in wheel["installed_targets"].items():
            C.need(name not in mapped,"wheel payload overlap")
            mapped[name]=row
    scripts={x["path"] for x in lock["generated_metadata_reconstruction"]["scripts"]}
    changed=set(lock["allowed_old_new_byte_change_paths"])
    for name,row in mapped.items():
        C.need(name in current,"every wheel payload installed")
        if name.count("/")==1 and name.endswith(".dist-info/RECORD"):
            continue
        if name in scripts:
            # Any script source must have been explicit in the wheel. Its installed
            # form is separately matched to the fixed complete old script body.
            raw,_=C.read(site/name,current[name])
            C.need(raw.startswith(b"#!"),"explicit script installation")
            continue
        C.need(name not in changed,"unexpected wheel-owned generated metadata")
        C.need({k:row[k] for k in ("bytes","sha256")}=={k:current[name][k] for k in ("bytes","sha256")},"exact whole wheel payload installed")
    generated=set(current)-set(mapped)
    expected_generated=scripts|{x["path"] for x in lock["generated_metadata_reconstruction"]["direct_urls"]}
    for record in (n for n in current if n.count("/")==1 and n.endswith(".dist-info/RECORD")):
        base=record.rsplit("/",1)[0]
        expected_generated|={base+"/INSTALLER",base+"/REQUESTED"}
    C.need(generated==expected_generated-set(mapped),"only explicit pip generated files")
    return {"whole_payloads":len(mapped),"generated_paths":sorted(generated),"all_payload_bytes_bound":True}

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("frozen","wheels","output"):
        ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args();C,common=helper()
    out=C.plain_path(a.output);C.need(not out.exists(),"fresh isolated installation")
    out.mkdir(parents=True)
    start=time.monotonic();cpu=time.process_time()
    report={"schema":"heptatorch.fixed-torch215.new-linux-site.v1","status":"FAIL",
            "limits":{"CPU_seconds":90,"wall_seconds":120,"outer_seconds":150,"address_space_bytes":2147483648,"nice":19},
            "Torch_executed":False,"numerical_reference_executed":False,
            "old_environment_identity_inherited":False,"system_dynamic_library_closure_claimed":False,
            "numerical_reference_CPU_budget_used":False}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(90,90))
        resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("site preparation original120wall")))
        signal.alarm(120)
        C.need(os.getpriority(os.PRIO_PROCESS,0)>=19,"nice19")
        C.need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
               and platform.system()=="Linux" and platform.machine()=="x86_64","new Linux CPython312 x86_64")
        C.need(os.statvfs(out).f_bavail*os.statvfs(out).f_frsize>=3145728000,"3GiB free preparation floor")
        lock,lock_id=C.load_lock(a.frozen)
        old_raw,old_id=C.read(a.frozen/"basis/ORIGINAL_INSTALLED_SITE_MANIFEST.json",C.OLD_MANIFEST_PIN)
        old=C.parse(old_raw);C.need(len(old)==15400 and sum(x["bytes"] for x in old.values())==794430212,"full original site")
        old_install_raw,old_install_id=C.read(a.frozen/"basis/ORIGINAL_INSTALL_REPORT.json",OLD_INSTALL)
        C.need(len(C.parse(old_install_raw)["install"])==10,"old exact distribution count")
        pip_spec=importlib.util.find_spec("pip");C.need(pip_spec is not None,"observed installed pip required")
        pip_root=Path(pip_spec.origin).parent
        pip_manifest=C.inventory(pip_root)
        C.put(out/"INSTALLER_PIP_PACKAGE_MANIFEST.json",C.canonical(pip_manifest))
        _,python_identity=C.read(Path(sys.executable).resolve(),retain=False)
        wheel_reports=[]
        for item in lock["archives"]:
            wheel_reports.append(inspect_wheel(C,a.wheels/item["file"],item))
        C.put(out/"COMPLETE_WHEEL_MEMBER_MANIFEST.json",C.canonical(wheel_reports))
        site=out/"site";temporary=out/"install-temporary";temporary.mkdir()
        argv=[sys.executable,"-I","-B","-m","pip","install","--no-index","--no-cache-dir",
              "--no-deps","--no-compile","--disable-pip-version-check","--target",str(site),
              "--report",str(out/"INSTALL_REPORT.json"),
              *[str(C.plain_path(a.wheels/item["file"])) for item in lock["archives"]]]
        C.put(out/"INSTALL_REQUEST.json",C.canonical({"argv":argv,"python":python_identity,
              "pip_package_root":str(pip_root),"pip_package_manifest":C.pin(C.canonical(pip_manifest)),
              "new_physical_identity":True,"fixed10":lock["archives"]}))
        environment=dict(os.environ,TMPDIR=str(temporary),PYTHONDONTWRITEBYTECODE="1",
                         PIP_NO_INDEX="1",PIP_NO_CACHE_DIR="1",PIP_DISABLE_PIP_VERSION_CHECK="1")
        # communicate returns only after both real pipes reach EOF and the pip child is reaped.
        proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment)
        try:
            stdout,stderr=proc.communicate(timeout=max(0.1,115-(time.monotonic()-start)))
        except BaseException:
            proc.kill()
            stdout,stderr=proc.communicate(timeout=5)
            C.put(out/"install.stdout",stdout);C.put(out/"install.stderr",stderr)
            report["pip_terminal"]={"returncode":proc.returncode,"stdout_EOF":True,"stderr_EOF":True,"reaped":True,"complete":False}
            raise
        C.put(out/"install.stdout",stdout);C.put(out/"install.stderr",stderr)
        report["pip_terminal"]={"returncode":proc.returncode,"stdout_EOF":True,"stderr_EOF":True,"reaped":True,"complete":True}
        C.need(proc.returncode==0,"fixed offline pip install")
        install_raw,install_id=C.read(out/"INSTALL_REPORT.json")
        install=C.parse(install_raw)
        C.need(len(install["install"])==10,"new install report all10")
        observed={}
        for entry in install["install"]:
            name=entry["metadata"]["name"].lower().replace("-","_")
            C.need(name not in observed,"new install unique distribution")
            observed[name]=entry
        for item in lock["archives"]:
            entry=observed[item["name"].lower().replace("-","_")]
            C.need(entry["metadata"]["version"]==item["version"],"fixed installed distribution version")
            info=entry["download_info"]
            C.need(info["url"]==(a.wheels/item["file"]).resolve().as_uri()
                   and info["archive_info"]["hashes"]=={"sha256":item["sha256"]},"fixed local archive source in pip report")
        current,relations=inspect_site(C,site,old,lock,a.wheels,out)
        relation=check_wheel_site_relation(C,site,current,wheel_reports,lock)
        C.put(out/"INSTALLED_SITE_MANIFEST.json",C.canonical(current))
        C.put(out/"COMPLETE_OLD_NEW_SITE_RELATION.json",C.canonical(relations))
        C.put(out/"COMPLETE_WHEEL_SITE_RELATION.json",C.canonical(relation))
        C.check_same_physical(site,current)
        C.check_same_physical(pip_root,pip_manifest)
        for item,wheel in zip(lock["archives"],wheel_reports):
            _,again=C.read(a.wheels/item["file"],item,retain=False)
            C.need(again==wheel["physical"],"fixed archive final reread")
        _,last_lock=C.load_lock(a.frozen);C.need(last_lock==lock_id,"fixed input final reread")
        _,again=C.read(a.frozen/"basis/ORIGINAL_INSTALLED_SITE_MANIFEST.json",C.OLD_MANIFEST_PIN)
        C.need(again==old_id,"old manifest final physical")
        _,again=C.read(a.frozen/"basis/ORIGINAL_INSTALL_REPORT.json",OLD_INSTALL)
        C.need(again==old_install_id,"old install final physical")
        C.need(Path(__file__).with_name("REFERENCE_COMMON.py").read_bytes()==common,"helper final bytes")
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        total_cpu=time.process_time()-cpu+usage.ru_utime+usage.ru_stime
        wall=time.monotonic()-start
        C.need(total_cpu<=90 and wall<=120,"whole preparation CPU90/wall120")
        report.update(status="PASS_NEW_FIXED10_SITE_COMPLETE_BYTE_BOUNDARIES",
                      site=str(site),new_site_manifest=C.pin(C.canonical(current)),
                      old_site_manifest=old_id,files=len(current),
                      new_site_bytes=sum(x["bytes"] for x in current.values()),
                      old_site_bytes=794430212,changed_paths=relations["changed_paths"],
                      installer_version=install.get("pip_version"),python_version=sys.version,
                      python=python_identity,installer_package_manifest=C.pin(C.canonical(pip_manifest)),
                      install_report=install_id,all10_wheel_members_CRC_EOF=True,
                      all15400_original_new_bytes_bound=True,all_final_physical_rereads=True,
                      observed_total_CPU_seconds=total_cpu,observed_wall_seconds=wall,
                      actual_reference_after_recovery_pending=True)
    except BaseException as ex:
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        report.update(error_type=type(ex).__name__,error=str(ex),
                      observed_total_CPU_seconds=time.process_time()-cpu+usage.ru_utime+usage.ru_stime,
                      observed_wall_seconds=time.monotonic()-start)
        raise
    finally:
        C.put(out/"REPORT.json",C.canonical(report))
        print(json.dumps({"status":report["status"],"output":str(out),"report":C.pin(C.canonical(report))},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
