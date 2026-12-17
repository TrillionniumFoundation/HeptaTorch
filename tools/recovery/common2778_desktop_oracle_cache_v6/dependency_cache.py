"""Finite dependency transport, bound to a real failed pip report and original fixed NumPy URL."""
import hashlib,importlib.util,json,os,shutil,stat,sys,traceback,urllib.parse,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
P5=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v5")
CENSUS=Path("/tmp/HeptaTorch-common2778-P5-dependency-census-v1/report.json")
CENSUS_SHA="8f33c946585f7de082d36a636a1d6c08d16f17eaf4e69ba95a8768e256d82c0c"
PIP_REPORT_SHA="86c5c70219b6b77c5501df2cde471fc63ab5c822ff0d5ea993a3ad2e6a196b4c"
NUMPY=Path("/tmp/HeptaTorch-common2778-numpy-ranges-v1")
NUMPY_SOURCE=Path("/tmp/HeptaTorch-common2778-numpy-range-source-v1")
ROOT=Path("/tmp/HeptaTorch-common2778-dependency-cache-v1")
NUMPY_URL="https://files.pythonhosted.org/packages/b6/23/2a1b231b8ff672b4c450dac27164a8b2ca7d9b7144f9c02d2396518352eb/numpy-2.3.5-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl"
NUMPY_SHA="0d8163f43acde9a73c2a33605353a4f1bc4798745a8b1d73183b28e5b435ae28"
NUMPY_BYTES=16606086
NUMPY_ETAG='"de782dd125ea5f41fca0290526dcac03"'
NUMPY_SOURCE_SHA="e7550efb94b1fa5e67548ec575e3ede9613e014565f5b6cd9f68ecaea968514b"
def need(ok,msg):
    if not ok:raise ValueError(msg)
def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as out:json.dump(value,out,sort_keys=True,indent=2);out.write("\n")
def identity(path):
    p=Path(path);s=p.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"one regular physically owned file")
    with p.open("rb") as stream:d=hashlib.file_digest(stream,"sha256").hexdigest()
    t=p.lstat()
    fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode,x.st_nlink)
    need(fields(s)==fields(t),"complete file physically changed while hashing")
    return dict(bytes=t.st_size,sha256=d,mode=stat.S_IMODE(t.st_mode),device=t.st_dev,inode=t.st_ino,mtime_ns=t.st_mtime_ns,ctime_ns=t.st_ctime_ns)
def check_file(path,pin):
    actual=identity(path);expected={k:pin[k] for k in actual}
    need(actual==expected,"whole bytes and physical identity "+str(path));return actual
def tree(root):
    rows={}
    for path in sorted(Path(root).rglob("*")):
        need(not path.is_symlink(),"no dependency evidence symlink")
        if path.is_file():rows[str(path)]=identity(path)
        else:need(path.is_dir(),"no special dependency evidence file")
    return rows
def zip_complete(path):
    before=identity(path)
    with zipfile.ZipFile(path) as z:
        rows=z.infolist();need(rows and len({r.filename for r in rows})==len(rows),"complete unique wheel ZIP")
        need(z.testzip() is None,"every member CRC, no member sampling")
    need(identity(path)==before,"whole wheel unchanged across complete CRC")
    return dict(identity=before,ZIP_members=len(rows),every_member_CRC=True)
def load_json(path):
    before=identity(path);raw=Path(path).read_bytes()
    need(len(raw)==before["bytes"] and hashlib.sha256(raw).hexdigest()==before["sha256"] and identity(path)==before,"whole immutable JSON")
    return json.loads(raw),before
def fixed_expected(census):
    rows=census["all_report_install_rows"]
    need(len(rows)==10 and len({r["name"].lower() for r in rows})==10,"actual previous resolver ten install rows")
    torch=[r for r in rows if r["name"].lower()=="torch"]
    need(len(torch)==1 and torch[0]["requested"] is True and torch[0]["version"]=="2.15.0+cpu","actual fixed Torch requested row")
    expected={}
    for row in rows:
        if row["name"].lower()=="torch":continue
        d=row["download_info"];url=d["url"];pin=row["actual_wheel"]["identity"]
        need(url.startswith("https://files.pythonhosted.org/packages/") and "#" not in url and "?" not in url,"exact actually observed dependency HTTPS URL")
        need(row["requested"] is False and d["archive_info"]["hashes"]["sha256"]==pin["sha256"],"real pip dependency hash and requested identity")
        expected[url]=dict(name=row["name"],version=row["version"],bytes=pin["bytes"],sha256=pin["sha256"],filename=Path(urllib.parse.urlsplit(url).path).name,requested=False)
    need(len(expected)==9,"all nine actual dependencies")
    expected[NUMPY_URL]=dict(name="numpy",version="2.3.5",bytes=NUMPY_BYTES,sha256=NUMPY_SHA,
        filename=Path(urllib.parse.urlsplit(NUMPY_URL).path).name,requested=True)
    return expected
def exact_requests(expected):
    result={}
    for base,row in expected.items():
        for request in (base,base+"#sha256="+row["sha256"]):
            need(request not in result,"unique exact URL/fragment")
            result[request]=dict(row,base_url=base)
    return result
def exact_entry(expected,url):
    requests=exact_requests(expected)
    need(url in requests,"unlisted URL or hash fragment cannot use dependency cache")
    return requests[url]
def numpy_proof():
    before=tree(NUMPY)
    report,rpin=load_json(NUMPY/"report.json")
    worker,wpin=load_json(NUMPY/"worker-report.json")
    summary,spin=load_json(NUMPY/"range-summary.json")
    need(report["status"]=="PASS_BOUNDED_EXACT_URL_RANGE_TRANSPORT" and not (NUMPY/"failure.json").exists(),"actual NumPy transport complete success")
    process=report["process"]
    need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
      and process["stderr_bytes"]==0 and not process.get("timed_out") and not process.get("resource_violation")
      and not process["forced_cleanup"] and not process["cleanup_errors"] and not process["running_descendants_after_cleanup"],"entire original numerical-independent process predicate")
    profile=report["profile"]
    need(profile["startup_disk_bytes"]==3<<30 and profile["startup_memory_bytes"]==3<<30
      and profile["running_disk_reserve_bytes"]==2<<30 and profile["running_memory_reserve_bytes"]==2<<30
      and profile["parent_deadline_seconds"]==900 and profile["per_socket_timeout_seconds"]==45
      and profile["max_attempts_per_part"]==3,"explicit unchanged transport floors and finite attempts")
    need(identity(NUMPY_SOURCE/"numpy-range.py")["sha256"]==NUMPY_SOURCE_SHA,"fixed full NumPy transport producer")
    s=importlib.util.spec_from_file_location("whole_numpy_range_source",NUMPY_SOURCE/"numpy-range.py")
    api=importlib.util.module_from_spec(s);s.loader.exec_module(api)
    need(api.URL==NUMPY_URL and api.ETAG==NUMPY_ETAG and api.EXPECTED_BYTES==NUMPY_BYTES and api.EXPECTED_SHA==NUMPY_SHA,"exact original support requirement")
    for p,pin in report["source_inputs"].items():check_file(p,pin)
    need(worker["status"]=="PASS_ALL_EXACT_RANGES_WHOLE_FIXED_WHEEL_AND_ALL_ZIP_CRC"
      and worker["url"]==NUMPY_URL and worker["etag"]==NUMPY_ETAG,"actual whole NumPy result")
    rows=summary["rows"];need(summary["expected_parts"]==64 and len(rows)==64 and summary["failures"]==[],"all 64 parts complete")
    whole=hashlib.sha256();total=0;retry_count=0;attempts=0
    for i,row in enumerate(rows):
        start=i*(1<<18);end=min(start+(1<<18),NUMPY_BYTES)-1
        need((row["index"],row["start"],row["end"])==(i,start,end) and start==total,"complete ordered disjoint NumPy ranges")
        index=Path(row["attempt_index"]);need(index==NUMPY/"attempts"/f"{i:04d}"/"attempt-index.json","exact attempt index path")
        ix=json.loads(index.read_bytes());ars=ix["attempts"]
        need(ix["max_attempts"]==3 and 1<=len(ars)<=3 and row["attempt_count"]==len(ars) and not ix.get("terminal_failure"),"finite actual attempt count")
        for j,attempt in enumerate(ars):
            root=NUMPY/"attempts"/f"{i:04d}"/f"{j:02d}"/"parts"/f"{i:04d}"
            need(attempt["index"]==j and attempt["path"]==str(root.parent.parent),"actual retained attempt path")
            request=json.loads((root/"request.json").read_bytes())
            need(request["url"]==NUMPY_URL and (request["index"],request["start"],request["end"])==(i,start,end)
              and request["headers"]["Range"]==f"bytes={start}-{end}" and request["headers"]["If-Range"]==NUMPY_ETAG
              and request["headers"]["Accept-Encoding"]=="identity","entire original request identity")
            if (root/"response.json").exists():
                response=json.loads((root/"response.json").read_bytes())
                api.validate_response(response["status"],response["final_url"],response["exact_required_headers"],start,end)
            if attempt["status"]=="PASS":
                need(j==len(ars)-1 and not (root/"failure.json").exists(),"only terminal attempt succeeds")
                need(Path(row["path"])==root/"part.bin","actual complete original part")
                check_file(root/"part.bin",row["identity"])
            else:
                need(attempt["status"]=="FAIL_RETAINED" and attempt["retryable_transport_failure"] is True and j<len(ars)-1,"only eligible retained failed attempts retry")
                failure=json.loads((root/"failure.json").read_bytes())
                need(failure["status"]=="FAIL_RANGE_PRESERVED" and failure["index"]==i,"original failed range retained")
                if failure["partial_identity"] is not None:check_file(root/"part.bin",failure["partial_identity"])
            attempts+=1
        path=Path(row["path"]);own=hashlib.sha256();count=0
        with path.open("rb") as stream:
            for chunk in iter(lambda:stream.read(1<<20),b""):
                own.update(chunk);whole.update(chunk);count+=len(chunk);total+=len(chunk)
        need(count==end-start+1 and own.hexdigest()==row["identity"]["sha256"],"all complete part bytes re-read")
        check_file(path,row["identity"]);retry_count+=len(ars)-1
    need(retry_count==summary["retry_requests"] and total==NUMPY_BYTES and whole.hexdigest()==NUMPY_SHA,"whole original support wheel reconstructed SHA")
    wheel=NUMPY/Path(urllib.parse.urlsplit(NUMPY_URL).path).name
    z=zip_complete(wheel)
    need(z["identity"]==worker["whole_wheel"] and z["identity"]["bytes"]==NUMPY_BYTES and z["identity"]["sha256"]==NUMPY_SHA
      and z["ZIP_members"]==worker["complete_ZIP_members"],"actual whole wheel and every CRC")
    need(tree(NUMPY)==before,"all actual NumPy attempts and outputs unchanged")
    return dict(report=rpin,worker=wpin,summary=spin,whole=z,whole_wheel_path=str(wheel),parts=64,attempts=attempts,retry_requests=retry_count,all_files=before)
def prepare():
    need(not ROOT.exists(),"fresh dependency cache, no failed environment reuse")
    census,cpin=load_json(CENSUS)
    need(cpin["bytes"]==16418 and cpin["sha256"]==CENSUS_SHA,"entire captured P5 census")
    expected=fixed_expected(census)
    pip_path=Path(census["original_pip_report"]["path"])
    need(pip_path==P5/"source/build/pytorch-install.json","real previous pip report path")
    pip,pin=load_json(pip_path);check_file(pip_path,census["original_pip_report"])
    need(pin["bytes"]==99001 and pin["sha256"]==PIP_REPORT_SHA and len(pip["install"])==10,"whole real failed-install pip metadata")
    failure,fp=load_json(P5/"failure.json")
    need(failure["status"]=="FAIL_RETAINED" and failure["completed_stages"]==["fresh-venv"],"original actual failure classification retained")
    native,pp=load_json(P5/"processes/official-torch-install/runner.json")
    need(native["timed_out"] is True and native["exit_code"]==-9 and native["stdout_EOF"] and native["stderr_EOF"],"actual original 600-second pip failure")
    original_inputs={str(CENSUS):cpin,str(pip_path):pin,str(P5/"failure.json"):fp,str(P5/"processes/official-torch-install/runner.json"):pp}
    for row in census["all_report_install_rows"]:
        matching=[r for r in pip["install"] if r["metadata"]["name"].lower()==row["name"].lower()]
        need(len(matching)==1 and matching[0]["metadata"]["version"]==row["version"] and matching[0]["requested"]==row["requested"]
          and matching[0]["download_info"]==row["download_info"],"whole actual resolver row equality")
        path=Path(row["actual_wheel"]["path"]);check_file(path,row["actual_wheel"]["identity"])
        actual=zip_complete(path);need(actual["ZIP_members"]==row["actual_wheel"]["ZIP_members"],"all retained wheel members")
        original_inputs[str(path)]=actual["identity"]
    numpy=numpy_proof()
    ROOT.mkdir();(ROOT/"wheels").mkdir()
    try:
        shutil.copy2(CENSUS,ROOT/"original-P5-census.json")
        shutil.copy2(pip_path,ROOT/"original-P5-pip-report.json")
        shutil.copy2(P5/"failure.json",ROOT/"original-P5-failure.json")
        copied={}
        for url,entry in expected.items():
            if url==NUMPY_URL:src=Path(numpy["whole_wheel_path"])
            else:src=Path(next(r for r in census["all_report_install_rows"] if r["download_info"]["url"]==url)["actual_wheel"]["path"])
            source_before=identity(src);dest=ROOT/"wheels"/entry["filename"]
            with src.open("rb") as source,dest.open("xb") as output:shutil.copyfileobj(source,output,1<<20)
            os.chmod(dest,0o600);copy=zip_complete(dest)
            need((copy["identity"]["bytes"],copy["identity"]["sha256"])==(entry["bytes"],entry["sha256"]) and identity(src)==source_before,"exact physically independent full wheel copy")
            copied[url]=dict(entry,path=str(dest),identity=copy["identity"],ZIP_members=copy["ZIP_members"],source_path=str(src),source_identity=source_before)
        for path,p in original_inputs.items():check_file(path,p)
        need(tree(NUMPY)==numpy["all_files"],"all NumPy original bytes unchanged after cache copy")
        source_inputs={str(p):identity(p) for p in (HERE/"dependency_cache.py",HERE/"actual-P5-dependency-census.json")}
        need(source_inputs[str(HERE/"actual-P5-dependency-census.json")]["sha256"]==CENSUS_SHA,"published complete original census")
        for name in ("original-P5-census.json","original-P5-pip-report.json","original-P5-failure.json"):original_inputs[str(ROOT/name)]=identity(ROOT/name)
        save(ROOT/"dependency-lock.json",dict(schema="heptatorch.common2778.real-pip-finite-dependency-cache.v1",
          status="PASS_EXACT_P5_DOWNLOADED_DEPENDENCIES_AND_FIXED_NUMPY_TRANSPORT",root=str(ROOT),entries=copied,
          original_P5_inputs=original_inputs,numpy=numpy,source_inputs=source_inputs,
          original_failed_environment_never_reused=True,original_pip_metadata_never_rewritten=True,Oracle_qualification=False))
        proof=validate(ROOT/"dependency-lock.json")
        save(ROOT/"complete-cache-readback.json",proof)
        print(json.dumps(dict(status=proof["status"],cached_dependencies=len(copied),bytes=sum(x["bytes"] for x in copied.values()),Oracle_qualification=False)),flush=True)
    except BaseException:
        save(ROOT/"failure.json",dict(status="FAIL_DEPENDENCY_PREPARATION_RETAINED",traceback=traceback.format_exc()));raise
def validate(lock_path):
    value,lpin=load_json(lock_path)
    need(value["schema"]=="heptatorch.common2778.real-pip-finite-dependency-cache.v1" and value["root"]==str(ROOT)
      and value["status"]=="PASS_EXACT_P5_DOWNLOADED_DEPENDENCIES_AND_FIXED_NUMPY_TRANSPORT" and not (ROOT/"failure.json").exists(),"complete nonfailed fixed dependency cache")
    census,cpin=load_json(ROOT/"original-P5-census.json")
    need(cpin["sha256"]==CENSUS_SHA,"whole original dependency census pin")
    expected=fixed_expected(census);need(set(value["entries"])==set(expected),"no additional cached URL domain")
    for group in ("source_inputs","original_P5_inputs"):
        for p,pin in value[group].items():check_file(p,pin)
    need(tree(NUMPY)==value["numpy"]["all_files"],"entire original NumPy transport still physically immutable")
    for url,e in expected.items():
        actual=value["entries"][url]
        need(all(actual[k]==v for k,v in e.items()) and Path(actual["path"])==ROOT/"wheels"/e["filename"],"finite exact URL/name/version/full-hash entries")
        check_file(actual["path"],actual["identity"]);check_file(actual["source_path"],actual["source_identity"])
        z=zip_complete(actual["path"]);need(z["ZIP_members"]==actual["ZIP_members"],"complete cached member CRC")
    need(identity(lock_path)==lpin,"actual lock remains physically unchanged")
    return dict(status="PASS_COMPLETE_FINITE_DEPENDENCY_CACHE",lock_path=str(Path(lock_path)),lock_identity=lpin,
        expected=expected,entries=value["entries"],source_inputs=value["source_inputs"],original_P5_inputs=value["original_P5_inputs"],
        full_numpy_transport_files=len(value["numpy"]["all_files"]),all_cache_bytes_and_members=True,original_P5_remains_failed=True)
def copy_verified(link,location,prefix,admission):
    entry=exact_entry(admission["expected"],link.url)
    need(link.filename==entry["filename"],"real pip filename from exact fixed URL")
    actual=admission["entries"][entry["base_url"]];source=Path(actual["path"])
    check_file(source,actual["identity"])
    dest_dir=Path(location)
    need(dest_dir.is_dir() and dest_dir.resolve().is_relative_to(Path(prefix)/"temporary"),"real original pip-owned temporary destination")
    dest=dest_dir/link.filename;need(not dest.exists(),"fresh real pip dependency destination")
    with source.open("rb") as src,dest.open("xb") as out:shutil.copyfileobj(src,out,1<<20)
    copy=zip_complete(dest)
    need((copy["identity"]["bytes"],copy["identity"]["sha256"])==(entry["bytes"],entry["sha256"]),"all copied dependency bytes and CRC")
    check_file(source,actual["identity"])
    row=dict(exact_requested_url=link.url,base_url=entry["base_url"],original_name=entry["name"],original_version=entry["version"],
      source_path=str(source),source_identity=actual["identity"],destination=str(dest),destination_identity=copy["identity"],
      complete_ZIP_members=copy["ZIP_members"],metadata_manually_written=False,
      actual_transport="complete original P5 HTTP wheel bytes" if entry["base_url"]!=NUMPY_URL else "complete fixed official NumPy Range bytes")
    return (str(dest),""),row
if __name__=="__main__":prepare()
