"""Real pip with a strictly scoped, fully verified official Range cache."""
import ast,hashlib,importlib.metadata,importlib.util,json,logging,os,stat,sys,traceback,types,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE_LOCK=HERE/"pip-source-lock.json"
CACHE_LOCK=HERE/"range-cache-lock.json"
PIP_WHEEL=Path("/usr/share/python-wheels/pip-24.0-py3-none-any.whl")
PIP_WHEEL_SHA="e995a37590643450898cfa5bd5113831a547506cd545c335a409339d0c1e87ab"
PIP_WHEEL_BYTES=1756974
DOWNLOAD_SHA="8b44e7e79083e43ed7604158dd3c6261a09fd0e69a4d0e9249c3600ac49e575e"
EDITS=[["        \"\"\"Download the file given by link into location.\"\"\"\n","        \"\"\"Download the file given by link into location.\"\"\"\n        if link.url == _FIXED_OFFICIAL_WHEEL_URL:\n            return _VERIFIED_OFFICIAL_RANGE_CACHE(link, location)\n"],["        for link in links:\n            try:\n","        for link in links:\n            if link.url == _FIXED_OFFICIAL_WHEEL_URL:\n                yield link, _VERIFIED_OFFICIAL_RANGE_CACHE(link, location)\n                continue\n            try:\n"]]
def need(ok,message):
    if not ok:raise ValueError(message)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as out:json.dump(value,out,indent=2,sort_keys=True);out.write("\n")
def derive(raw):
    need(hashlib.sha256(raw).hexdigest()==DOWNLOAD_SHA,"whole original actual pip24 download source")
    text=raw.decode()
    for before,after in EDITS:
        need(text.count(before)==1 and after not in text,"one exact fixed-URL pip cache branch")
        text=text.replace(before,after)
    restored=text
    for before,after in reversed(EDITS):
        need(restored.count(after)==1,"one exact whole pip inverse")
        restored=restored.replace(after,before)
    need(restored.encode()==raw,"entire original pip download module recovered")
    old={n.name:ast.get_source_segment(raw.decode(),n) for n in ast.parse(raw).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
    new={n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
    need(old.keys()==new.keys() and [n for n in old if old[n]!=new[n]]==["Downloader","BatchDownloader"],
         "only the two explicit URL-selective cache branches")
    return text.encode(),dict(original_bytes=len(raw),original_sha256=DOWNLOAD_SHA,
        effective_bytes=len(text.encode()),effective_sha256=hashlib.sha256(text.encode()).hexdigest(),
        complete_original_inverse=True,changed_top_level=["Downloader","BatchDownloader"],
        unchanged_original_HTTP_download_helpers=True,changes=EDITS)

def pip_source_snapshot(api,site):
    wheel=api.identity(PIP_WHEEL)
    need((wheel["bytes"],wheel["sha256"])==(PIP_WHEEL_BYTES,PIP_WHEEL_SHA),"entire actual bundled pip24 wheel")
    rows={}
    with zipfile.ZipFile(PIP_WHEEL) as z:
        infos=z.infolist();need(len({i.filename for i in infos})==len(infos),"unique complete original pip ZIP")
        for info in infos:
            if info.is_dir():continue
            with z.open(info) as src:
                raw_sha=hashlib.file_digest(src,"sha256").hexdigest()
            if not info.filename.startswith("pip/"):continue
            path=site/info.filename;row=api.identity(path)
            need(row["bytes"]==info.file_size and row["sha256"]==raw_sha,
                 "every actual installed pip source equals whole bundled wheel "+info.filename)
            rows[info.filename]=row
    need(api.identity(PIP_WHEEL)==wheel,"entire pip source wheel unchanged after all-member CRC")
    need(rows and "pip/_internal/network/download.py" in rows,"complete actual pip package source")
    metadata={}
    dist=importlib.metadata.distribution("pip")
    need(dist.version=="24.0" and Path(dist._path).resolve().is_relative_to(site),"actual fixed pip distribution")
    for name in ("METADATA","RECORD","WHEEL","INSTALLER","entry_points.txt"):
        path=Path(dist._path)/name
        if path.is_file():metadata[name]=api.identity(path)
    return dict(version="24.0",whole_original_wheel=wheel,installed_source_count=len(rows),
        installed_source_bytes=sum(r["bytes"] for r in rows.values()),installed_sources=rows,
        actual_installed_metadata=metadata,all_original_pip_ZIP_members_CRC=True)

def main(argv):
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,"real isolated pip execution")
    need(Path(sys.prefix).resolve()==HERE/"environment","this actual fresh physical virtual environment")
    api=load(HERE/"cache_admission.py","fixed_original_range_cache_admission")
    need(argv and argv[0]=="install" and argv.count("--report")==1 and argv[-1]==api.URL,
         "one explicit actual pip install of the exact official URL")
    need("--no-cache-dir" in argv and "--no-compile" in argv,"original generic pip cache and bytecode exclusions")
    report_path=Path(argv[argv.index("--report")+1])
    need(report_path==HERE/"source/build/pytorch-install.json" and not report_path.exists(),
         "real original pip report fresh target")
    OUT=HERE/"pip-transport";OUT.mkdir(exist_ok=False)
    lock=json.loads(SOURCE_LOCK.read_bytes())
    sources={str(p):api.identity(p) for p in
        (Path(__file__),HERE/"cache_admission.py",SOURCE_LOCK,CACHE_LOCK,HERE/"original-pip-download.py")}
    sources.update({str(p):api.identity(p) for p in api.source_paths()})
    pipeline=load(HERE/"source_derivation.py","complete_cache_v3_source_in_pip")
    pipeline_proof=pipeline.verify(HERE)
    sources.update({str(p):api.identity(p) for p in pipeline.source_paths(HERE)})
    sources.update(pipeline_proof["all_original_primary_installer_inputs"])
    original=(HERE/"original-pip-download.py").read_bytes()
    need(lock["pip_version"]=="24.0" and lock["pip_wheel"]["bytes"]==PIP_WHEEL_BYTES
         and lock["pip_wheel"]["sha256"]==PIP_WHEEL_SHA
         and lock["original_download"]["sha256"]==DOWNLOAD_SHA,"entire frozen pip/cache producer lock")
    import pip
    import pip._internal.network.download as download
    need(pip.__version__=="24.0","actual imported original pip version")
    site=Path(pip.__file__).resolve().parent.parent
    need(site.is_relative_to(HERE/"environment") and Path(download.__file__).read_bytes()==original,
         "actual imported full original pip source, no installed-file modification")
    before=pip_source_snapshot(api,site);save(OUT/"complete-pip-before.json",before)
    cache_before=api.validate_cache(CACHE_LOCK,api.URL);save(OUT/"complete-cache-before.json",cache_before)
    effective,proof=derive(original)
    (OUT/"complete-original-download.py").write_bytes(original)
    (OUT/"complete-effective-download.py").write_bytes(effective)
    save(OUT/"whole-source-inverse.json",proof)
    need("pip._internal.operations.prepare" not in sys.modules,"install fixed dispatch before original downloader classes are captured")
    uses=[]
    def cache(link,location):
        api.exact_url(link.url)
        need(link.filename==api.FILENAME,"exact original wheel filename resolved by real pip")
        admission=api.validate_cache(CACHE_LOCK,link.url)
        destination=Path(location)
        need(destination.is_dir() and destination.resolve().is_relative_to(HERE/"temporary"),
             "real original pip-owned temporary destination")
        dest=destination/link.filename
        need(not dest.exists(),"fresh pip wheel destination")
        src=Path(admission["whole_wheel_path"]);total=0;h=hashlib.sha256()
        with src.open("rb") as stream,dest.open("xb") as output:
            for raw in iter(lambda:stream.read(1<<20),b""):
                total+=len(raw);h.update(raw);output.write(raw)
        api.validate_anchor(dict(bytes=total,sha256=h.hexdigest()))
        copy=api.identity(dest);api.validate_anchor(copy)
        after=api.validate_cache(CACHE_LOCK,link.url)
        need(after==admission==cache_before,"complete official Range cache remains physically immutable")
        row=dict(url=link.url,real_pip_filename=link.filename,cache_admission=admission,
            original_cache_after=after,destination=str(dest),destination_identity=copy,
            byte_source="Actual prior original-URL GET Range responses, completely verified and retained",
            current_invocation_direct_network_download_for_this_wheel=False,
            original_pip_metadata_generation_unmodified=True)
        save(OUT/f"cache-use-{len(uses):02d}.json",row);uses.append(row)
        logging.getLogger("pip._internal.network.download").info(
            "Using explicitly verified official Range transport cache for %s",link.url)
        return str(dest),""
    download.__dict__["_FIXED_OFFICIAL_WHEEL_URL"]=api.URL
    download.__dict__["_VERIFIED_OFFICIAL_RANGE_CACHE"]=cache
    exec(compile(effective,str(OUT/"complete-effective-download.py"),"exec",dont_inherit=True,optimize=0),download.__dict__)
    code=None
    try:
        from pip._internal.cli.main import main as actual_pip_main
        import pip._internal.operations.prepare as prepare
        need(prepare.Downloader is download.Downloader and prepare.BatchDownloader is download.BatchDownloader,
             "entire original requirement preparation uses the actual guarded downloader classes")
        code=actual_pip_main(argv)
        need(code==0,"actual pip must complete successfully")
        need(len(uses)>=1,"real pip invoked the exact fixed wheel transport branch")
        after=pip_source_snapshot(api,site);save(OUT/"complete-pip-after.json",after)
        need(after==before,"entire installed pip source and metadata remain physically unchanged")
        cache_after=api.validate_cache(CACHE_LOCK,api.URL);save(OUT/"complete-cache-after.json",cache_after)
        need(cache_after==cache_before,"complete original Range evidence unchanged through real pip")
        report=json.loads(report_path.read_bytes())
        rows=[r for r in report["install"] if r.get("metadata",{}).get("name","").lower()=="torch"]
        need(len(rows)==1 and rows[0]["metadata"]["version"]=="2.15.0+cpu" and rows[0]["requested"] is True
             and rows[0]["download_info"]["url"]==api.URL
             and rows[0]["download_info"]["archive_info"]["hashes"]["sha256"]==api.WHEEL_SHA,
             "real pip-generated original URL/hash/version/requested")
        direct=Path(importlib.metadata.distribution("torch")._path)/"direct_url.json"
        direct_value=json.loads(direct.read_bytes())
        need(direct_value["url"]==api.URL and direct_value["archive_info"]["hashes"]["sha256"]==api.WHEEL_SHA,
             "real pip-generated original PEP610, never manually replaced")
        need(all(api.identity(Path(p))==old for p,old in sources.items()),"complete cache/pip adapter producers unchanged")
        save(OUT/"report.json",dict(schema="heptatorch.common2778.real-pip-verified-range-cache.v4",
            status="PASS_REAL_PIP_WITH_EXPLICIT_VERIFIED_ORIGINAL_URL_RANGE_CACHE",pip_exit=code,
            actual_pip_argv=argv,cache_uses=len(uses),whole_original_pip_inverse=proof,complete_cache_pipeline_inverse=pipeline_proof,
            actual_pip_report=api.identity(report_path),actual_PEP610=api.identity(direct),
            complete_pip_before_after_equal=True,complete_cache_before_after_equal=True,source_inputs=sources,
            old_direct_download_succeeded=False,actual_transport="verified official W4 final-five recovery; W3 and W2 failures and all actual attempts retained",
            metadata_manually_written=False,original_eleven_Oracle_predicates_still_required=True,
            native_or_Torch_execution=False))
        return code
    except BaseException:
        save(OUT/"failure.json",dict(status="FAIL_REAL_PIP_RANGE_CACHE_PRESERVED",actual_pip_exit=code,
            traceback=traceback.format_exc(),cache_uses=len(uses),actual_pip_argv=argv,
            original_pip_report_exists=report_path.is_file(),metadata_manually_written=False))
        raise

if __name__=="__main__":raise SystemExit(main(sys.argv[1:]))
