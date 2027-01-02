"""Restore original wheel and installed-file bytes; this is not a fresh pip provenance claim."""
import ast, base64, configparser, csv, hashlib, io, json, os, signal, stat, sys, textwrap, time, traceback, zipfile
from pathlib import Path, PurePosixPath

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    with Path(path).open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())

def pin_bytes(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def identity(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular file")
    h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(a.st_size).encode()+b"\0")
    with p.open("rb") as f:
        while b:=f.read(1<<20):h.update(b);g.update(b)
    z=p.lstat();keys=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    need([getattr(a,k) for k in keys]==[getattr(z,k) for k in keys],"full read physical stability")
    return {"bytes":z.st_size,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest(),
            "physical_decimal_strings":[str(getattr(z,k)) for k in keys]}

def admitted_content(actual, expected, label):
    need(all(actual[k]==expected[k] for k in ("bytes","sha256","git_blob_sha")), "exact original bytes: "+label)

def paths(name):
    p=PurePosixPath(name)
    need(not p.is_absolute() and ".." not in p.parts and "." not in p.parts and str(p)==name,"canonical archive member")
    parts=p.parts
    if parts[0].endswith(".data"):
        need(len(parts)>=3,"wheel data path")
        if parts[1]=="data":
            return "/".join(parts[2:]),"../../"+"/".join(parts[2:])
        if parts[1] in ("purelib","platlib"):
            return "/".join(parts[2:]),"/".join(parts[2:])
        if parts[1]=="scripts":
            return "bin/"+"/".join(parts[2:]),"../../bin/"+"/".join(parts[2:])
        raise AssertionError("unrecorded wheel relocation")
    return name,name

def record_row(name,raw):
    digest=base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).rstrip(b"=").decode()
    return (name,"sha256="+digest,str(len(raw)))

def deadline(signum,frame):
    raise TimeoutError("original restoration worker deadline")

def main():
    req=json.loads(Path(sys.argv[1]).read_bytes())
    signal.signal(signal.SIGALRM,deadline);signal.alarm(req["limits"]["worker_wall_seconds"])
    out=Path(req["output"]);out.mkdir(parents=True,exist_ok=False)
    started=time.monotonic()
    try:
        original=json.loads(Path(req["original_manifest"]).read_bytes())
        lock=json.loads(Path(req["archive_lock"]).read_bytes())
        installed=json.loads(Path(req["original_install_report"]).read_bytes())
        need(len(original)==15400 and sum(r["bytes"] for r in original.values())==794430212,"full original site census")
        need(sys.version==lock["python"]["version"],"original Python build")
        py=identity(Path(sys.executable).resolve())
        need((py["bytes"],py["sha256"])==(lock["python"]["bytes"],lock["python"]["sha256"]),"original interpreter bytes")
        wheel_source=Path(req["pip_wheel_source"]).read_text()
        tree=ast.parse(wheel_source)
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="PipScriptMaker")
        assign=next(n for n in cls.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="script_template" for t in n.targets))
        need(isinstance(assign.value,ast.Call) and len(assign.value.args)==1 and
             isinstance(assign.value.func,ast.Attribute) and assign.value.func.attr=="dedent","complete current pip template provider")
        template=textwrap.dedent(ast.literal_eval(assign.value.args[0]))
        shebang=("#!"+req["original_script_interpreter"]+"\n").encode()
        source_map={};generated={};metadata_proof=[];zip_counts=[];archive_before={}
        for spec in lock["archives"]:
            path=Path(req["archives"][spec["name"]])
            full=identity(path);archive_before[str(path)]=full
            need((full["bytes"],full["sha256"])==(spec["bytes"],spec["sha256"]),"exact original wheel before restoration")
            install=next(x for x in installed["install"] if x["metadata"]["name"].lower()==spec["name"].lower())
            need(install["metadata"]["version"]==spec["version"],"exact installed distribution version")
            with zipfile.ZipFile(path) as z:
                infos=z.infolist();names=[i.filename for i in infos]
                need(len(names)==len(set(names)),"unique complete wheel members")
                dist=next(n.split("/")[0] for n in names if n.count("/")==1 and n.endswith(".dist-info/RECORD"))
                original_record=dist+"/RECORD"
                add={}
                add[dist+"/INSTALLER"]=b"pip\n"
                add[dist+"/REQUESTED"]=b""
                url={"archive_info":{"hash":"sha256="+spec["sha256"],"hashes":{"sha256":spec["sha256"]}},
                     "url":install["download_info"]["url"]}
                add[dist+"/direct_url.json"]=json.dumps(url,sort_keys=True).encode()
                entries=dist+"/entry_points.txt"
                scripts={}
                if entries in names:
                    parser=configparser.ConfigParser(interpolation=None);parser.optionxform=str
                    parser.read_string(z.read(entries).decode())
                    if parser.has_section("console_scripts"):
                        for name,value in parser.items("console_scripts"):
                            module,fn=value.split(":",1)
                            need("[" not in fn and "." not in fn,"fixed simple entrypoint")
                            body=shebang+(template % {"module":module,"import_name":fn,"func":fn}).encode()
                            scripts["bin/"+name]=body
                add.update(scripts)
                old_rows=list(csv.reader(io.StringIO(z.read(original_record).decode())))
                rows=[]
                for row in old_rows:
                    need(len(row)==3,"complete original wheel RECORD")
                    target,record=paths(row[0])
                    rows.append((record,row[1],row[2]))
                for name,raw in add.items():
                    record="../../"+name if name in scripts else name
                    rows.append(record_row(record,raw))
                buffer=io.StringIO(newline="")
                csv.writer(buffer).writerows(sorted((a,b,str(c)) for a,b,c in rows))
                add[original_record]=buffer.getvalue().encode()
                for name,raw in add.items():
                    need(name in original,"all generated installed files were originally present")
                    admitted_content(pin_bytes(raw),original[name],name)
                    need(name not in generated,"one generator owner")
                    generated[name]=raw
                    metadata_proof.append({"path":name,**pin_bytes(raw),"method":"original wheel RECORD plus fixed pip26.3 template and archived installation URL",
                                           "historical_provenance_preserved":True,"new_pip_installation_claimed":False})
                regular=0
                for info in infos:
                    if info.is_dir():continue
                    regular+=1
                    need(not info.flag_bits&1 and stat.S_IFMT(info.external_attr>>16) in (0,stat.S_IFREG),"regular unencrypted wheel member")
                    dest,_=paths(info.filename)
                    need(dest in original and dest not in source_map,"exact unique installed archive member")
                    if dest==original_record:continue
                    need(dest not in generated,"generated member never overwrites archive contents")
                    need(info.file_size==original[dest]["bytes"],"member length against original site")
                    source_map[dest]={"archive":str(path),"member":info.filename,"bytes":info.file_size,
                                      "CRC":info.CRC,"wheel_mode":(info.external_attr>>16)&0o777}
                zip_counts.append({"name":spec["name"],"archive":str(path),"ZIP_members":len(infos),"regular_members":regular})
        need(set(source_map).isdisjoint(generated) and set(source_map)|set(generated)==set(original),"all15400 original paths accounted for")
        save(out/"GENERATED_ORIGINAL_BYTES.json",{"schema":"heptatorch.original-installed-metadata.exact-content-restoration.v1",
             "files":[{"path":k,**pin_bytes(v),"base64":base64.b64encode(v).decode()} for k,v in sorted(generated.items())],
             "new_pip_provenance_claimed":False})
        save(out/"METADATA_DERIVATION.json",{"files":metadata_proof,"all_complete_original_hashes_equal":True,
             "pip_version":"26.3","pip_source":identity(req["pip_wheel_source"]),
             "original_install_report":identity(req["original_install_report"])})
        site=out/"site";site.mkdir()
        copied={}
        for spec in lock["archives"]:
            path=Path(req["archives"][spec["name"]])
            with zipfile.ZipFile(path) as z:
                for info in z.infolist():
                    if info.is_dir():continue
                    name,_=paths(info.filename)
                    if name in generated:continue
                    p=site/name;p.parent.mkdir(parents=True,exist_ok=True)
                    sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");n=0
                    with z.open(info) as f,p.open("xb") as w:
                        while b:=f.read(1<<20):sha.update(b);git.update(b);n+=len(b);w.write(b)
                    actual={"bytes":n,"sha256":sha.hexdigest(),"git_blob_sha":git.hexdigest()}
                    admitted_content(actual,original[name],name)
                    os.chmod(p,int(original[name]["physical_decimal_strings"][2])&0o777)
                    copied[name]=actual
        for name,raw in generated.items():
            p=site/name;p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("xb") as f:f.write(raw)
            os.chmod(p,int(original[name]["physical_decimal_strings"][2])&0o777)
            copied[name]=pin_bytes(raw)
        names={p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file()}
        need(names==set(original) and len(copied)==15400,"complete installed census before independent readback")
        manifest={}
        for name in sorted(original):
            actual=identity(site/name)
            admitted_content(actual,original[name],name)
            need(int(actual["physical_decimal_strings"][2])&0o777==int(original[name]["physical_decimal_strings"][2])&0o777,"exact original mode")
            manifest[name]=actual
        need({p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file()}==set(original),"final complete population")
        for name,row in manifest.items():
            st=(site/name).lstat()
            values=[str(getattr(st,k)) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]
            need(values==row["physical_decimal_strings"],"new entity stable after all full reads")
        archive_after={p:identity(p) for p in archive_before}
        need(archive_after==archive_before,"all ten original archives unchanged")
        save(out/"LOCALIZED_SITE_MANIFEST.json",manifest)
        save(out/"FILE_SOURCE_INDEX.json",{"archive_files":source_map,"generated_files":[x for x in metadata_proof],
                                         "original_manifest":identity(req["original_manifest"])})
        report={"schema":"heptatorch.exact-fixed-torch15400.restoration.v1",
                "status":"PASS_EXACT15400_BYTES_MODES_AND_NEW_PHYSICAL_IDENTITIES",
                "site":str(site),"files":len(manifest),"bytes":sum(x["bytes"] for x in manifest.values()),
                "source_archive_files":len(source_map),"restored_generated_files":len(generated),
                "all_original_bytes_and_modes_equal":True,"full_independent_readback":True,
                "old_physical_identities_inherited":False,"old_missing_site_still_absent":not Path(req["old_site"]).exists(),
                "manifest":identity(out/"LOCALIZED_SITE_MANIFEST.json"),"python":py,"archives":zip_counts,
                "archive_bindings_before":archive_before,"archive_bindings_after":archive_after,
                "historical_installed_metadata_restored":True,"new_pip_metadata_or_install_claimed":False,
                "Torch_imported":False,"numerical_reference_executed":False,"limits":req["limits"],
                "elapsed_wall_seconds":time.monotonic()-started}
        save(out/"REPORT.json",report);signal.alarm(0)
        print(json.dumps({k:report[k] for k in ("status","files","bytes","source_archive_files","restored_generated_files","elapsed_wall_seconds")}),flush=True)
        return 0
    except BaseException as e:
        save(out/"REPORT.json",{"schema":"heptatorch.exact-fixed-torch15400.restoration.v1","status":"FAIL_RESTORATION_PRESERVED",
             "error_type":type(e).__name__,"error":str(e),"traceback":traceback.format_exc(),"Torch_imported":False,
             "numerical_reference_executed":False,"elapsed_wall_seconds":time.monotonic()-started,"limits":req["limits"]})
        raise

if __name__=="__main__":
    raise SystemExit(main())
