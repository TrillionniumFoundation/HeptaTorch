"""Hoist only stable reads across no-write descriptor scans in actual HIA."""
from pathlib import Path
import gzip,hashlib,json,re,time

ROOT=Path(__file__).resolve().parent
CANON=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110')
OUT=Path('/dev/shm/heptatorch-view-sync-read-cache-source-v1')
RUNTIME_PIN=dict(bytes=15697409,sha256='38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6')
BODY_PIN=dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c')
NAME='to_view_sync_requires'
PROVIDER='scan3920v1_25'
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    need(p.read_bytes()==b,'complete prepared file '+name);return dict(name=name,**pin(b))
def candidate(old):
    split=b'block b6(v30:mutbuf,v31:u64,v32:u64)\n'
    need(old.count(split)==1,'one original view-mutation suffix')
    tail=split+old.split(split)[1]
    head='''fn to_view_sync_requires(v0:mutbuf) -> (u64) effects(read,write,trap) entry(b0)
block b0(v0:mutbuf)
  v1:u64 = const() {"value":1}
  jump b1(v0,v1)
block b1(v2:mutbuf,v3:u64)
  v4:u64 = const() {"value":8}
  v5:u64 = call(v2,v4) {"function":"r43_local_getw_scan3920v1_25"}
  v6:bool = compare.lt(v3,v5)
  branch v6 b2(v2,v3,v5) b3()
block b2(v7:mutbuf,v8:u64,scan_limit:u64)
  v11:u64 = call(v7,v8) {"function":"dptr"}
  jump scan_active(v7,v8,v11,scan_limit)
block scan_active(sa_s:mutbuf,sa_i:u64,sa_pointer:u64,sa_limit:u64)
  sa_active_offset:u64 = const() {"value":304}
  sa_active_at:u64 = int.add.wrap(sa_pointer,sa_active_offset)
  sa_active:u64 = call(sa_s,sa_active_at) {"function":"r43_local_getw_scan3920v1_25"}
  sa_zero:u64 = const() {"value":0}
  sa_live:bool = compare.ne(sa_active,sa_zero)
  branch sa_live b4(sa_s,sa_i,sa_pointer,sa_limit) scan_advance(sa_s,sa_i,sa_pointer,sa_limit)
block b3()
  v101:u64 = const() {"value":1}
  ret(v101)
block b4(v17:mutbuf,v18:u64,v19:u64,sv_limit:u64)
  v25:u64 = const() {"value":664}
  v26:u64 = int.add.wrap(v19,v25)
  v27:u64 = call(v17,v26) {"function":"r43_local_getw_scan3920v1_25"}
  v28:u64 = const() {"value":0}
  v29:bool = compare.ne(v27,v28)
  branch v29 b6(v17,v18,v19) scan_advance(v17,v18,v19,sv_limit)
block scan_advance(sn_s:mutbuf,sn_i:u64,sn_pointer:u64,sn_limit:u64)
  sn_one:u64 = const() {"value":1}
  sn_next:u64 = int.add.wrap(sn_i,sn_one)
  sn_more:bool = compare.lt(sn_next,sn_limit)
  branch sn_more scan_page(sn_s,sn_next,sn_pointer,sn_limit) b3()
block scan_page(sp_s:mutbuf,sp_i:u64,sp_previous_pointer:u64,sp_limit:u64)
  sp_mask:u64 = const() {"value":255}
  sp_slot:u64 = bit.and(sp_i,sp_mask)
  sp_zero:u64 = const() {"value":0}
  sp_boundary:bool = compare.eq(sp_slot,sp_zero)
  sp_stride:u64 = const() {"value":672}
  sp_pointer:u64 = int.add.wrap(sp_previous_pointer,sp_stride)
  branch sp_boundary b1(sp_s,sp_i) scan_active(sp_s,sp_i,sp_pointer,sp_limit)
'''.encode()
    return head+tail
def main():
    need(not OUT.exists(),'fresh candidate source directory');OUT.mkdir();start=time.monotonic()
    source=CANON/'source82/tools/current_runtime/source';raw=(source/'runtime.hepta').read_bytes();need(pin(raw)==RUNTIME_PIN,'whole canonical aggregate')
    defs={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\nblock [\s\S]*?^end\n',raw,re.M)}
    need(len(defs)==4470 and pin(defs[NAME])==BODY_PIN,'all canonical complete bodies and selected function')
    old=defs[NAME];new=candidate(old);unit_path='units/'+PROVIDER+'.hepta';unit=(source/unit_path).read_bytes();need(unit.count(old)==1 and raw.count(old)==1,'unique full provider and aggregate definitions')
    nr=raw.replace(old,new);nu=unit.replace(old,new);mr=(source/'manifest.json').read_bytes();m=json.loads(mr)
    builder=(source.parent/'build.py').read_bytes();B={'__name__':'frozen_view_sync_builder','__file__':str(source.parent/'build.py')};exec(compile(builder,B['__file__'],'exec'),B)
    parsed=B['parse_source'](nr);prior=B['parse_source'](raw)
    need(parsed['signatures']==prior['signatures'] and parsed['calls']==prior['calls'],'every original ABI/effect/call target retained')
    need([n for n in prior['definitions']if prior['definitions'][n]!=parsed['definitions'][n]]==[NAME],'only one actual HIA function changed')
    m['name']='heptatorch-current110-view-sync-read-cache-independent-v1';m['runtime'].update({k:parsed[k]for k in('functions','blocks','instructions')});m['runtime']['sha256']=pin(nr)['sha256']
    for r in m['units']:
        if r['name']==PROVIDER:r['sha256']=pin(nu)['sha256']
    nm=enc(m);over={'runtime.hepta':nr,unit_path:nu,'manifest.json':nm};reads=[]
    def bind(p,expected):
        name=p.relative_to(source).as_posix();b=over.get(name)
        if b is None:b=p.read_bytes()
        need(pin(b)['sha256']==expected,'whole source binding '+name);reads.append(dict(logical=name,**pin(b)));return b
    _,units,summary=B['check_sources'](m,source,bind);need(len(units)==64,'complete64 units')
    files=[];inverse=[]
    for name,before,after in [('runtime.hepta',raw,nr),(unit_path,unit,nu),('manifest.json',mr,nm)]:
        files.append(put('candidate/'+name,after));inverse.append(dict(name=name,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode())))
    full=enc(dict(schema='heptatorch.view-sync-read-cache.whole-three-file-inverses.v1',files=inverse));packed=gzip.compress(full,compresslevel=6,mtime=0);need(gzip.decompress(packed)==full,'complete three-file inverse')
    files.append(put('COMPLETE_THREE_FILE_INVERSES.json.gz',packed))
    relation=dict(schema='heptatorch.view-sync-read-cache.complete-function-inverse.v1',function=NAME,provider=PROVIDER,before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(new),whole_utf8=new.decode()),
                  original_complete_view_suffix_unchanged=True,read_only_scan_callees=['r43_local_getw_scan3920v1_25','getw','dptr','object_address','so_uget','so_data_base'],
                  invalidation='Every active view enters the complete original suffix. Its next iteration enters original b1, discarding all cached values. Every new page also enters original b1.',
                  source_invariant='Between cached iterations no HIA write is reachable. Repeated original next_node and same-page table reads have already succeeded, cannot change, and cannot newly trap. Logical pointer addition is the same modular u64 formula until the next page boundary.',
                  new_private_owner_state=False,new_allocation=False,new_runtime_helpers=False)
    rb=enc(relation);files.append(put('COMPLETE_FUNCTION_INVERSE.json',rb));(ROOT/'COMPLETE_FUNCTION_INVERSE.json').write_bytes(rb)
    members=[]
    for family in ('source82','client14','canonical-client14'):
        for f in sorted(p for p in(CANON/family).rglob('*')if p.is_file()):
            logical=f.relative_to(CANON).as_posix();before=f.read_bytes();prefix='source82/tools/current_runtime/source/';after=over.get(logical.removeprefix(prefix),before)if logical.startswith(prefix)else before
            members.append(dict(logical=logical,before=pin(before),after=pin(after),unchanged=before==after))
    need(len(members)==110 and sum(not x['unchanged']for x in members)==3,'exact full110 physical relation')
    files.append(put('COMPLETE110_SOURCE_RELATION.json',enc(dict(files=members,changed=3,unchanged=107))))
    closure=set();queue=[NAME]
    while queue:
        n=queue.pop()
        if n in closure:continue
        closure.add(n);queue.extend(x.decode()for x in re.findall(rb'"function":"([^"]+)"',defs[n]))
    files.append(put('COMPLETE_ORIGINAL_CLOSURE.hepta',b''.join(defs[n]for n in sorted(closure))))
    report=dict(schema='heptatorch.view-sync-read-cache.actual-source-preparation.v1',status='PASS_COMPLETE_SOURCE_STRUCTURE_ONLY',before=pin(old),after=pin(new),function=NAME,provider=PROVIDER,
                changed_functions=[NAME],all4470_ABI_and_call_targets_unchanged=True,closure_functions=len(closure),source_summary=summary,original14_limits=B['LIMITS'],
                complete_source_reads=reads,whole_inverse=dict(compressed=pin(packed),decoded=pin(full)),files=files,elapsed_seconds=time.monotonic()-start,native_executed=False,original3043_qualification=None)
    report_raw=enc(report);put('REPORT.json',report_raw);(ROOT/'SOURCE_REPORT.json').write_bytes(report_raw)
    print(json.dumps(dict(status=report['status'],body=pin(new),source_summary=summary,whole_inverse=report['whole_inverse']),sort_keys=True))
if __name__=='__main__':main()
