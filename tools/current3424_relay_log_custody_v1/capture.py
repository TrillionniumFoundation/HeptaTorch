"""Transfer one fixed completed job log to verified immutable Git blobs."""
import argparse, base64, hashlib, json, os, re, stat, sys
from pathlib import Path
import urllib.error, urllib.parse, urllib.request
REPO = "TrillionniumFoundation/HeptaTorch"
API = "https://api.github.com/repos/" + REPO
RUN, JOB = 50362864832, 155369226116
HEAD = "ad357cec2b4a175bd3b5c17a06862f30879b32a1"
WORKFLOW = ".github/workflows/hia-current3424-link-failure-relay.yml"
MAX_LOG, PART = 33554432, 1000000
PHYSICAL = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
HERE = Path(__file__).resolve().parent

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def git_blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()

def unique(pairs):
    result = {}
    for key,value in pairs:
        need(key not in result,"duplicate JSON key")
        result[key] = value
    return result

def decode(raw):
    def bad(value):
        raise ValueError("nonfinite JSON token")
    return json.loads(raw,object_pairs_hook=unique,parse_constant=bad)

def canonical(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")

def physical(info):
    return {name:getattr(info,name) for name in PHYSICAL}

def read_file(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode),"ordinary canonical file")
    with path.open("rb") as stream:
        need(physical(before)==physical(os.fstat(stream.fileno())),"same opened file")
        raw,after = stream.read(),os.fstat(stream.fileno())
    need(physical(before)==physical(after)==physical(path.lstat()) and len(raw)==before.st_size,
         "entire physical input unchanged")
    if expected is not None:
        need(identity(raw)==expected,"whole fixed source identity")
    return raw,physical(before)

def write_new(path,raw):
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read_file(path)[0]==raw,"whole local output readback")

def safe_error(error):
    message = re.sub(r"https?://\S+","[URL omitted]",str(error))
    token = os.environ.get("GH_TOKEN")
    if token:
        message = message.replace(token,"[credential omitted]")
    return {"type":type(error).__name__,"message":message}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,request,response,code,message,headers,newurl):
        return None

class Client:
    def __init__(self,token):
        need(isinstance(token,str) and token and "\r" not in token and "\n" not in token,
             "actual repository scoped token")
        self.token,self.requests = token,[]
        self.opener = urllib.request.build_opener(NoRedirect())

    def api(self,path,method="GET",value=None,maximum=2097152,redirect=False):
        allowed = {"/actions/runs/"+str(RUN),"/actions/runs/"+str(RUN)+"/jobs?per_page=100",
                   "/actions/runs/"+str(RUN)+"/artifacts?per_page=100",
                   "/actions/jobs/"+str(JOB)+"/logs"}
        blob_read = re.fullmatch(r"/git/blobs/[0-9a-f]{40}",path) is not None
        need((method=="GET" and (path in allowed or blob_read)) or
             (method=="POST" and path=="/git/blobs"),"only fixed reads and immutable blob APIs")
        need((method=="POST") == (value is not None),"exact API method/body")
        headers = {"Accept":"application/vnd.github+json","Authorization":"Bearer "+self.token,
                   "X-GitHub-Api-Version":"2022-11-28","Accept-Encoding":"identity",
                   "User-Agent":"HeptaTorch-fixed-log-custody"}
        body = None
        if value is not None:
            body = canonical(value)
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(API+path,headers=headers,data=body,method=method)
        try:
            response = self.opener.open(request,timeout=60)
        except urllib.error.HTTPError as error:
            if redirect and error.code==302:
                location = error.headers.get("Location")
                need(isinstance(location,str) and location,"official log Location")
                self.requests.append({"path":path,"method":method,"status":302})
                return location
            raise
        with response:
            need(not redirect and response.status==(201 if method=="POST" else 200),"exact API status")
            raw = response.read(maximum+1)
            need(len(raw)<=maximum and response.read(1)==b"","complete bounded API response EOF")
            self.requests.append({"path":path,"method":method,"status":response.status,
                                  "response":identity(raw)})
            return raw

    def preserve(self,name,raw):
        pin,sha = identity(raw),git_blob(raw)
        written = decode(self.api("/git/blobs","POST",
                         {"content":base64.b64encode(raw).decode("ascii"),"encoding":"base64"}))
        need(written["sha"]==sha,"entire created blob SHA1")
        returned = decode(self.api("/git/blobs/"+sha))
        need(returned["sha"]==sha and returned["size"]==len(raw) and returned["encoding"]=="base64",
             "whole remote blob size and encoding")
        text = returned["content"]
        need(isinstance(text,str) and re.fullmatch(r"[A-Za-z0-9+/=\r\n]*",text) is not None,
             "complete ordinary base64")
        text = text.replace("\r","").replace("\n","")
        recovered = base64.b64decode(text,validate=True)
        need(base64.b64encode(recovered).decode("ascii")==text and recovered==raw
             and identity(recovered)==pin and git_blob(recovered)==sha,"complete remote byte readback")
        return {"name":name,"blob":sha,**pin,"whole_remote_readback_equal":True}

    def download_log(self,output):
        location = self.api("/actions/jobs/"+str(JOB)+"/logs",redirect=True)
        parsed = urllib.parse.urlsplit(location)
        host = parsed.hostname or ""
        need(parsed.scheme=="https" and parsed.username is None and parsed.password is None
             and parsed.port in (None,443) and
             (host.endswith(".blob.core.windows.net") or host.endswith(".actions.githubusercontent.com")
              or host.endswith(".githubusercontent.com")),
             "HTTPS official log object; repository token never forwarded")
        request = urllib.request.Request(location,headers={"Accept-Encoding":"identity",
                    "User-Agent":"HeptaTorch-fixed-log-custody"},method="GET")
        total,digest = 0,hashlib.sha256()
        with self.opener.open(request,timeout=60) as response:
            need(response.status==200 and response.headers.get("Content-Encoding","identity")=="identity",
                 "complete unencoded response, no partial response or redirect")
            length = response.headers.get("Content-Length")
            if length is not None:
                need(re.fullmatch(r"0|[1-9][0-9]*",length) is not None and int(length)<=MAX_LOG,
                     "entire Content-Length within unchanged32MiB limit")
            facts = {"status":200,"host":host,"content_length":length,
                     "content_type":response.headers.get("Content-Type")}
            with output.open("xb") as stream:
                while True:
                    chunk = response.read(1048576)
                    if not chunk:
                        break
                    total += len(chunk)
                    need(total<=MAX_LOG,"unchanged whole32MiB log limit")
                    digest.update(chunk)
                    stream.write(chunk)
            need(total>0 and (length is None or total==int(length)),"whole advertised log EOF")
        raw,file_fact = read_file(output)
        need(len(raw)==total and identity(raw)["sha256"]==digest.hexdigest(),"whole local log readback")
        need(raw.decode("utf-8",errors="strict").encode("utf-8")==raw,"strict UTF8 without normalization")
        facts.update(complete_identity=identity(raw),physical=file_fact,complete_EOF=True,
                     authorization_forwarded=False,partial_range_requested=False,whole_log_received=True)
        return raw,facts

def metadata(client,expected,output,moment):
    paths = {"run":"/actions/runs/"+str(RUN),
             "jobs":"/actions/runs/"+str(RUN)+"/jobs?per_page=100",
             "artifacts":"/actions/runs/"+str(RUN)+"/artifacts?per_page=100"}
    actual,records = {},[]
    for kind,path in paths.items():
        raw = client.api(path)
        value = decode(raw)
        name = moment+"-"+kind+".json"
        write_new(output/name,raw)
        need(value==expected[kind],"whole fixed receiving metadata unchanged: "+kind)
        actual[kind] = value
        records.append(client.preserve(name,raw))
    return actual,records

def validate_expected(expected):
    run,jobs,artifacts = (expected[k] for k in ("run","jobs","artifacts"))
    need(run["id"]==RUN and run["head_sha"]==HEAD and run["path"]==WORKFLOW
         and run["status"]=="completed" and run["conclusion"]=="success" and run["run_attempt"]==1,
         "exact completed receiving run")
    need(jobs["total_count"]==1 and len(jobs["jobs"])==1,"whole single receiving job")
    job = jobs["jobs"][0]
    need(job["id"]==JOB and job["run_id"]==RUN and job["head_sha"]==HEAD
         and job["status"]=="completed" and job["conclusion"]=="success"
         and [x["number"] for x in job["steps"]]==[1,2,3,4,5,6,7,14,15],
         "complete nine original steps and non-contiguous ordinals")
    need(artifacts["total_count"]==1 and len(artifacts["artifacts"])==1,"complete receiving artifact list")
    artifact = artifacts["artifacts"][0]
    need(artifact["id"]==17261819606 and artifact["size_in_bytes"]==245059018 and
         artifact["digest"]=="sha256:14b1775167a9e1f378a0a4ef2b58c60207d1b5fbdf7d4d3b58f769c15ac9e558"
         and artifact["workflow_run"]["id"]==RUN and artifact["workflow_run"]["head_sha"]==HEAD
         and artifact["expired"] is False,"fixed receiving artifact metadata, never downloaded here")

def parts(raw):
    start = 0
    while start<len(raw):
        end = min(start+PART,len(raw))
        if end<len(raw):
            while end>start and raw[end]&192==128:
                end -= 1
        need(end>start,"nonempty bounded UTF8 part")
        part = raw[start:end]
        need(part.decode("utf-8").encode("utf-8")==part,"exact whole UTF8 part")
        yield start,end,part
        start = end

def run(args):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.implementation.name=="cpython"
         and sys.version_info[:2]==(3,12),"isolated exact CPython3.12")
    need(os.environ.get("GITHUB_REPOSITORY")==REPO,"same authorized repository")
    need(re.fullmatch(r"[0-9a-f]{64}",args.source_lock_sha256) is not None,"fixed lock SHA256")
    lock_raw,lock_fact = read_file(HERE/"source-lock.json")
    need(identity(lock_raw)["sha256"]==args.source_lock_sha256,"whole source lock pin")
    lock = decode(lock_raw)
    fixed = {"source-lock.json":{"identity":identity(lock_raw),"physical":lock_fact}}
    fixed_bytes = {}
    need(set(lock["files"])=={"capture.py","contract.json","original-run.json","original-jobs.json",
                             "original-artifacts.json"},"all and only complete fixed sources")
    for name,pin in lock["files"].items():
        raw,fact = read_file(HERE/name,pin)
        fixed[name] = {"identity":pin,"physical":fact}
        fixed_bytes[name] = raw
    contract = decode(fixed_bytes["contract.json"])
    need(contract["receiving_run"]==RUN and contract["receiving_job"]==JOB
         and contract["receiving_head"]==HEAD and contract["maximum_log_bytes"]==MAX_LOG
         and contract["maximum_part_bytes"]==PART and contract["original_artifact"]==17251502116
         and contract["original_artifact_reexecuted"] is False
         and contract["strict152_source_changed"] is False,"fixed custody-only contract")
    expected = {kind:decode(fixed_bytes["original-"+kind+".json"]) for kind in ("run","jobs","artifacts")}
    validate_expected(expected)
    output = args.output.absolute()
    need(output.resolve(strict=False)==output and not output.exists(),"fresh canonical evidence directory")
    output.mkdir(parents=True,exist_ok=False)
    result = {"schema":"heptatorch.current3424.complete-relay-log-recovery.v1",
              "status":"FAIL_COMPLETE_RECEIVING_LOG_CUSTODY","receiving_run":RUN,"receiving_job":JOB,
              "receiving_head":HEAD,"whole_log_received":False,"complete_source_custody":fixed,
              "original_failed_artifact":17251502116,"original_artifact_reexecuted":False,
              "compiler_reexecuted":False,"linker_reexecuted":False,"native_reexecuted":False,
              "strict152_executed":False,"first_native_linker_refusal_proven":False,"qualification":"HOLD"}
    client = Client(os.environ.get("GH_TOKEN"))
    try:
        before,before_rows = metadata(client,expected,output,"before")
        result["complete_before_official"] = before_rows
        raw,download = client.download_log(output/"complete-original-job.log")
        result["complete_download"] = download
        result["whole_log_received"] = True
        result["complete_log"] = identity(raw)
        rows = []
        result["complete_log_parts"] = rows
        for index,(start,end,part) in enumerate(parts(raw)):
            name = "complete-original-job.part-"+str(index).zfill(3)+".log"
            write_new(output/name,part)
            row = client.preserve(name,part)
            row.update(ordinal=index,byte_start=start,byte_end=end)
            rows.append(row)
            write_new(output/("part-receipt-"+str(index).zfill(3)+".json"),canonical(row))
        need(sum(row["bytes"] for row in rows)==len(raw) and
             b"".join(read_file(output/row["name"])[0] for row in rows)==raw,
             "all original log bytes covered once in original order")
        result["complete_log_git_blob_sha1_not_published_as_whole"] = git_blob(raw)
        result["part_join"] = "concatenate exact decoded UTF8 part bytes in ordinal order with no separator"
        after,after_rows = metadata(client,expected,output,"after")
        need(before==after,"all complete official responses unchanged during transfer")
        result["complete_after_official"] = after_rows
        for name,row in fixed.items():
            current,fact = read_file(HERE/name,row["identity"])
            need(fact==row["physical"],"complete capture sources remain physically unchanged")
        result.update(status="PASS_COMPLETE_ORIGINAL_RECEIVING_JOB_LOG_FROZEN",
                      complete_official_records_unchanged=True,no_ref_tree_or_commit_updated=True,
                      strict152_must_receive_original_head_and_metadata=True,
                      complete_api_requests=client.requests,
                      current_transport_context={key:os.environ.get(key) for key in
                         ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB")})
        index_raw = canonical(result)
        write_new(output/"complete-log-index.json",index_raw)
        index = client.preserve("complete-log-index.json",index_raw)
        write_new(output/"complete-log-index-locator.json",canonical(index))
        print(json.dumps({"status":result["status"],"complete_log":result["complete_log"],
                          "complete_parts":len(rows),"index":index,"strict152_executed":False,
                          "qualification":"HOLD"},sort_keys=True),flush=True)
    except BaseException as error:
        result["status"] = "FAIL_COMPLETE_RECEIVING_LOG_CUSTODY"
        result["failure"] = safe_error(error)
        result["complete_api_requests"] = client.requests
        write_new(output/"failure.json",canonical(result))
        print(json.dumps({"status":result["status"],"failure":result["failure"],
                          "whole_log_received":result["whole_log_received"],
                          "complete_partial_blob_receipts":result.get("complete_log_parts",[]),
                          "qualification":"HOLD"},sort_keys=True),flush=True)
        raise SystemExit(1)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    run(parser.parse_args())

if __name__=="__main__":
    main()
