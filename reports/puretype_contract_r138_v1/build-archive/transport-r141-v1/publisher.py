#!/usr/bin/env python3
"""Immutable, resumable, fully verified Git transport for exact local artifacts."""
import base64,fcntl,hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path

def need(value,message):
    if not value: raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def encode(value): return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()

def durable(path,raw):
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    directory=os.open(str(path.parent),os.O_RDONLY)
    try: os.fsync(directory)
    finally: os.close(directory)

def exact_or_create(path,raw):
    if path.exists(): need(path.read_bytes()==raw,"existing immutable local bytes: "+str(path))
    else: durable(path,raw)

def stable(path,expected=None):
    first=path.lstat()
    need(stat.S_ISREG(first.st_mode) and not path.is_symlink(),"regular original file")
    raw=path.read_bytes();last=path.lstat()
    identity=lambda s:[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns]
    need(identity(first)==identity(last) and len(raw)==last.st_size,"whole stable original")
    actual=dict(**pin(raw),mode=stat.S_IMODE(last.st_mode),identity=identity(last))
    if expected:
        for key in ("bytes","sha256","mode"):
            if key in expected: need(actual[key]==expected[key],"whole fixed original "+key+": "+str(path))
    return raw,actual

def main():
    need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"isolated exact Python execution")
    request=json.loads(sys.argv[1])
    need(request["config"]["repository"]=="TrillionniumFoundation/HeptaTorch","fixed authorized repository")
    need(request["config"]["authorized_identity"]=={"login":"ProfHepta","id":102159240},"fixed original authorized identity")
    need(request["config"]["chunk_raw_bytes"]==1048576,"fixed one MiB raw chunks")
    output=Path(request["output"]);output.mkdir(parents=True,exist_ok=True)
    lock=(output/"publisher.lock").open("a+")
    fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
    source=sys.orig_argv[sys.orig_argv.index("-c")+1] if "-c" in sys.orig_argv else Path(__file__).read_text()
    exact_or_create(output/"publisher.py",source.encode())
    exact_or_create(output/"config.json",encode(request["config"]))
    attempts=output/"attempts";attempts.mkdir(exist_ok=True)
    attempt=attempts/(str(time.time_ns())+"-"+str(os.getpid()));attempt.mkdir()
    durable(attempt/"request.json",encode(request))
    reserve=request.get("remaining_reserve",200)
    api_remaining=None
    def call(method,endpoint,directory,payload=None):
        nonlocal api_remaining
        need(endpoint=="/user" or endpoint.startswith("/repos/TrillionniumFoundation/HeptaTorch/git/blobs"),"immutable authorized endpoints only")
        need(method in ("GET","POST") and (method!="POST" or endpoint.endswith("/git/blobs")),"no Git ref mutation")
        if api_remaining is not None: need(api_remaining>reserve,"official core remaining reached reserved boundary")
        directory.mkdir(parents=True)
        argv=["/usr/bin/gh","api","--include","--method",method,endpoint]
        if payload is not None:
            durable(directory/"body.json",encode(payload));argv.extend(["--input",str(directory/"body.json")])
        durable(directory/"request.json",encode(dict(argv=argv,cwd=str(output),timeout_seconds=180,credential_values_read_or_printed=False)))
        start=time.monotonic()
        child=subprocess.Popen(argv,cwd=output,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        timed_out=False
        try: stdout,stderr=child.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            timed_out=True;child.kill();stdout,stderr=child.communicate(timeout=15)
        durable(directory/"stdout",stdout);durable(directory/"stderr",stderr)
        receipt=dict(argv=argv,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,stdout=pin(stdout),stderr=pin(stderr))
        durable(directory/"receipt.json",encode(receipt))
        need(stdout.startswith(b"HTTP/"),"original complete HTTP headers retained")
        separator=b"\r\n\r\n" if b"\r\n\r\n" in stdout else b"\n\n"
        header,body=stdout.split(separator,1)
        lines=header.decode().splitlines();code=int(lines[0].split()[1])
        headers={line.split(":",1)[0].strip().lower():line.split(":",1)[1].strip() for line in lines[1:] if ":" in line}
        need("x-ratelimit-remaining" in headers,"official response rate remaining")
        api_remaining=int(headers["x-ratelimit-remaining"])
        durable(directory/"http.json",encode(dict(status=code,headers=headers,body=pin(body))))
        need(child.returncode==0 and not timed_out and 200<=code<300,"immutable API failed; original result retained: "+str(directory))
        return json.loads(body),receipt
    def transaction(raw,label):
        expected=pin(raw);blob=expected["blob"]
        directory=output/"transactions"/blob;directory.mkdir(parents=True,exist_ok=True)
        if (directory/"verified.json").exists():
            proof=json.loads((directory/"verified.json").read_bytes())
            need(proof["pin"]==expected and (directory/"returned.bin").read_bytes()==raw,"whole prior verified immutable bytes")
            return proof
        intent=directory/"POST-intent.json"
        if not intent.exists():
            durable(intent,encode(dict(pin=expected,label=label,automatic_retry=False)))
            value,receipt=call("POST","/repos/TrillionniumFoundation/HeptaTorch/git/blobs",directory/"POST",dict(content=base64.b64encode(raw).decode("ascii"),encoding="base64"))
            durable(directory/"POST-response.json",encode(dict(response=value,receipt=receipt)))
            need(value["sha"]==blob,"created Git SHA equals complete fixed local bytes")
        # A saved intent without response is UNKNOWN. Only GET the computed SHA;
        # never repeat POST automatically, even if reconciliation returns 404.
        value,receipt=call("GET","/repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+blob,directory/("GET-"+str(time.time_ns())))
        need(value["sha"]==blob and value["size"]==len(raw) and value["encoding"]=="base64","complete remote blob identity")
        returned=base64.b64decode("".join(value["content"].split()),validate=True)
        need(returned==raw and pin(returned)==expected,"every complete GET byte equals local original")
        exact_or_create(directory/"returned.bin",returned)
        proof=dict(pin=expected,label=label,complete_GET_equal=True,POST_response_present=(directory/"POST-response.json").exists(),GET_receipt=receipt)
        durable(directory/"verified.json",encode(proof))
        return proof
    try:
        identity,_=call("GET","/user",attempt/"identity")
        need({k:identity[k] for k in ("login","id")}==request["config"]["authorized_identity"],"same original authorized gh identity")
        print(json.dumps(dict(status="SAME_AUTHORIZED_IDENTITY",login=identity["login"],id=identity["id"],remaining=api_remaining)),flush=True)
        chunks=output/"chunks";chunks.mkdir(exist_ok=True)
        originals=[];parts=[]
        for file_index,row in enumerate(request["config"]["files"]):
            raw,actual=stable(Path(row["path"]),row)
            original=dict(row,original_identity=actual["identity"],parts=[])
            for offset in range(0,len(raw),request["config"]["chunk_raw_bytes"]):
                segment=raw[offset:offset+request["config"]["chunk_raw_bytes"]]
                transported=base64.b64encode(segment)
                part_index=len(parts);path=chunks/("part-%04d.b64"%part_index)
                exact_or_create(path,transported)
                part=dict(index=part_index,file_index=file_index,offset=offset,raw=pin(segment),transport=pin(transported),path=str(path))
                parts.append(part);original["parts"].append(part_index)
            originals.append(original)
        plan=dict(schema="heptatorch.complete-original-artifact-immutable-transport-plan.v1",repository=request["config"]["repository"],authorized_identity=request["config"]["authorized_identity"],transport_encoding="base64-as-UTF8-no-newline",config=pin(encode(request["config"])),publisher=pin(source.encode()),files=originals,parts=parts,full_original_files=len(originals),full_original_bytes=sum(x["bytes"] for x in originals),no_runtime_qualification_claimed=True,ref_updates_attempted=0)
        plan_raw=encode(plan);exact_or_create(output/"plan.json",plan_raw)
        plan_proof=transaction(plan_raw,"complete fixed transport plan; individual parts may remain unpublished")
        print(json.dumps(dict(status="PLAN_FULL_GET_VERIFIED",plan=plan_proof["pin"],parts=len(parts),files=len(originals),bytes=plan["full_original_bytes"])),flush=True)
        begin=request.get("start",0);end=request.get("stop",len(parts))
        need(isinstance(begin,int) and isinstance(end,int) and 0<=begin<=end<=len(parts),"fixed bounded selected transport range")
        completed=[]
        for part in parts[begin:end]:
            transported=Path(part["path"]).read_bytes()
            need(pin(transported)==part["transport"],"whole exact saved transport part")
            need(pin(base64.b64decode(transported,validate=True))==part["raw"],"whole exact decoded original part")
            proof=transaction(transported,"original file %d offset %d"%(part["file_index"],part["offset"]))
            completed.append(dict(index=part["index"],pin=proof["pin"],complete_GET_equal=True))
            with (output/"verified-events.jsonl").open("ab") as events:
                events.write((json.dumps(completed[-1],sort_keys=True)+"\n").encode());events.flush();os.fsync(events.fileno())
            print(json.dumps(dict(status="PART_FULL_GET_VERIFIED",index=part["index"],blob=proof["pin"]["blob"],raw_bytes=part["raw"]["bytes"],remaining=api_remaining)),flush=True)
        for row in originals:
            _,actual=stable(Path(row["path"]),row)
            need(actual["identity"]==row["original_identity"],"all original bytes, modes, identities unchanged after selected complete readback")
        report=dict(status="PASS_SELECTED_COMPLETE_ORIGINAL_ARTIFACT_TRANSPORT",plan=plan_proof["pin"],start=begin,stop=end,parts_total=len(parts),selected_verified=completed,all_original_bytes_modes_identities_unchanged=True,remaining=api_remaining,ref_updates_attempted=0,whole_archives_cloud_restored=False,Library_saved=False,full_rewrite_complete=False)
        durable(attempt/"report.json",encode(report))
        print(json.dumps(report),flush=True)
        return 0
    except BaseException as error:
        failure=dict(status="FAIL_PRESERVED_OR_UNKNOWN_IMMUTABLE_ARTIFACT_TRANSPORT",error=type(error).__name__,message=str(error),traceback=traceback.format_exc(),automatic_POST_retry=False,ref_updates_attempted=0,remaining=api_remaining)
        durable(attempt/"failure.json",encode(failure));print(json.dumps(failure),flush=True);return 1

if __name__=="__main__": raise SystemExit(main())
