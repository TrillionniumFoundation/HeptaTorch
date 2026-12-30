"""Recover and verify every original byte, with exact integer metadata."""
import argparse,base64,hashlib,json,re,zlib
from pathlib import Path
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unpack(item):
 t=item['data_base64'];p=base64.b64decode(t,validate=True)
 need(base64.b64encode(p).decode('ascii')==t and pin(p)==item['compressed'],'canonical whole packed bytes')
 need(item['compression']=='zlib-single-stream','one known compression')
 n=item['source']['bytes'];need(type(n)is int and 0<=n<=8<<20,'bounded raw extent')
 z=zlib.decompressobj();b=z.decompress(p,n+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail,'single complete stream exact EOF')
 need(pin(b)=={k:item['source'][k]for k in('bytes','sha256')},'all original bytes')
 need(item['version_before']==item['version_after']and len(item['version_before'])==9 and all(type(v)is int for v in item['version_before']),'exact unchanged physical integer version')
 b.decode('ascii');json.loads(b);return b
def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--request',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 raw=Path(a.request).read_bytes();q=json.loads(raw);v=json.loads(Path(a.archive).read_bytes())
 need(v['schema']=='r54.completed-probe-reports.transfer.archive.v1'and v['request']==pin(raw),'whole original request')
 need([x['source']for x in v['files']]==q['files'],'entire original ordered population')
 need(len({(x['source']['role'],x['source']['name'])for x in v['files']})==len(v['files']),'unique names')
 outputs=[]
 for item in v['files']:
  e=item['source'];need(re.fullmatch('[a-z0-9_-]+',e['role'])and re.fullmatch('[A-Z_]+\\.json',e['name']),'safe local artifact name')
  outputs.append((e,unpack(item)))
 out=Path(a.output);need(not out.exists(),'create-only local outputs');out.mkdir(parents=True)
 for e,b in outputs:
  dest=out/e['role']/e['name'];dest.parent.mkdir(exist_ok=True)
  with dest.open('xb')as f:f.write(b)
  need(dest.read_bytes()==b,'entire local output reread')
 report=dict(status='PASS_WHOLE_ORIGINAL_REPORTS',files=len(outputs),bytes=sum(len(b)for e,b in outputs),single_stream_and_exact_EOF=True,complete_manifest_equal=True,versions_parsed_as_exact_integers=True,native_qualification=None)
 (out/'ROOT_VERIFICATION.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
