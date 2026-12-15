"""Configure one explicit complete-archive reader against an actually created fixed Range process; this command does not execute that reader."""
import argparse,hashlib,json,re,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary exact input");b=p.read_bytes();z=p.lstat();fields=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns);need(fields(a)==fields(z),"whole stable input");return b
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated source preparation")
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--scope",choices=("bf16copy280","half264-12"),required=True);ap.add_argument("--commit",required=True);ap.add_argument("--range-job",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(re.fullmatch("[0-9a-f]{40}",a.commit)and re.fullmatch("1[0-9a-f]+-[0-9a-f]+-[0-9a-f]+",a.range_job),"exact complete existing remote commit and durable job")
 root=Path(__file__).resolve().parent;ad=json.loads(read(root/"source-admission.json"));fixtures={x["scope"]:x for x in ad["fixtures"]};f=fixtures[a.scope];template=read(root/("unexecuted-syntax-fixture-"+a.scope+".py"));need(dict(bytes=len(template),sha256=sha(template))==f["fixture_source"],"entire source-only syntax fixture")
 upstream=read(root/"complete-upstream-index-reader-v2.py");need(sha(upstream)=="999b35657bdaaa38cdf26c22a7f3421dfc1431eaceffcfba2d030654e2ffa5d1","whole fixed complete-census upstream")
 s=template.decode();edits=[dict(before='COMMIT="0000000000000000000000000000000000000000"',after='COMMIT="'+a.commit+'"'),dict(before='"1abcdef-abc-def"',after='"'+a.range_job+'"')]
 for e in edits:need(s.count(e["before"])==1,"unique explicit runtime identity");s=s.replace(e["before"],e["after"])
 inverse=s
 for e in reversed(edits):need(inverse.count(e["after"])==1,"unique inverse runtime identity");inverse=inverse.replace(e["after"],e["before"])
 need(inverse.encode()==template,"entire fixture inverse")
 for e in reversed(f["edits"]):need(inverse.count(e["after"])==e["count"],"entire original scope inverse");inverse=inverse.replace(e["after"],e["before"])
 need(inverse.encode()==upstream,"whole complete request/body/member reader inverse")
 cfg=f["config"];reader=Path("/home/qian-qi/heptatorch-1b03-exact-http-range-readback-v2/http_ranges.py");need(sha(read(reader))=="8d5294ceb128dc4c80eadf718c73f8c63f057c09feec8374608fa7aaea12ce7b","fixed actual range producer")
 manifest=Path("/home/qian-qi/heptatorch-1b03-"+a.scope+"-publication-v1/all-files-manifest.json");need(sha(read(manifest))==cfg["manifestSha"],"whole original explicit scope manifest")
 ranges=Path("/home/qian-qi/heptatorch-1b03-"+a.scope+"-all"+str(cfg["count"])+"-full-range-v1")
 expected=["-I","-S","-B",str(reader),"--manifest",str(manifest),"--expected-manifest-sha256",cfg["manifestSha"],"--expected-count",str(cfg["count"]),"--expected-source-sha256","8d5294ceb128dc4c80eadf718c73f8c63f057c09feec8374608fa7aaea12ce7b","--commit",a.commit,"--prefix","evidence/common2019-"+a.scope+"-complete","--output",str(ranges),"--workers","1"]
 request_raw=read(Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")/a.range_job/"request.json");request=json.loads(request_raw)
 need(request["job_id"]==a.range_job and request["executable"]=="/usr/bin/python3.12"and request["args"]==expected,"actual uniquely created Range process has every exact original CLI input")
 need(a.output.absolute()==Path("/home/qian-qi/heptatorch-1b03-"+a.scope+"-final-remote-reader-source-v2"),"independent explicit final-reader source output")
 compile(s,"actual-bound-whole-member-reader","exec");a.output.mkdir(exist_ok=False);(a.output/"reader.py").write_text(s);(a.output/"actual-range-request.json").write_bytes(request_raw);(a.output/"upstream-source.py").write_bytes(upstream);(a.output/"unexecuted-syntax-fixture.py").write_bytes(template)
 report=dict(status="PASS_SOURCE_ONLY_EXACT_EXISTING_RANGE_PROCESS_BOUND",scope=a.scope,commit=a.commit,range_job=a.range_job,source=dict(bytes=len(s.encode()),sha256=sha(s.encode())),scope_config=cfg,range_request=dict(bytes=len(request_raw),sha256=sha(request_raw)),runtime_identity_edits=edits,scope_edits=f["edits"],whole_fixed_upstream_source_inverse=True,actual_range_terminal_result_not_asserted=True,final_reader_executed=False,native_executed=False,Torch_executed=False)
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps({k:report[k]for k in("status","scope","commit","range_job","source","final_reader_executed")},sort_keys=True),flush=True)
if __name__=="__main__":main()
