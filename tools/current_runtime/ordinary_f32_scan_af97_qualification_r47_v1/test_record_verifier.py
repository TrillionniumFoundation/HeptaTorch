#!/usr/bin/env python3
"""Reject omissions and corruption without running native code."""
import argparse,base64,copy,hashlib,importlib.util,json,lzma,pathlib,sys
sys.dont_write_bytecode=True
p=argparse.ArgumentParser();p.add_argument("--output",required=True,type=pathlib.Path);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location("record_verifier",root/"verify_records.py");v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
_,_,streams,q=v.package(root);index=json.loads(b"".join(v.xz_stream(root,streams["original_files_index"])))
v.validate_index(index,streams,q);a.output.mkdir(parents=True,exist_ok=False);results=[]
def rejected(name,call):
 try:call()
 except (ValueError,EOFError,lzma.LZMAError,FileNotFoundError) as e:results.append({"case":name,"rejected":True,"error":type(e).__name__,"message":str(e)});return
 raise AssertionError("accepted invalid fixture: "+name)
bad=dict(index);bad["files"]=index["files"][:-1];rejected("omitted_original_file",lambda:v.validate_index(bad,streams,q))
bad=dict(index);bad["files"]=list(index["files"]);bad["files"][1]=bad["files"][0];rejected("duplicate_original_path",lambda:v.validate_index(bad,streams,q))
bad=dict(index);bad["files"]=list(index["files"]);bad["files"][0]=dict(bad["files"][0]);bad["files"][0]["sha256"]="0"*64;rejected("wrong_alias_identity",lambda:v.validate_index(bad,streams,q))
bad=dict(index);bad["objects"]=index["objects"][:-1];rejected("omitted_object",lambda:v.validate_index(bad,streams,q))
bad=dict(index);bad["files"]=list(index["files"]);bad["files"][0]=dict(bad["files"][0]);bad["files"][0]["original_path"]="/home/qq/../outside";rejected("unsafe_original_path",lambda:v.validate_index(bad,streams,q))
good=b"exact bytes";fp=a.output/"fixture.txt";fp.write_bytes(good[:-1]+b"X");rejected("changed_file_byte",lambda:v.checked(fp,v.identity(good)))
rejected("missing_file",lambda:v.checked(a.output/"missing",v.identity(good)))
rejected("truncated_object_record",lambda:v.Reader([b"short"]).take(48))
raw=lzma.compress(good);b64=base64.b64encode(raw[:-1]);part=a.output/"truncated.xz.b64";part.write_bytes(b64)
desc={"encoding":"base64-consecutive-chunks-of-one-xz-stream","parts":[{"path":part.name,**v.identity(b64),"decoded_bytes":len(raw)-1,"decoded_sha256":hashlib.sha256(raw[:-1]).hexdigest()}],"compressed":v.identity(raw[:-1]),"uncompressed":v.identity(good)}
rejected("truncated_xz_stream",lambda:list(v.xz_stream(a.output,desc)))
report={"status":"PASS_RECORD_VERIFIER_REJECTIONS","positive_index_checked":True,"rejections":results,"native_executed":False}
data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(a.output/"REPORT.json").write_bytes(data)
print(json.dumps({"status":report["status"],"rejections":len(results),"report":{"path":str(a.output/"REPORT.json"),**v.identity(data)}},sort_keys=True),flush=True)
