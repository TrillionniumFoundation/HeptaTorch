import base64,hashlib,json,lzma
from pathlib import Path
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"type54-static"/"prepared-route"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pairs(items):
 out={}
 for k,v in items:need(k not in out,"duplicate wrapper key");out[k]=v
 return out
def enc(obj):return(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def extract():
 names=["NATIVE_ASSETS.utf8.part%03d"%i for i in range(9)]+["SUPPLEMENTAL.utf8.part%03d"%i for i in range(9)]+["INSTALL.py"]
 files=[];wrappers=[]
 for name in names:
  path=PRIOR/(name if name=="INSTALL.py"else name+".json");original=path.read_bytes()
  if name=="INSTALL.py":text=original.decode("utf-8","strict")
  else:
   wrapper=json.loads(original.decode("utf-8","strict"),object_pairs_hook=pairs)
   need(type(wrapper)is dict and set(wrapper)=={"whole_utf8"}and type(wrapper["whole_utf8"])is str,"exact raw-part wrapper");text=wrapper["whole_utf8"]
  raw=text.encode("utf-8","strict");files.append(dict(name=name,**pin(raw),text=text))
  wrappers.append(dict(local_path=str(path),wrapper=pin(original),extracted_name=name,original_raw_part=pin(raw)))
 need(len(files)==19 and sum(x["bytes"]for x in files)==8383512,"complete nineteen original inputs")
 return files,wrappers
def main():
 files,wrappers=extract();value=dict(schema="r54.c8fd.puretype-exact-installation-inputs.v1",files=files);raw=enc(value)
 need(pin(raw)==dict(bytes=10886549,sha256="0bbbdc7c72ed8071901e082f61914f524fc0fc9a55dbcd7ee8efdc668086fb98"),"independent complete manifest equals root")
 compressed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6)
 need(pin(compressed)==dict(bytes=368988,sha256="f4f89d5911d54365969b00b487a6081bbf09b4bda544cc2ac279498191e8b5a6"),"independent XZ equals root")
 encoded=base64.b64encode(compressed);need(len(encoded)==491984 and base64.b64decode(encoded,validate=True)==compressed,"complete canonical base64")
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=67108864);whole=decoder.decompress(compressed,max_length=len(raw)+1)
 need(whole==raw and decoder.eof and decoder.unused_data==b"","complete no-trailing XZ reconstruction")
 rebuilt=json.loads(whole,object_pairs_hook=pairs);need(rebuilt==value and enc(rebuilt)==raw,"complete manifest and text roundtrip")
 docs={}
 for prefix,n,sha in[("NATIVE_ASSETS",4061222,"0a4294b9df0807839eb87c068b0724ed1108a88f828f8a4d1d61efc17abf2317"),("SUPPLEMENTAL",4270011,"7f09f8b3f54565914555de6f1603338f89174419e9a5816d6280be2b404f8d0b")]:
  parts=[x for x in files if x["name"].startswith(prefix+".utf8.part")];joined=b"".join(x["text"].encode("utf-8")for x in parts)
  need(len(parts)==9 and pin(joined)==dict(bytes=n,sha256=sha),"whole original nine-part document");json.loads(joined.decode("utf-8","strict"),object_pairs_hook=pairs)
  docs[prefix]=dict(**pin(joined),parts=[x["name"]for x in parts])
 (HERE/"PAYLOAD.base64").write_bytes(encoded)
 report=dict(schema="r54.c8fd.puretype-preloader-independent-payload-check.v1",status="PASS_FULL_ORIGINAL_PAYLOAD_RECONSTRUCTION_ONLY",source_ledger="e4d3a9e5ea7b468156097a582abae3ba331a4112",file_count=19,total_original_file_bytes=8383512,files=[{k:x[k]for k in("name","bytes","sha256")}for x in files],original_local_wrappers=wrappers,decoded=pin(raw),compressed=pin(compressed),base64=pin(encoded),original_documents=docs,exact_full_roundtrip=True,XZ_eof=True,XZ_unused_bytes=0,no_raw_manifest_written_to_disk=True,H_process_executed=False,INSTALL_executed=False,contract_root_created=False,native_executed=False)
 (HERE/"PAYLOAD_CHECK.json").write_bytes(enc(report));print(json.dumps({k:report[k]for k in("status","file_count","total_original_file_bytes","decoded","compressed","base64")},sort_keys=True))
if __name__=="__main__":main()
