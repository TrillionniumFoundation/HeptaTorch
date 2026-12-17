"""Offline corruption/routing controls for the explicit exact-URL Range cache."""
import hashlib,importlib.util,json,os,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);return v
def main():
    out=HERE/"source-check";out.mkdir(exist_ok=False)
    def deny(event,args):
        if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn","socket.connect"):
            raise RuntimeError("offline source fixture forbids process/network execution")
    sys.addaudithook(deny)
    api=load(HERE/"cache_admission.py","offline_exact_cache_admission")
    transport=load(HERE/"pip_transport.py","offline_real_pip_transport_derivation")
    original=(HERE/"original-pip-download.py").read_bytes()
    effective,proof=transport.derive(original)
    files={str(p):api.identity(p) for p in
        (HERE/"cache_admission.py",HERE/"pip_transport.py",HERE/"original-pip-download.py",Path(__file__))}
    files.update({str(p):api.identity(p) for p in api.source_paths()})
    derivation=load(HERE/"source_derivation.py","full_cache_v3_source_fixture")
    source_proof=derivation.verify(HERE)
    files.update({str(p):api.identity(p) for p in derivation.source_paths(HERE)})
    files.update(source_proof["all_original_primary_installer_inputs"])
    controls=[]
    def reject(name,fn):
        try:fn()
        except ValueError as error:controls.append(dict(name=name,status="EXPECTED_REJECTION",error=str(error)))
        else:raise AssertionError("bad cache accepted: "+name)
    reject("wrong-url",lambda:api.exact_url(api.URL+"?altered"))
    good=out/"eight-byte.bin";good.write_bytes(b"12345678")
    pin=api.identity(good)
    wrong=dict(pin,sha256="0"*64)
    reject("wrong-full-hash",lambda:api.validate_file(good,wrong))
    short=out/"short.bin";short.write_bytes(b"1234")
    short_expected=dict(api.identity(short),bytes=8)
    reject("short-file",lambda:api.validate_file(short,short_expected))
    reject("wrong-range-identity",lambda:api.exact_range(dict(index=0,start=1,end=9),0,0,9))
    original_root=api.ROOT
    partial=out/"partial";partial.mkdir();(partial/"failure.json").write_text("{}")
    lock=out/"partial-lock.json"
    lock.write_text(json.dumps(dict(schema="heptatorch.common2778.verified-range-cache.lock.v4",
        root=str(partial),official_url=api.URL,etag=api.ETAG)))
    api.ROOT=partial
    try:reject("partial-failed-cache",lambda:api.validate_cache(lock,api.URL))
    finally:api.ROOT=original_root
    stale=out/"stale.bin";stale.write_bytes(b"12345678");stale_before=api.identity(stale)
    t=stale.stat();os.utime(stale,ns=(t.st_atime_ns,t.st_mtime_ns+1000000))
    reject("stale-physical-cache",lambda:api.validate_file(stale,stale_before))
    wheel=api.identity(transport.PIP_WHEEL)
    if (wheel["bytes"],wheel["sha256"])!=(transport.PIP_WHEEL_BYTES,transport.PIP_WHEEL_SHA):
        raise ValueError("whole actual bundled pip source")
    sys.path.insert(0,str(transport.PIP_WHEEL))
    module=types.ModuleType("offline_whole_derived_original_pip")
    module.__file__=str(HERE/"original-pip-download.py")
    calls=[]
    def cached(link,location):
        api.exact_url(link.url);calls.append(("verified-cache",link.url,location));return "fixed-wheel",""
    module.__dict__.update(_FIXED_OFFICIAL_WHEEL_URL=api.URL,_VERIFIED_OFFICIAL_RANGE_CACHE=cached)
    exec(compile(effective,str(HERE/"complete-effective-download.py"),"exec",dont_inherit=True),module.__dict__)
    class OriginalPathObserved(Exception):pass
    def original_http(session,link):
        calls.append(("original-http",link.url,""));raise OriginalPathObserved()
    module._http_get_download=original_http
    fixed=types.SimpleNamespace(url=api.URL)
    unknown=types.SimpleNamespace(url="https://example.invalid/unlisted.whl")
    if module.Downloader(None,"off")(fixed,"fixture")!=("fixed-wheel",""):raise AssertionError("exact known single routing")
    if list(module.BatchDownloader(None,"off")([fixed],"fixture"))!=[(fixed,("fixed-wheel",""))]:
        raise AssertionError("exact known batch routing")
    for name,fn in (
        ("unknown-single-original-path",lambda:module.Downloader(None,"off")(unknown,"fixture")),
        ("unknown-batch-original-path",lambda:list(module.BatchDownloader(None,"off")([unknown],"fixture")))):
        try:fn()
        except OriginalPathObserved:controls.append(dict(name=name,status="EXACT_ORIGINAL_HTTP_HELPER_REACHED"))
        else:raise AssertionError("unknown URL bypassed original downloader")
    if len(calls)!=4 or [r[0] for r in calls]!=["verified-cache","verified-cache","original-http","original-http"]:
        raise AssertionError("only exact URL intercept")
    provenance=load(HERE/"cache_provenance.py","actual_recovery_provenance_fixture")
    extra=load(HERE/"provenance_check.py","complete_finite_attempt_fixture").check(provenance,out)
    for p,pin in files.items():
        if api.identity(Path(p))!=pin:raise AssertionError("whole source changed")
    result=dict(status="PASS_COMPLETE_PIP_INVERSE_SIX_CACHE_REFUSALS_AND_TWO_UNKNOWN_URL_ORIGINAL_ROUTES",
        full_inverse=proof,complete_cache_source_inverse=source_proof,provenance_controls=extra,controls=controls,source_inputs=files,actual_bundled_pip=wheel,
        HTTP_requests=0,pip_installations=0,Torch_or_native=False,
        routing_fixture_uses_explicit_spy_functions=True,actual_range_cache_qualification=False)
    (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],controls=len(controls),whole_inverse=True)),flush=True)
if __name__=="__main__":main()
