#!/usr/bin/env python3
import ast,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/precision/rmsprop-public-f32-v1/reconnected-prepared-v1")
PINS={"REFERENCE_COMMON.py":{"bytes":4733,"sha256":"94d474a33333ff2edf207ad90462a18f2069183012187343a1a8d7dc595e2682","git_blob_sha":"9e6d72ba39e858ee2e2094f43f047c0022545a88"},"REFERENCE_COMMON_FAST.v1.py":{"bytes":7030,"sha256":"c9d28acd47f3863e3aeeda9b32d784da008bad08c90d9ad83d0c47e8b4e193d6","git_blob_sha":"25cdf2ad8e78fb8a256980b08adc850889da6460"},"AUDIT_EXISTING_FIXED_SITE.v2.py":{"bytes":4113,"sha256":"cc70f58c7028093e651b7ac7d72da6868fcc63b8645619efbad7a01740ed61c7","git_blob_sha":"b0696b4e8f070ca2b405f75d8cf0aea1f6d3661f"},"CHECK_TORCH_RMSPROP20_EXISTING_SITE.v2.py":{"bytes":10281,"sha256":"7e29215949f7e7ce7e055224df383f190d2b2f605c3a6691dd8496aad1e1e083","git_blob_sha":"ddc594450d003c2eb2a4d751a34863705a8febd2"}}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 out=ROOT/"inventory-fixture-v1";out.mkdir()
 start=time.monotonic();cpu=time.process_time();mods={}
 for n,pin in PINS.items():
  raw=(ROOT/"controls"/n).read_bytes();assert len(raw)==pin["bytes"] and hashlib.sha256(raw).hexdigest()==pin["sha256"]
  ast.parse(raw);compile(raw,n,"exec")
  if n.startswith("REFERENCE_COMMON"):
   spec=importlib.util.spec_from_file_location(n,ROOT/"controls"/n);m=importlib.util.module_from_spec(spec);exec(compile(raw,n,"exec"),m.__dict__);mods[n]=m
 fixture=out/"site";(fixture/"pkg/a/b").mkdir(parents=True);(fixture/"emptydir").mkdir()
 data={"empty":b"","pkg/a/b/body":bytes(range(256))*8192+b"EOF","pkg/a/utf8.py":"# 正常文件\n".encode(),"record.csv":b"a,b,c\r\n"}
 for rel,b in data.items():(fixture/rel).write_bytes(b)
 original=mods["REFERENCE_COMMON.py"].inventory(fixture)
 optimized=mods["REFERENCE_COMMON_FAST.v1.py"].inventory(fixture)
 assert original==optimized and len(original)==4
 assert mods["REFERENCE_COMMON_FAST.v1.py"].check_same_physical(fixture,optimized)==original
 report={"status":"PASS_WHOLE_LEGAL_FILES_OLD_NEW_INVENTORY_EQUAL","files":4,"full_bytes":sum(len(b) for b in data.values()),"all_nested_physical_fields_equal":True,"same_final_reread":True,"all_four_full_controls_AST":True,"source":PINS,"Torch_executed":False,"native_executed":False,"site15400_executed":False,"CPU":time.process_time()-cpu,"wall":time.monotonic()-start}
 (out/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report))
if __name__=="__main__":main()
