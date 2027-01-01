#!/usr/bin/env python3
"""Full readback of recorded numerical observations; no HIA re-execution."""
import argparse,base64,collections,gzip,hashlib,io,json,os,resource,signal,stat,time,zipfile,zlib
from pathlib import Path
checks=0
def require(ok,label):
    global checks
    checks+=1
    if not ok: raise AssertionError(label)
def content(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def matches(b,p,label):
    got=content(b)
    for k in ("bytes","sha256","git_blob_sha"):
        if k in p: require(got[k]==p[k],label+"/"+k)
    return got
def version(s):
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def stable(p):
    require(p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents)),"safe local path")
    a=p.stat()
    require(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single link")
    b=p.read_bytes();z=p.stat()
    require(version(a)==version(z),"stable complete read "+str(p))
    return b,version(z)
def alarm(s,f): raise TimeoutError("read-only audit 60-second cap")
def main():
    ap=argparse.ArgumentParser()
    for a in ("root","expected","output"): ap.add_argument("--"+a,required=True)
    a=ap.parse_args();root=Path(a.root);out=Path(a.output)
    require(not out.exists(),"fresh audit output")
    start=time.monotonic();cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(60)
    eraw,ev=stable(Path(a.expected))
    matches(eraw,dict(bytes=47341,sha256="41fb63d2551e3258d28b0d6e8b3ca49aaf4d74ac140780ad87071db09562747a"),"frozen manifest")
    expected=json.loads(eraw);require(len(expected)==204,"204 Git payloads")
    raws={};versions={}
    for row in expected:
        rel=row["path"]
        require(rel not in raws and not Path(rel).is_absolute() and ".." not in Path(rel).parts,"unique safe path")
        raw,v=stable(root/rel);matches(raw,row,rel);raws[rel]=raw;versions[rel]=v
    require({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}==set(raws),"exact payload population")
    doc=lambda p:json.loads(raws[p])
    all28=doc("checkpoint-2/ALL28_REPORT.json");plan=doc("PREDECLARED_PLAN.v2.json")
    planned={c["id"]:c for c in plan["cohorts"]}
    require(len(planned)==len(all28["cohorts"])==28 and {c["id"] for c in all28["cohorts"]}==set(planned),"all planned cohorts")
    totals=dict(rows=0,top_level_HIA_invocations=0,source_steps=0,decoded_bytes=0,decoded_lines=0,zip_bytes=0,gzip_bytes=0);cohorts=[]
    for group in all28["cohorts"]:
        ident=group["id"];base="actual/"+ident+"/"
        rraw=raws[base+"REPORT.json"];traw=raws[base+"TERMINAL.json"];r=json.loads(rraw);t=json.loads(traw)
        require(r["status"]=="PASS_FINITE_NUMERIC_COHORT_ONLY" and t["status"]=="PASS_FRESH_COHORT_PROCESS_ONLY",ident+" original status")
        require(r["frozen_cohort"]==planned[ident] and r["cohort"]==t["cohort"]==ident,ident+" identity")
        require(r["rows"]==r["expected_population"]==planned[ident]["population"]==group["rows"],ident+" population")
        require(r["mismatch_rows"]==0 and r["source_steps"]<=20000000,ident+" whole-cohort budget")
        require(r["counter_scope"]=="one original VM, cumulative original 20M steps for complete cohort",ident+" cumulative scope")
        require(r["observed_CPU"]==[90,90] and r["observed_AS"]==[2147483648,2147483648] and r["nice"]==19,ident+" original limits")
        require(r["cpu_seconds"]<=90 and r["elapsed_seconds"]<=120 and t["elapsed_seconds"]<=150,ident+" actual time")
        require(t["outer_seconds"]==150 and t["returncode"]==0 and t["reaped"] is True and t["stdout_eof"] is True and t["stderr_eof"] is True and t["timed_out"] is False and t["retries"]==0,ident+" complete terminal")
        require(r["bindings_before"]==r["bindings_after"] and r["full_static_source_closure_functions"]==44,ident+" original complete inputs")
        for k in ("Torch_executed","native_executed","host_numeric_HIA_substitution","public_entry_execution","Owner_qualification","runtime_qualification","original_all14_limits_changed"):
            require(r[k] is False,ident+" scope/"+k)
        matches(rraw,t["worker_report"]["content"],ident+" terminal report")
        index=doc(base+"capsule/INDEX.json");craw=raws[base+"capsule/CENSUS.json"];census=json.loads(craw)
        matches(craw,index["census"],ident+" census")
        archive=bytearray()
        for part in index["parts"]:
            carrier=doc(base+"capsule/"+part["name"]+".json")
            require(carrier["before"]==carrier["after"] and part["offset"]==len(archive),ident+" ordered stable fragment")
            b=base64.b64decode(carrier["base64"],validate=True)
            matches(b,part,ident+" fragment");matches(b,carrier,ident+" carrier");archive.extend(b)
        archive=bytes(archive)
        for p in (index["archive"],census["complete_zip"],group["whole_capsule"]): matches(archive,p,ident+" full ZIP")
        members={m["member"]:m for m in census["members"]}
        wanted={"REQUEST.json","TERMINAL.json","STDOUT.bin","STDERR.bin","worker/REPORT.json","worker/COMPLETE_PROOF.jsonl.gz"}
        require(len(members)==6 and set(members)==wanted,ident+" six members")
        decoded={}
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            require(len(z.infolist())==6 and set(z.namelist())==wanted,ident+" exact ZIP")
            by_name={m["member"]:m for m in census["all_ZIP_members"]}
            for name in sorted(wanted):
                b=z.read(name);matches(b,members[name]["content"],ident+"/"+name);matches(b,by_name[name],ident+"/ZIP/"+name)
                require(zlib.crc32(b)==z.getinfo(name).CRC==by_name[name]["CRC32"],ident+" complete CRC/"+name)
                decoded[name]=b
        require(decoded["TERMINAL.json"]==traw and decoded["worker/REPORT.json"]==rraw,ident+" whole reports equal")
        matches(decoded["REQUEST.json"],t["request"],ident+" request")
        for name,k in (("STDOUT.bin","stdout"),("STDERR.bin","stderr")): matches(decoded[name],t[k]["content"],ident+"/"+k)
        require(decoded["STDERR.bin"]==b"",ident+" empty stderr")
        proof=decoded["worker/COMPLETE_PROOF.jsonl.gz"]
        for p in (r["complete_proof"]["content"],group["proof"]): matches(proof,p,ident+" full gzip")
        digest=hashlib.sha256();byte_count=line_count=rows=steps=invocations=0
        calls=collections.Counter();blocks=collections.Counter();footer=None
        with gzip.GzipFile(fileobj=io.BytesIO(proof),mode="rb") as gz:
            for line in gz:
                require(line.endswith(b"\n"),ident+" complete record")
                digest.update(line);byte_count+=len(line);item=json.loads(line)
                if line_count==0:
                    require(item["kind"]=="header" and item["cohort"]==planned[ident],ident+" header")
                    require(item["source"]["bytes"]==15733074 and item["source"]["sha256"]=="af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129",ident+" exact source")
                    require(item["VM"]["bytes"]==7092 and item["VM"]["sha256"]=="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c",ident+" original VM")
                    require(item["closure"]["bytes"]==445311 and item["closure"]["sha256"]=="cca5174a612166ea671d9f73d7b8d69d340bb53d4c49c0ba54823faf5e38332b",ident+" entire closure")
                    for check in item["known_integer_checks"]: require(check["actual_hex"]==check["expected_hex"],ident+" integer calibration")
                elif item["kind"]=="case":
                    require(footer is None and item["index"]==rows,ident+" contiguous rows")
                    require(item["matches"] is True and item["unequal_invocation_indices"]==[],ident+" recorded comparison")
                    require(item["actual_hex"]==[x["expected_hex"] for x in item["invocations"]],ident+" every returned bit")
                    require(type(item["source_steps"]) is int and item["source_steps"]>=0,ident+" step delta")
                    require(item["stores"]==[],ident+" pure helper stores")
                    rows+=1;steps+=item["source_steps"];invocations+=len(item["invocations"])
                    calls.update(item["calls"]);blocks.update({(f,b):n for f,b,n in item["blocks"]})
                    require(dict(collections.Counter(x["function"] for x in item["complete_return_trace"]))==item["calls"],ident+" every call returned")
                else:
                    require(item["kind"]=="complete_population" and footer is None,ident+" unique footer");footer=item
                line_count+=1
        require(footer is not None,ident+" footer present")
        require(rows==r["rows"]==footer["rows"]==footer["expected_population"],ident+" whole population")
        require(footer["mismatch_rows"]==0 and footer["all_numeric_rows_equal"] is True,ident+" full equality")
        require(steps==r["source_steps"]==footer["steps"]==group["steps"],ident+" cumulative original steps")
        require(dict(calls)==r["full_hia_calls"]==footer["calls"],ident+" cumulative original calls")
        require(sorted([f,b,n] for (f,b),n in blocks.items())==r["full_hia_blocks"],ident+" cumulative original blocks")
        require(invocations==group["actual_HIA_top_level_invocations"],ident+" all invocations")
        decoded_pin=dict(bytes=byte_count,lines=line_count,sha256=digest.hexdigest())
        require(decoded_pin==r["decoded_proof"]==group["decoded"] and line_count==rows+2,ident+" complete decoded SHA and EOF")
        for k,v in dict(rows=rows,top_level_HIA_invocations=invocations,source_steps=steps,decoded_bytes=byte_count,decoded_lines=line_count,zip_bytes=len(archive),gzip_bytes=len(proof)).items(): totals[k]+=v
        cohorts.append(dict(id=ident,rows=rows,top_level_HIA_invocations=invocations,source_steps=steps,decoded=decoded_pin,original_CPU_seconds=r["cpu_seconds"],original_wall_seconds=r["elapsed_seconds"],report=content(rraw),terminal=content(traw),complete_ZIP=content(archive),complete_proof=content(proof)))
    require((totals["rows"],totals["top_level_HIA_invocations"],totals["source_steps"],totals["decoded_bytes"])==(243614,636830,29469866,414519169),"whole matrix totals")
    require(totals["zip_bytes"]==all28["whole_capsule_bytes"] and totals["gzip_bytes"]==all28["gzip_proof_bytes"],"all archive totals")
    for rel,v in versions.items():
        b,now=stable(root/rel);require(v==now and b==raws[rel],"final whole input recheck "+rel)
    b,v=stable(Path(a.expected));require(b==eraw and v==ev,"manifest unchanged")
    elapsed=time.monotonic()-start;cpu_used=time.process_time()-cpu
    require(cpu_used<=30 and elapsed<=60,"independent audit actual limits")
    report=dict(schema="heptatorch.root.all28-complete-record-stream-review.v1",status="PASS_COMPLETE_RECORDED_NUMERICAL_PROOF_READBACK_ONLY",assertions=checks,whole_Git_payload_files=204,whole_payload_bytes=sum(x["bytes"] for x in expected),manifest=content(eraw),totals=totals,cohorts=cohorts,elapsed_seconds=elapsed,cpu_seconds=cpu_used,observed_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.getpriority(os.PRIO_PROCESS,0),maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,independent_every_row_bit_comparison=True,complete_gzip_and_ZIP_CRC_EOF=True,all_inputs_unchanged=True,new_HIA_execution=False,new_Torch_execution=False,new_native_execution=False,Owner_qualification=False,whole_runtime_qualification=False,all32_or64_bit_domains_proven=False,original_per_cohort_step_budget=20000000,original_steps_not_reset_per_case=True)
    out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    signal.alarm(0)
    print(json.dumps(dict(status=report["status"],assertions=checks,totals=totals,elapsed_seconds=elapsed,cpu_seconds=cpu_used,report=content(out.read_bytes()))))
if __name__=="__main__": main()
