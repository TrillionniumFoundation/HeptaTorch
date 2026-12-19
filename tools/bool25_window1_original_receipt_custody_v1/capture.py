"""Preserve fixed Bool window1 original log and exact receipt metadata as immutable blobs."""
import argparse, ast, base64, hashlib, json, os, re, stat, sys, types
from pathlib import Path
import urllib.error, urllib.parse, urllib.request
REPO = "TrillionniumFoundation/HeptaTorch"
API = "https://api.github.com/repos/" + REPO
RUN, JOB = 50469059923, 155725689462
HEAD = "36d210adf67441623f4514cfc8145156dd431588"
WORKFLOW = ".github/workflows/hia-bool25-application-report-receive-windows.yml"
MAX_LOG, PART = 33554432, 675000
SCHEMA = "heptatorch.bool25-window1-original-receipt-custody"
PARTS_PER_TRANSPORT, MAX_TRANSPORT_TEXT, MAX_INDEX = 32, 33554432, 900000
PHYSICAL = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]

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
        allowed = {"/actions/runs/"+str(RUN),"/actions/runs/"+str(RUN)+"/attempts/1/jobs?per_page=100",
                   "/actions/runs/"+str(RUN)+"/artifacts?per_page=100",
                   "/actions/jobs/"+str(JOB)+"/logs"}
        blob_read = re.fullmatch(r"/git/blobs/[0-9a-f]{40}",path) is not None
        need((method=="GET" and (path in allowed or blob_read)) or
             (method=="POST" and path=="/git/blobs"),"only fixed reads and immutable blob APIs")
        need((method=="POST") == (value is not None),"exact API method/body")
        headers = {"Accept":"application/vnd.github+json","Authorization":"Bearer "+self.token,
                   "X-GitHub-Api-Version":"2022-11-28","Accept-Encoding":"identity",
                   "User-Agent":"HeptaTorch-fixed-bool1-log-custody"}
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
                    "User-Agent":"HeptaTorch-fixed-bool1-log-custody"},method="GET")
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

def fixed_official(expected, contract):
    run,jobs,artifacts=(expected[k] for k in ("run","jobs","artifacts"))
    need(run["id"]==RUN and run["head_sha"]==HEAD and run["path"]==WORKFLOW
         and run["head_branch"]=="hia/continuation-20261215" and run["event"]=="push"
         and run["status"]=="completed" and run["conclusion"]=="success" and run["run_attempt"]==1
         and run["workflow_id"]==460207519 and run["repository"]["id"]==1458991568
         and run["repository"]["full_name"]==REPO,"exact completed successful original two-window run")
    need(jobs["total_count"]==len(jobs["jobs"])==2
         and {j["id"] for j in jobs["jobs"]}=={155725689749,JOB},"both complete original jobs")
    need(artifacts["total_count"]==len(artifacts["artifacts"])==2
         and {a["id"] for a in artifacts["artifacts"]}=={17303509514,17305098098},
         "both complete original artifact records; only window1 is a download target")
    window=contract["windows"][0]
    job=next(j for j in jobs["jobs"] if j["id"]==JOB)
    artifact=next(a for a in artifacts["artifacts"] if a["id"]==17305098098)
    need(job==window["complete_fixed_job"] and artifact==window["complete_fixed_artifact"],
         "whole fixed original window1 job and artifact objects")
    need(job["run_id"]==RUN and job["head_sha"]==HEAD and job["run_attempt"]==1
         and job["name"]=="receive (1)" and job["status"]=="completed" and job["conclusion"]=="success"
         and [s["number"] for s in job["steps"]]==[1,2,3,4,5,6,7,14,15]
         and all(s["status"]=="completed" and s["conclusion"]=="success" for s in job["steps"]),
         "all nine actual window1 steps and their original non-contiguous ordinals")
    need(artifact["expired"] is False and artifact["size_in_bytes"]==30646374
         and artifact["digest"]=="sha256:addb41bf7436e7b1703a98ca39d9fb57df95ca025a75db71f578e7cfd9b361b0"
         and artifact["workflow_run"]["id"]==RUN and artifact["workflow_run"]["head_sha"]==HEAD,
         "one fixed whole receipt ZIP; no arbitrary artifact input")

def metadata(client,expected,contract,output,moment):
    paths={"run":"/actions/runs/"+str(RUN),
           "jobs":"/actions/runs/"+str(RUN)+"/attempts/1/jobs?per_page=100",
           "artifacts":"/actions/runs/"+str(RUN)+"/artifacts?per_page=100"}
    actual,files={},[]
    for kind,path in paths.items():
        raw=client.api(path)
        value=decode(raw)
        need(value==expected[kind],"whole fixed terminal official object unchanged: "+kind)
        target=output/"official"/moment/(kind+".json")
        write_new(target,raw)
        actual[kind]=value
        files.append(dict(name="current-official/"+moment+"/"+kind+".json",path=target,
                          identity=identity(raw),role="complete-current-official-response"))
    fixed_official(actual,contract)
    return actual,files

def source_admission(args,output):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.implementation.name=="cpython"
         and sys.version_info[:2]==(3,12),"isolated exact CPython3.12")
    need(os.environ.get("GITHUB_REPOSITORY")==REPO
         and re.fullmatch(r"[0-9a-f]{40}",os.environ.get("GITHUB_SHA","")) is not None,
         "same repository and exact current source commit")
    need(re.fullmatch(r"[0-9a-f]{64}",args.source_lock_sha256) is not None,"whole fixed lock SHA")
    lockraw,lockfact=read_file(HERE/"source-lock.json")
    need(identity(lockraw)["sha256"]==args.source_lock_sha256,"complete source lock identity")
    lock=decode(lockraw)
    need(lock["schema"]==SCHEMA+".source-lock.v1","exact isolated log-and-metadata profile")
    expected_names={"capture.py","receipt_metadata.py","contract.json","README.md",
        "original-run.json","original-jobs.json","original-artifacts.json","original-dedicated-log-failure.json",
        "original-body-receive.py","original-body-contract.json","original-body-source-lock.json",
        "original-body-workflow.json","original-failed-export-inventory.json",
        "original-transport-bound-diagnostic.json","original_zip_receiver.py","original_download.py"}
    need(set(lock["files"])==expected_names,"all and only16 complete source inputs")
    sources,records={},{}
    for name,pin in lock["files"].items():
        raw,fact=read_file(HERE/name,pin)
        sources[name]=raw
        records[name]=dict(identity=pin,physical=fact)
        if name.endswith(".py"):
            ast.parse(raw,filename=name)
            compile(raw,name,"exec",dont_inherit=True,optimize=0)
    contract=decode(sources["contract.json"])
    need(contract["schema"]==SCHEMA+".contract.v1" and contract["repository"]==REPO
         and contract["namespace"]=="tools/bool25_window1_original_receipt_custody_v1"
         and contract["workflow_path"]==".github/workflows/hia-bool25-window1-original-receipt-custody.yml"
         and contract["receipt_run"]==RUN and contract["receipt_head"]==HEAD
         and contract["receipt_attempt"]==1 and contract["receipt_workflow_path"]==WORKFLOW
         and len(contract["windows"])==1 and contract["windows"][0]["index"]==1
         and contract["windows"][0]["job_id"]==JOB,"fixed original target and no selectable target arguments")
    need(contract["transport_profiles"]=={
        "log":dict(maximum_original_log_bytes=33554432,maximum_all_transfer_raw_bytes=35651584,
                   maximum_transport_partitions=2,expected_complete_files=9),
        "metadata":dict(maximum_original_metadata_bytes=67108864,maximum_all_transfer_raw_bytes=69206016,
                        maximum_transport_partitions=4,expected_complete_files=32)}
         and contract["transport_limits"]==dict(raw_part_bytes=PART,maximum_base64_part_characters=900000,
             maximum_payload_parts_per_partition=PARTS_PER_TRANSPORT,
             maximum_partition_text_bytes=MAX_TRANSPORT_TEXT,maximum_index_bytes=MAX_INDEX),
         "exact new explicitly partitioned transport limits; original application limits remain separate")
    expected={k:decode(sources["original-"+k+".json"]) for k in ("run","jobs","artifacts")}
    fixed_official(expected,contract)
    failure=decode(sources["original-dedicated-log-failure.json"])
    need(failure["run"]==RUN and failure["job"]==JOB and failure["original_job_conclusion"]=="success"
         and failure["original_job_reclassified"] is False and failure["complete_tool_result"]["isError"] is True,
         "the whole dedicated connector failure remains preserved")
    body=decode(sources["original-body-contract.json"])
    need(body["limits"]==contract["original_body_limits"]
         and identity(sources["original-body-source-lock.json"])==contract["original_source_lock"]
         and identity(sources["original-body-workflow.json"])==contract["original_receipt_workflow_source"],
         "whole original writer contract, source lock, workflow and unchanged original budgets")
    wfraw,wffact=read_file(ROOT/contract["workflow_path"])
    proof=dict(schema=SCHEMA+".source-custody.v1",status="PASS_ALL_FIXED_LOG_AND_METADATA_SOURCES",
        complete_inputs=records,source_lock=dict(identity=identity(lockraw),physical=lockfact),
        workflow=dict(path=contract["workflow_path"],identity=identity(wfraw),physical=wffact),
        original_writer=identity(sources["original-body-receive.py"]),
        original_dedicated_failure=identity(sources["original-dedicated-log-failure.json"]),
        current_context={k:os.environ.get(k) for k in
            ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF")},
        archived_code_executed=False,original_application_rerun=False,qualification="HOLD")
    write_new(output/"source-custody.json",canonical(proof))
    return contract,sources,records,expected,dict(lock=(lockraw,lockfact),workflow=(wfraw,wffact))

def source_finish(contract,records,extra):
    for name,row in records.items():
        need(read_file(HERE/name,row["identity"])[1]==row["physical"],"all16 complete source physical states unchanged")
    need(read_file(HERE/"source-lock.json")==extra["lock"]
         and read_file(ROOT/contract["workflow_path"])==extra["workflow"],
         "entire lock and workflow unchanged through complete payload readback")

def upload_files(client,files,output,state,profile):
    for item in files:
        name=item["name"]
        need(isinstance(name,str) and name and "\\" not in name and not name.startswith("/")
             and all(p not in ("",".","..") for p in name.split("/"))
             and name not in {r["name"] for r in state["files"]},"unique safe full evidence name")
        raw,fact=read_file(item["path"],item["identity"])
        state["raw_bytes"]+=len(raw)
        need(state["raw_bytes"]<=profile["maximum_all_transfer_raw_bytes"],"complete independent transfer raw bound")
        record=dict(ordinal=len(state["files"]),name=name,identity=identity(raw),physical=fact,
                    role=item["role"],parts=[])
        state["files"].append(record)
        for part_index,start in enumerate(range(0,max(1,len(raw)),PART)):
            part=raw[start:start+PART]
            encoded=base64.b64encode(part)
            need(len(encoded)<=900000 and base64.b64decode(encoded,validate=True)==part,
                 "canonical whole binary part with no normalization")
            ordinal=len(state["payloads"])
            payload_name="payloads/part-"+str(ordinal).zfill(5)+".b64"
            write_new(output/payload_name,encoded)
            receipt=client.preserve(payload_name,encoded)
            pin=dict(ordinal=ordinal,file_ordinal=record["ordinal"],part_index=part_index,
                byte_start=start,byte_end=start+len(part),original_part=identity(part),
                payload=receipt,encoding="canonical-base64-of-exact-original-bytes")
            state["payloads"].append(pin)
            record["parts"].append(pin)
            write_new(output/("readbacks/part-"+str(ordinal).zfill(5)+".json"),canonical(pin))
        need(record["parts"][0]["byte_start"]==0 and record["parts"][-1]["byte_end"]==len(raw)
             and all(a["byte_end"]==b["byte_start"] for a,b in zip(record["parts"],record["parts"][1:])),
             "all original file byte intervals cover the complete file exactly once")
        need(read_file(item["path"],record["identity"])==(raw,fact),
             "whole original file and physical state unchanged through every remote part readback")
        state["file_inputs"].append(dict(path=item["path"],identity=record["identity"],physical=fact))

def finalize_transfer(client,contract,kind,output,state,detail):
    profile=contract["transport_profiles"][kind]
    need(len(state["files"])==profile["expected_complete_files"] and state["payloads"]
         and len({r["name"] for r in state["files"]})==len(state["files"]),
         "complete fixed file population for this acquisition mode")
    for r in state["file_inputs"]:
        need(read_file(r["path"],r["identity"])[1]==r["physical"],
             "every whole input is stable after complete upload")
    payloads=state["payloads"]
    chunks=[payloads[i:i+PARTS_PER_TRANSPORT] for i in range(0,len(payloads),PARTS_PER_TRANSPORT)]
    need(1<=len(chunks)<=profile["maximum_transport_partitions"],"explicit bounded independent transport partition count")
    partitions=[]
    for ordinal,rows in enumerate(chunks):
        value=dict(schema=SCHEMA+".transport-partition.v1",status="PASS_ALL_PART_PAYLOADS_FULLY_READ_BACK",
            kind=kind,receipt_run=RUN,receipt_job=JOB,receipt_head=HEAD,receipt_attempt=1,
            partition_index=ordinal,partition_count=len(chunks),
            first_payload=rows[0]["ordinal"],end_payload=rows[-1]["ordinal"]+1,
            complete_payloads=rows,encoded_payload_bytes=sum(r["payload"]["bytes"] for r in rows),
            partition_text_limit=MAX_TRANSPORT_TEXT,includes_final_collection_index=ordinal==len(chunks)-1,
            original_application_qualification_recomputed=False,qualification="HOLD")
        raw=canonical(value)
        need(len(raw)<=MAX_INDEX,"complete partition index bound")
        entry=dict(index=ordinal,name="transport-index-"+str(ordinal).zfill(3)+".json",
            blob=git_blob(raw),identity=identity(raw),
            encoded_payload_bytes=value["encoded_payload_bytes"],index_bytes=len(raw),
            first_payload=value["first_payload"],end_payload=value["end_payload"])
        partitions.append((entry,raw))
    public_partitions=[r for r,_ in partitions]
    collection=dict(schema=SCHEMA+".collection.v1",
        status="PASS_COMPLETE_FIXED_ORIGINAL_WINDOW1_"+("JOB_LOG" if kind=="log" else "22_METADATA")+"_BYTES",
        kind=kind,original_run=RUN,original_job=JOB,original_head=HEAD,original_attempt=1,
        original_workflow=WORKFLOW,complete_files=state["files"],complete_file_count=len(state["files"]),
        complete_raw_bytes=state["raw_bytes"],complete_payload_count=len(payloads),
        complete_partitions=public_partitions,partition_count=len(partitions),
        maximum_text_bytes_per_partition=MAX_TRANSPORT_TEXT,actual_details=detail,
        current_transport_is_separate_from_original_application=True,
        partitions_combined_are_not_claimed_to_fit_one32MiB=True,
        original_dedicated_log_failure_reclassified=False,original_global_export_failure_reclassified=False,
        original_application_qualification_recomputed=False,archived_code_executed=False,
        native_executed=False,Torch_executed=False,refs_trees_commits_written=False,qualification="HOLD")
    raw=canonical(collection)
    need(len(raw)<=MAX_INDEX,"complete final collection index bound")
    for ordinal,(entry,index_raw) in enumerate(partitions):
        total=entry["encoded_payload_bytes"]+len(index_raw)+(len(raw) if ordinal==len(partitions)-1 else 0)
        need(total<=MAX_TRANSPORT_TEXT,"every independent32MiB transport includes all payloads and its complete indexes")
    for entry,index_raw in partitions:
        write_new(output/entry["name"],index_raw)
        made=client.preserve(entry["name"],index_raw)
        need(made["blob"]==entry["blob"] and dict(bytes=made["bytes"],sha256=made["sha256"])==entry["identity"],
             "complete partition index remote equality")
    write_new(output/"collection.json",raw)
    result=client.preserve("collection.json",raw)
    write_new(output/"collection-locator.json",canonical(result))
    return collection,result

def run(args):
    output=args.output.absolute()
    need(output.resolve(strict=False)==output and not output.exists()
         and not output.is_relative_to(ROOT),"fresh canonical output outside checkout")
    output.mkdir(parents=True,exist_ok=False)
    result=dict(schema=SCHEMA+".result.v1",status="FAIL_FIXED_ORIGINAL_WINDOW1_CUSTODY",
        kind=args.kind,original_run=RUN,original_job=JOB,original_head=HEAD,original_attempt=1,
        whole_original_log_received=False,complete_original_metadata_received=False,
        original_dedicated_log_failure_reclassified=False,original_global_export_failure_reclassified=False,
        native_executed=False,Torch_executed=False,original_application_rerun=False,
        archived_code_executed=False,refs_trees_commits_written=False,qualification="HOLD")
    state=dict(files=[],payloads=[],file_inputs=[],raw_bytes=0)
    client=None
    try:
        contract,sources,source_rows,expected,extra=source_admission(args,output)
        client=Client(os.environ.get("GH_TOKEN"))
        before,before_files=metadata(client,expected,contract,output,"before")
        if args.kind=="log":
            raw,facts=client.download_log(output/"complete-original-window1-job.log")
            result["whole_original_log_received"]=True
            result["whole_original_log"]=identity(raw)
            write_new(output/"complete-log-download.json",canonical(facts))
            files=[dict(name="original-job/complete-window1.log",path=output/"complete-original-window1-job.log",
                        identity=identity(raw),role="entire-original-job-log-without-parsing-or-normalization"),
                   dict(name="current-log-acquisition/complete-log-download.json",path=output/"complete-log-download.json",
                        identity=identity(canonical(facts)),role="complete-current-log-download-custody")]
            detail=dict(whole_original_log=identity(raw),download=facts,
                        whole_original_log_received=True,window1_ZIP_downloaded_by_this_stage=False)
            del raw
        else:
            cache=Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)/"bool25-window1-fixed-receipt-metadata-cache"
            need(not cache.exists() and not cache.is_relative_to(ROOT) and not cache.is_relative_to(output)
                 and not output.is_relative_to(cache),"fresh independent metadata archive cache")
            cache.mkdir(parents=False,exist_ok=False)
            module_raw=sources["receipt_metadata.py"]
            module=types.ModuleType("fixed_bool1_receipt_metadata")
            module.__file__=str(HERE/"receipt_metadata.py")
            exec(compile(module_raw,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
            files,detail=module.receive_metadata(contract,sources,output,cache,client.token)
            result["complete_original_metadata_received"]=True
            result["complete_metadata"]=detail
        source_raw,_=read_file(output/"source-custody.json")
        files.append(dict(name="current-source/source-custody.json",path=output/"source-custody.json",
                          identity=identity(source_raw),role="all-whole-fixed-source-inputs-and-current-physical-custody"))
        files+=before_files
        upload_files(client,files,output,state,contract["transport_profiles"][args.kind])
        after,after_files=metadata(client,expected,contract,output,"after")
        need(before==after,"all full official objects unchanged through complete original payload upload")
        upload_files(client,after_files,output,state,contract["transport_profiles"][args.kind])
        source_finish(contract,source_rows,extra)
        detail.update(complete_official_before_after_equal=True,
            all_sources_physically_unchanged=True,
            complete_api_requests_before_indexes=client.requests.copy(),
            complete_context={k:os.environ.get(k) for k in
                ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB")})
        collection,locator=finalize_transfer(client,contract,args.kind,output,state,detail)
        result.update(status=collection["status"],collection=locator,
            complete_file_count=collection["complete_file_count"],complete_payload_count=collection["complete_payload_count"],
            complete_partition_count=collection["partition_count"],complete_raw_bytes=collection["complete_raw_bytes"],
            complete_api_requests=client.requests)
        write_new(output/"result.json",canonical(result))
        print(json.dumps(dict(status=result["status"],kind=args.kind,original_run=RUN,original_job=JOB,
            collection=locator,complete_files=result["complete_file_count"],
            complete_partitions=result["complete_partition_count"],qualification="HOLD"),sort_keys=True),flush=True)
    except BaseException as error:
        result["failure"]=safe_error(error)
        result["complete_partial_file_records"]=state["files"]
        result["complete_verified_payload_receipts"]=state["payloads"]
        result["complete_api_requests"]=client.requests if client is not None else []
        write_new(output/"failure.json",canonical(result))
        print(json.dumps(dict(status=result["status"],kind=args.kind,failure=result["failure"],
            verified_payloads=len(state["payloads"]),whole_original_log_received=result["whole_original_log_received"],
            complete_original_metadata_received=result["complete_original_metadata_received"],qualification="HOLD"),
            sort_keys=True),flush=True)
        raise SystemExit(1)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--kind",choices=("log","metadata"),required=True)
    run(parser.parse_args())

if __name__=="__main__":
    main()
