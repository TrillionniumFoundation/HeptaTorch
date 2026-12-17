"""Offline complete original pip fixture for finite observed dependency URLs; no install or network."""
import hashlib,importlib.util,json,os,sys,types,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def need(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    out=HERE/"dependency-source-check";out.mkdir(exist_ok=False)
    def deny(event,args):
        if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn","socket.connect"):
            raise RuntimeError("offline dependency fixture forbids subprocess/network")
    sys.addaudithook(deny)
    dep=load(HERE/"dependency_cache.py","finite_dependency_fixture")
    old=load(HERE/"pip_transport.py","entire_original_v5_pip_fixture")
    transport=load(HERE/"dependency_transport.py","complete_v6_pip_source")
    source=load(HERE/"dependency_source.py","complete_v6_inverses")
    full=source.verify(HERE)
    lock=json.loads((HERE/"dependency-source-lock.json").read_bytes())
    paths=[HERE/name for name in lock["source_files"]]+[HERE/"dependency-source-lock.json"]
    paths.extend(Path(p) for p in full["v5_pipeline"]["source_inputs"])
    paths.extend(Path(p) for p in full["v5_pipeline"]["all_original_primary_installer_inputs"])
    before={str(p):dep.identity(p) for p in paths}
    census=json.loads((HERE/"actual-P5-dependency-census.json").read_bytes())
    need(dep.identity(HERE/"actual-P5-dependency-census.json")["sha256"]==dep.CENSUS_SHA,"actual full census source pin")
    expected=dep.fixed_expected(census);requests=dep.exact_requests(expected)
    need(len(expected)==10 and len(requests)==20,"only nine observed dependencies plus original fixed support wheel")
    effective,whole=transport.derive(HERE)
    runtime=types.ModuleType("complete_finite_dependency_pip_not_executed")
    runtime.__file__=str(HERE/"dependency_transport.py")
    exec(compile(effective,str(HERE/"dependency_transport.py")+":effective","exec",dont_inherit=True),runtime.__dict__)
    original=(HERE/"original-pip-download.py").read_bytes()
    body,pip_inverse=runtime.derive(original)
    wheel=dep.identity(old.PIP_WHEEL)
    need((wheel["bytes"],wheel["sha256"])==(old.PIP_WHEEL_BYTES,old.PIP_WHEEL_SHA),"whole actual original pip24 wheel")
    sys.path.insert(0,str(old.PIP_WHEEL))
    from pip._internal.models.link import Link
    module=types.ModuleType("entire_original_pip24_download_finite_cache_fixture")
    module.__file__=str(HERE/"original-pip-download.py")
    calls=[]
    api=load(HERE/"cache_admission.py","original_Torch_cache_fixture")
    known={api.URL}|set(requests)
    def cached(link,location):
        need(link.url in known,"exact finite URL branch only")
        calls.append(("cache",link.url,location))
        return "verified-test-wheel",""
    module._FIXED_OFFICIAL_WHEEL_URLS=known
    module._VERIFIED_OFFICIAL_RANGE_CACHE=cached
    exec(compile(body,str(HERE/"original-pip-download.py")+":finite","exec",dont_inherit=True),module.__dict__)
    class OriginalHTTPObserved(Exception):pass
    def original_http(session,link):
        calls.append(("original-http",link.url,""));raise OriginalHTTPObserved()
    module._http_get_download=original_http
    routes=[]
    for url in sorted(known):
        link=Link(url)
        need(link.url==url,"actual pip Link preserves exact URL bytes")
        if url in requests:
            row=requests[url]
            need(link.filename==row["filename"],"real pip exact URL filename")
            if "#sha256=" in url:need(link.hash_name=="sha256" and link.hash==row["sha256"],"real pip hash fragment retained")
        need(module.Downloader(None,"off")(link,"fixture")==("verified-test-wheel",""),"known original single route")
        need(list(module.BatchDownloader(None,"off")([link],"fixture"))==[(link,("verified-test-wheel",""))],"known original batch route")
        routes.append(dict(url=url,actual_Link_url=link.url,single=True,batch=True))
    controls=[]
    def reject(name,fn):
        try:fn()
        except (ValueError,AssertionError) as error:controls.append(dict(name=name,status="EXPECTED_REJECTION",error=str(error)))
        else:raise AssertionError("invalid cache accepted "+name)
    url=next(iter(expected));row=expected[url]
    reject("wrong-url",lambda:dep.exact_entry(expected,url+"?changed"))
    reject("wrong-hash-fragment",lambda:dep.exact_entry(expected,url+"#sha256="+"0"*64))
    reject("extra-fragment",lambda:dep.exact_entry(expected,url+"#sha256="+row["sha256"]+"&x=1"))
    unknown=["https://example.invalid/unlisted.whl",url+"?changed",url+"#sha256="+"0"*64]
    for u in unknown:
        link=Link(u)
        for kind,call in (("single",lambda:module.Downloader(None,"off")(link,"fixture")),
                          ("batch",lambda:list(module.BatchDownloader(None,"off")([link],"fixture")))):
            try:call()
            except OriginalHTTPObserved:controls.append(dict(name="unknown-"+kind,status="EXACT_ORIGINAL_HTTP_HELPER_REACHED",url=u))
            else:raise AssertionError("unknown URL did not use the original full HTTP path")
    fixture=out/"wheel.whl"
    with zipfile.ZipFile(fixture,"w") as z:z.writestr("fixture.txt",b"complete fixture bytes")
    pin=dep.identity(fixture);dep.zip_complete(fixture)
    reject("wrong-whole-hash",lambda:dep.check_file(fixture,dict(pin,sha256="0"*64)))
    reject("wrong-whole-size",lambda:dep.check_file(fixture,dict(pin,bytes=pin["bytes"]+1)))
    s=fixture.stat();os.utime(fixture,ns=(s.st_atime_ns,s.st_mtime_ns+1000000))
    reject("stale-physical-identity",lambda:dep.check_file(fixture,pin))
    linkpath=out/"symlink.whl";linkpath.symlink_to(fixture)
    reject("symlink-cache",lambda:dep.identity(linkpath))
    partial=out/"partial";partial.mkdir();(partial/"failure.json").write_text("{}")
    partial_lock=out/"partial-lock.json"
    partial_lock.write_text(json.dumps(dict(schema="heptatorch.common2778.real-pip-finite-dependency-cache.v1",
       root=str(partial),status="PASS_EXACT_P5_DOWNLOADED_DEPENDENCIES_AND_FIXED_NUMPY_TRANSPORT")))
    actual_root=dep.ROOT;dep.ROOT=partial
    try:reject("partial-failed-cache",lambda:dep.validate(partial_lock))
    finally:dep.ROOT=actual_root
    for p,pin in before.items():dep.check_file(p,pin)
    need(len(calls)==2*len(known)+2*len(unknown) and sum(r[0]=="original-http" for r in calls)==6,"complete finite routing census")
    proof=dict(status="PASS_COMPLETE_V5_PIP_INSTALLER_INVERSES_AND_FINITE_URL_CONTROLS",
       whole_source=full,whole_v5_transport_inverse=whole,whole_original_pip_inverse=pip_inverse,
       actual_original_pip_wheel=wheel,known_URL_forms=len(known),known_routes=routes,unknown_original_HTTP_routes=6,
       controls=controls,source_inputs=before,HTTP_requests=0,pip_installations=0,Oracle_qualification=False,
       fixture_callbacks_are_explicit_spies=True,actual_finite_cache_admission_not_claimed=True)
    (out/"report.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=proof["status"],known_URL_forms=len(known),controls=len(controls),
       unknown_original_HTTP_routes=6)),flush=True)
if __name__=="__main__":main()
