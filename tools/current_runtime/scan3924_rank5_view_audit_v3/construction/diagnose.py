"""Isolated raw-packet diagnosis of the rank-five view audit; never a cold-build gate."""
from pathlib import Path
import hashlib,json,re,struct,subprocess,time
ROOT=Path(__file__).resolve().parent
BASE=Path('/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2/paired-native-v2/native-first')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def run(tool,payload,out,seconds=120):
 start=time.monotonic();p=subprocess.run([str(tool)],input=payload,capture_output=True,timeout=seconds)
 out.write_bytes(p.stdout);out.with_name(out.name+'.stderr').write_bytes(p.stderr)
 row=dict(tool=str(tool),input=pin(payload),stdout=pin(p.stdout),stderr=pin(p.stderr),exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,timeout_seconds=seconds)
 save(out.with_name(out.name+'.process.json'),row);assert p.returncode==0 and not p.stderr,row;return p.stdout
def frames(b):
 out=[];at=0
 while at<len(b):
  magic,n=struct.unpack_from('<8sQ',b,at);assert magic==b'HTOWNS01' and at+16+n<=len(b)
  out.append(b[at:at+16+n]);at+=16+n
 assert at==len(b);return out
def main():
 out=ROOT/'one-unit-diagnostic-v1';out.mkdir(exist_ok=False)
 before='''block f64_leaf_view_flags(lv_s:mutbuf,lv_node:u64,lv_pointer:u64,lv_flags:u64,lv_base_pointer:u64)
  lv_valid:u64 = call(lv_s,lv_node) {"function":"f64leafview_valid_v1"}
  lv_one:u64 = const() {"value":1}
  lv_refused:bool = compare.ne(lv_valid,lv_one)
  jump b31(lv_s,lv_node,lv_pointer,lv_flags,lv_base_pointer,lv_refused)
'''
 after='''block f64_leaf_view_flags(lv_s:mutbuf,lv_node:u64,lv_pointer:u64,lv_flags:u64,lv_base_pointer:u64)
  lv_scan_valid:u64 = call(lv_s,lv_node) {"function":"scanad3845_view_state"}
  lv_scan_one:u64 = const() {"value":1}
  lv_scan_ok:bool = compare.eq(lv_scan_valid,lv_scan_one)
  branch lv_scan_ok f64_leaf_view_checked(lv_s,lv_node,lv_pointer,lv_flags,lv_base_pointer) f64_leaf_view_legacy(lv_s,lv_node,lv_pointer,lv_flags,lv_base_pointer)
block f64_leaf_view_checked(lvc_s:mutbuf,lvc_node:u64,lvc_pointer:u64,lvc_flags:u64,lvc_base_pointer:u64)
  lvc_zero:u64 = const() {"value":0}
  lvc_refused:bool = compare.ne(lvc_zero,lvc_zero)
  jump b31(lvc_s,lvc_node,lvc_pointer,lvc_flags,lvc_base_pointer,lvc_refused)
block f64_leaf_view_legacy(lvl_s:mutbuf,lvl_node:u64,lvl_pointer:u64,lvl_flags:u64,lvl_base_pointer:u64)
  lv_valid:u64 = call(lvl_s,lvl_node) {"function":"f64leafview_valid_v1"}
  lv_one:u64 = const() {"value":1}
  lv_refused:bool = compare.ne(lv_valid,lv_one)
  jump b31(lvl_s,lvl_node,lvl_pointer,lvl_flags,lvl_base_pointer,lv_refused)
'''
 raw=(BASE/'scan3920v1_03.hepta').read_bytes();s=raw.decode();assert s.count(before)==1
 s=s.replace(before,after,1);ext='fn scanad3845_view_state(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) external()\n'
 assert ext not in s
 first=re.search(r'^fn .* entry\(',s,re.M).start();s=s[:first]+ext+s[first:]
 inverse=s.replace(ext,'',1).replace(after,before,1);assert inverse.encode()==raw
 new=s.encode();(out/'scan3920v1_03.hepta').write_bytes(new)
 whole=Path('/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2/generated/aggregate.hepta').read_text();assert whole.count(before)==1
 source=whole.replace(before,after,1);(out/'candidate-aggregate.hepta').write_text(source)
 fn=re.compile(r'^fn (\w+)\(',re.M);m=list(fn.finditer(whole));n=list(fn.finditer(source));old={a[1]:whole[a.start():m[i+1].start() if i+1<len(m) else len(whole)]for i,a in enumerate(m)};newfs={a[1]:source[a.start():n[i+1].start() if i+1<len(n) else len(source)]for i,a in enumerate(n)}
 changed=[x for x in old if old[x]!=newfs[x]];assert set(old)==set(newfs) and changed==['to_view_audit']
 (out/'before.hepta').write_text(old['to_view_audit']);(out/'after.hepta').write_text(newfs['to_view_audit'])
 save(out/'inverse.json',dict(schema='heptatorch.scan3924.rank5-view-audit.body-inverse.v1',function='to_view_audit',before=pin(old['to_view_audit'].encode()),after=pin(newfs['to_view_audit'].encode()),edits=[dict(before=before,after=after)],whole_original_inverse=True,unchanged_all_other_3923_functions=True,source=pin(source.encode()),legacy_fallback_retained=True,earlier_and_later_audit_checks_unchanged=True))
 obj=run(BASE/'toolchain/stack-module-compiler',new,out/'scan3920v1_03.o')
 manifest=json.loads((BASE/'manifest.json').read_text());objects=[]
 for row in manifest['units']:
  name=Path(row['path']).stem;objects.append(obj if name=='scan3920v1_03' else (BASE/(name+'.o')).read_bytes())
 request=b'HIACGS01'+struct.pack('<3Q',len(objects),4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
 (out/'link.request.bin').write_bytes(request);image=run(BASE/'toolchain/stack-linker-session',request,out/'heptatorch');(out/'heptatorch').chmod(0o500)
 cases=[]
 for case in (204,216):
  original=ROOT/'originals'/('case-'+str(case));req=(original/'requests.frames.bin').read_bytes();historical=(original/'responses.frames.bin').read_bytes()
  baseline=run(BASE/'heptatorch',req,out/('case-'+str(case)+'-baseline.responses.frames.bin'))
  actual=run(out/'heptatorch',req,out/('case-'+str(case)+'-candidate.responses.frames.bin'))
  a,b,c=frames(historical),frames(baseline),frames(actual);assert a==b and len(a)==len(c)==94
  differences=[]
  for i,(x,y)in enumerate(zip(b,c),1):
   if x!=y:
    xm,xv,xcount,xstatus=struct.unpack_from('<8s3Q',x,16);ym,yv,ycount,ystatus=struct.unpack_from('<8s3Q',y,16)
    differences.append(dict(frame=i,before=pin(x),after=pin(y),before_status=xstatus,after_status=ystatus,before_records=xcount,after_records=ycount))
  cases.append(dict(case=case,frames=94,baseline_matches_all_original_H_response_bytes=True,differences=differences))
 report=dict(status='DIAGNOSTIC_ONLY',scope='One rebuilt unit plus 30 original objects. No qualification or cold-build claim.',source=pin(source.encode()),native=pin(image),objects_reused=True,all_other_functions_unchanged=True,cases=cases)
 save(out/'diagnostic.json',report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
