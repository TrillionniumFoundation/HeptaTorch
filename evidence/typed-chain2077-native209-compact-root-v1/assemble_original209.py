#!/usr/bin/env python3
"""Assemble immutable original209 inputs. No product, network, Torch or child process."""
from pathlib import Path
import argparse,base64,hashlib,json,os,stat,sys

def need(value,label):
    if not value:raise AssertionError(label)
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def ordinary(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'ordinary immutable local transport input')
    with path.open('rb')as f:
        b=os.fstat(f.fileno());raw=f.read();c=os.fstat(f.fileno())
    d=path.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(sig(a)==sig(b)==sig(c)==sig(d),'input physical identity unchanged');return raw
INPUTS=json.loads("{\"original-api.json\":{\"bytes\":132247,\"sha256\":\"1ef36f630c240e076584dd0621a40642d79cfe47cf28c2e26180b6a1a65bb90c\",\"git_blob_sha1\":\"eb5043f4e27e00d96f5adfa050a50463b85f80f0\"},\"original-log.txt\":{\"bytes\":169823,\"sha256\":\"6756ff520c6ceb61e3e430381210f7d9c513237dc26c21ba06f8cb929da29e63\",\"git_blob_sha1\":\"842d8d6097df2cb26489df700c7a23a3f825816e\"},\"original-artifacts-sdk.json\":{\"bytes\":2236,\"sha256\":\"bfc1cb0fce404e6269eb5b07390ba8fc0c16a4a9ddf3982aab5048e97845c1d4\",\"git_blob_sha1\":\"5e6e94d26bd3a404083d2f0161546d1358ce09ac\"},\"original-compact.zip.base64.part0\":{\"bytes\":2000000,\"sha256\":\"061c0c6e8b020e4d47722a676b7b9af82a7b21e3a0cdf56bf770707bf424d7a3\",\"git_blob_sha1\":\"99617149fbb3c85e0ae5cd0813f40f47d468c01b\"},\"original-compact.zip.base64.part1\":{\"bytes\":1920316,\"sha256\":\"4746515a7add467d27179b7940896127a8cf0da1f0f8d3f908c0ddfc65bf5230\",\"git_blob_sha1\":\"28b8c2e8e516861a19cb60f998440aa783bcf32b\"},\"verify_complete209.py\":{\"bytes\":38013,\"sha256\":\"80b08071488f4d5a3f1f2f860f96940b5887565a3cc9222d85bc81ea64746cd6\",\"git_blob_sha1\":\"225064a7d50fd48d75aba5828b294385e8666e80\"},\"expected-verification.json\":{\"bytes\":119745,\"sha256\":\"bba48e3bb02bc81a7b76e0b470c2617085326f1394f055dabc7315891ca5c68b\",\"git_blob_sha1\":\"01ed72ac4b5b54dde21b3bdad39830757a94586c\"}}")
ZIP_PIN=json.loads("{\"bytes\":2940236,\"sha256\":\"9836b3c0307bb83d6671f5b9836d399a1aeca40ea8f0cbae72dba1fb1441d5c1\",\"git_blob_sha1\":\"dc219e5226ab9f8f004013b6739f8e2423c7e8cf\"}")
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated unchanged assertions')
    need(not a.output.exists(),'fresh assembly directory')
    data={}
    for name,wanted in INPUTS.items():
        raw=ordinary(a.inputs/name);need(identity(raw)==wanted,('whole actual Git input',name));data[name]=raw
    encoded=data['original-compact.zip.base64.part0']+data['original-compact.zip.base64.part1']
    raw=base64.b64decode(encoded,validate=True);need(identity(raw)==ZIP_PIN,'whole original ZIP exact bytes')
    data['original-compact.zip']=raw
    a.output.mkdir(parents=True,mode=0o700)
    for name,body in data.items():
        with(a.output/name).open('xb')as f:f.write(body)
        os.chmod(a.output/name,0o600);need(ordinary(a.output/name)==body,'full assembled body reread')
    print(json.dumps(dict(status='PASS_EXACT_ORIGINAL_INPUT_ASSEMBLY',input_files=len(INPUTS),
        outputs={name:identity(body)for name,body in data.items()},product_executed=False),sort_keys=True))
if __name__=='__main__':main()
