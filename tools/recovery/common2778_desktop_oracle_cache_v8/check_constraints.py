"""Exercise the real complete pip24 resolver without installing packages or issuing HTTP."""
import hashlib,importlib.util,json,os,shutil,sys,traceback,types,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v7")
F=HERE/"resolver-fixture"
WHEEL=Path("/usr/share/python-wheels/pip-24.0-py3-none-any.whl")
def need(x,m):
    if not x:raise ValueError(m)
def ident(p):
    p=Path(p);a=p.stat()
    with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    b=p.stat();need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"fixture input changed")
    return dict(bytes=b.st_size,sha256=h,device=b.st_dev,inode=b.st_ino,mode=b.st_mode&0o7777,mtime_ns=b.st_mtime_ns,ctime_ns=b.st_ctime_ns)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(path,value):
    with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not F.exists(),"new exact isolated resolver fixture")
    F.mkdir();(F/"temporary").mkdir()
    need(shutil.disk_usage(F).free>=2<<30,"explicit fixture2GiB disk reserve")
    mem=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
    need(mem>=2<<30,"explicit fixture2GiB memory reserve")
    prep=load(HERE/"prepare_constraints.py","complete_new_preparation_source_check")
    unused,prepare_proof,lock=prep.source_check()
    constraint=load(HERE/"constraint_profile.py","fixed_original_P5_constraint_bytes")
    census=(P/"actual-P5-dependency-census.json").read_bytes()
    text,selected=constraint.constraints(census);(F/"resolved-dependencies.txt").write_bytes(text)
    rejects=[]
    for name,bad in (("different-census",census+b" "),):
        try:constraint.constraints(bad)
        except ValueError:rejects.append(name)
        else:raise ValueError("missing strict refusal "+name)
    for name,bad in (("missing-row",text.rsplit(b"\n",2)[0]+b"\n"),("wrong-URL",text.replace(b"https://files.pythonhosted.org/",b"https://other.invalid/",1)),
                     ("wrong-fragment",text.replace(b"#sha256=",b"#sha512=",1)),("extra-row",text+text.splitlines()[1]+b"\n")):
        try:constraint.check_constraints(bad,census)
        except ValueError:rejects.append(name)
        else:raise ValueError("missing exact byte refusal "+name)
    actual=(P/"install_dependencies.py").read_bytes()
    effective,installer=constraint.derive_installer(actual)
    (F/"complete-effective-installer.py").write_text(effective)
    save(F/"whole-installer-inverse.json",installer)
    wheel_before=ident(WHEEL)
    need((wheel_before["bytes"],wheel_before["sha256"])==(1756974,"e995a37590643450898cfa5bd5113831a547506cd545c335a409339d0c1e87ab"),"entire actual original pip24 wheel")
    with zipfile.ZipFile(WHEEL) as archive:
        need(archive.testzip() is None,"every original pip24 ZIP CRC")
        original=archive.read("pip/_internal/network/download.py")
        factory=archive.read("pip/_internal/resolution/resolvelib/factory.py")
        prepare=archive.read("pip/_internal/operations/prepare.py")
    need(hashlib.sha256(factory).hexdigest()=="beaaa4fa18dc85d85287059575e5b6fc0fb965b94b844fe70bfbf7321cf84af7"
      and hashlib.sha256(prepare).hexdigest()=="e7b3aaf3b1dfba75f745baa9e3b15d689afd7076c02949bfde0bfb5a1040a9b1","whole original real URL-constraint resolver sources")
    os.environ.update(TMPDIR=str(F/"temporary"),PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK="1",PYTHONDONTWRITEBYTECODE="1")
    sys.path.insert(0,str(WHEEL))
    import pip
    import pip._internal.network.download as download
    need(pip.__version__=="24.0" and str(WHEEL) in pip.__file__,"actual entire original zip-imported pip24")
    wrapper=load(P/"dependency_transport.py","whole_frozen_finite_dependency_adapter")
    body,adapter_proof=wrapper.derive(P)
    module=types.ModuleType("whole_existing_pip_derivation_only");module.__file__=str(P/"dependency_transport.py")
    exec(compile(body,str(P/"dependency_transport.py")+":pure-resolver-fixture","exec",dont_inherit=True),module.__dict__)
    effective_download,download_proof=module.derive(original)
    api=load(P/"cache_admission.py","whole_existing_W4_admission")
    dep=load(P/"dependency_cache.py","whole_existing_dependency_admission")
    cache_before=api.validate_cache(P/"range-cache-lock.json",api.URL)
    dependency_before=dep.validate(P/"dependency-cache-lock.json")
    save(F/"complete-original-cache-before.json",cache_before);save(F/"complete-dependency-cache-before.json",dependency_before)
    (F/"complete-effective-download.py").write_bytes(effective_download)
    save(F/"whole-pip-download-inverse.json",download_proof)
    uses=[]
    def cache(link,location):
        if link.url in dep.exact_requests(dependency_before["expected"]):
            value,row=dep.copy_verified(link,location,F,dependency_before);uses.append(row);return value
        api.exact_url(link.url);need(link.filename==api.FILENAME,"real original Torch filename")
        dest=Path(location)/link.filename
        need(dest.parent.resolve().is_relative_to(F/"temporary") and not dest.exists(),"actual pip-owned fresh temporary destination")
        with Path(cache_before["whole_wheel_path"]).open("rb") as a,dest.open("xb") as b:shutil.copyfileobj(a,b,1<<20)
        pin=api.identity(dest);api.validate_anchor(pin)
        uses.append(dict(exact_requested_url=link.url,destination=str(dest),destination_identity=pin))
        return str(dest),""
    download.__dict__["_FIXED_OFFICIAL_WHEEL_URLS"]={api.URL}|set(dep.exact_requests(dependency_before["expected"]))
    download.__dict__["_VERIFIED_OFFICIAL_RANGE_CACHE"]=cache
    exec(compile(effective_download,str(F/"complete-effective-download.py"),"exec",dont_inherit=True),download.__dict__)
    from pip._internal.network.session import PipSession
    attempted=[]
    def refuse_http(self,method,url,*args,**kwargs):
        attempted.append(dict(method=method,url=url))
        raise RuntimeError("offline real-resolver fixture attempted HTTP")
    PipSession.request=refuse_http
    from pip._internal.cli.main import main as actual_pip
    argv=["--isolated","install","--dry-run","--ignore-installed","--no-index","--disable-pip-version-check","--no-input",
      "--no-cache-dir","--no-compile","--progress-bar","off","--report",str(F/"actual-pip-dry-run-report.json"),
      "--constraint",str(F/"resolved-dependencies.txt"),api.URL]
    exit_code=actual_pip(argv);need(exit_code==0 and attempted==[],"actual complete resolver with no HTTP and no install")
    report=json.loads((F/"actual-pip-dry-run-report.json").read_bytes())
    old=json.loads((dep.ROOT/"original-P5-pip-report.json").read_bytes())
    def norm(name):return name.lower().replace("_","-")
    expected={norm(x["metadata"]["name"]):x for x in old["install"]}
    actual_rows={norm(x["metadata"]["name"]):x for x in report["install"]}
    need(len(report["install"])==len(expected)==10 and set(actual_rows)==set(expected),"same entire actual ten distributions")
    differences=[]
    for name,row in actual_rows.items():
        previous=expected[name]
        need(row["metadata"]==previous["metadata"] and row["requested"]==previous["requested"]
          and row["download_info"]["url"]==previous["download_info"]["url"]
          and row["download_info"]["archive_info"]["hashes"]==previous["download_info"]["archive_info"]["hashes"],"complete genuine METADATA/URL/hash/requested "+name)
        differences.append(dict(name=name,previous_is_direct=previous["is_direct"],actual_is_direct=row["is_direct"],
          requested=row["requested"],url=row["download_info"]["url"],whole_METADATA_equal=True))
    need(len(uses)==10 and len({x["exact_requested_url"] for x in uses})==10,"all ten complete actual wheel preparations")
    need(api.validate_cache(P/"range-cache-lock.json",api.URL)==cache_before
      and dep.validate(P/"dependency-cache-lock.json")==dependency_before and ident(WHEEL)==wheel_before,"all whole cache and original pip bytes unchanged")
    need("torch" not in sys.modules and "numpy" not in sys.modules,"no actual Oracle import")
    new_inputs={name:dict(bytes=(HERE/name).stat().st_size,sha256=hashlib.sha256((HERE/name).read_bytes()).hexdigest()) for name in lock["new_sources"]}
    need(new_inputs==lock["new_sources"],"complete fixture source census remains frozen")
    result=dict(status="PASS_REAL_PIP24_DRY_RUN_ALL_TEN_WITH_EXACT_NINE_URL_CONSTRAINTS",
      actual_pip_argv=argv,actual_pip_exit=exit_code,HTTP_requests=len(attempted),installed_packages=0,Torch_executed=False,
      source_only_or_resolver_fixture=True,Oracle_qualification=False,controls=rejects,actual_distributions=10,
      real_pip_report=ident(F/"actual-pip-dry-run-report.json"),actual_is_direct_and_requested_observations=differences,
      full_original_pip_wheel=wheel_before,complete_standard_resolver_sources=dict(factory=hashlib.sha256(factory).hexdigest(),prepare=hashlib.sha256(prepare).hexdigest()),
      complete_original_preparation_inverse=prepare_proof,complete_original_installer_inverse=installer,
      complete_original_pip_inverse=download_proof,whole_existing_adapter_inverse=adapter_proof,
      all_original_download_URL_branches_unmodified=True,new_source_inputs=new_inputs,
      output_allocated_bound_bytes=400<<20,complete_actual_cache_uses=uses)
    save(F/"report.json",result)
    print(json.dumps(dict(status=result["status"],HTTP_requests=0,actual_distributions=10,Oracle_qualification=False)),flush=True)
if __name__=="__main__":
    try:main()
    except BaseException:
        if F.is_dir():save(F/"failure.json",dict(status="FAIL_REAL_STANDARD_CONSTRAINT_FIXTURE_RETAINED",traceback=traceback.format_exc()))
        raise
