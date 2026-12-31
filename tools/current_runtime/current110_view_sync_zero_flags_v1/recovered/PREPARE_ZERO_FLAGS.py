"""Hoist only stable reads across no-write descriptor scans in actual HIA."""
from pathlib import Path
import collections,gzip,hashlib,json,re,time

ROOT=Path(__file__).resolve().parent
CANON=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110')
OUT=Path('/dev/shm/heptatorch-zero-flags-source-recovered-v2')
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
def ordered_zero_word(prefix,buffer,logical,result):
    lines=[f'  {prefix}_physical:u64 = call({buffer},{logical}) {{"function":"object_address"}}']
    previous=None
    for i in range(8):
        if i:
            lines.extend([f'  {prefix}_offset{i}:u64 = const() {{"value":{i}}}',f'  {prefix}_address{i}:u64 = int.add.wrap({prefix}_physical,{prefix}_offset{i})'])
            address=f'{prefix}_address{i}'
        else:address=f'{prefix}_physical'
        lines.extend([f'  {prefix}_index{i}:usize = int.cast({address}) {{"mode":"wrap"}}',f'  {prefix}_byte{i}:u8 = buffer.load({buffer},{prefix}_index{i})',f'  {prefix}_word{i}:u64 = int.cast({prefix}_byte{i}) {{"mode":"wrap"}}'])
        if i:
            dest=result if i==7 else f'{prefix}_fold{i}'
            lines.append(f'  {dest}:u64 = bit.or({previous},{prefix}_word{i})');previous=dest
        else:previous=f'{prefix}_word0'
    return ('\n'.join(lines)+'\n').encode()
def candidate(old):
    cache=(ROOT/'INPUT_VIEW_CACHE.hepta').read_bytes()
    need(pin(cache)==dict(bytes=3684,sha256='df0c9f4201d32fd4872eca15ed30f2f4399f62275f7b8b37c35c991b4352b80f'),'whole already modeled cache predecessor')
    new=cache
    for prefix,buffer,logical,result in [('za','sa_s','sa_active_at','sa_active'),('zv','v17','v26','v27')]:
        needle=f'  {result}:u64 = call({buffer},{logical}) {{"function":"r43_local_getw_scan3920v1_25"}}\n'.encode()
        need(new.count(needle)==1 and len(re.findall(rb'\b'+result.encode()+rb'\b',cache))==2,'one definition and one zero-test use only')
        need(prefix.encode()+b'_'not in cache,'fresh explicit SSA names');new=new.replace(needle,ordered_zero_word(prefix,buffer,logical,result))
    suffix=b'block b6(v30:mutbuf,v31:u64,v32:u64)\n'
    need(new[new.index(suffix):]==old[old.index(suffix):]==cache[cache.index(suffix):],'entire original mutation and refusal suffix')
    return new
def main():
    need(not OUT.exists(),'fresh candidate source directory');OUT.mkdir();start=time.monotonic()
    source=CANON/'source82/tools/current_runtime/source';raw=(source/'runtime.hepta').read_bytes();need(pin(raw)==RUNTIME_PIN,'whole canonical aggregate')
    defs={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\nblock [\s\S]*?^end\n',raw,re.M)}
    need(len(defs)==4470 and pin(defs[NAME])==BODY_PIN,'all canonical complete bodies and selected function')
    old=defs[NAME];new=candidate(old);unit_path='units/'+PROVIDER+'.hepta';unit=(source/unit_path).read_bytes();need(unit.count(old)==1 and raw.count(old)==1,'unique full provider and aggregate definitions')
    nr=raw.replace(old,new);nu=unit.replace(old,new);mr=(source/'manifest.json').read_bytes();m=json.loads(mr)
    builder=(source.parent/'build.py').read_bytes();B={'__name__':'frozen_view_sync_builder','__file__':str(source.parent/'build.py')};exec(compile(builder,B['__file__'],'exec'),B)
    parsed=B['parse_source'](nr);prior=B['parse_source'](raw)
    need(parsed['signatures']==prior['signatures'],'all4470 original signatures and effects retained')
    need(all(parsed['calls'][n]==prior['calls'][n]for n in prior['calls']if n!=NAME)and parsed['calls'][NAME]==prior['calls'][NAME]|{'object_address'},'only exact existing address callee becomes direct')
    old_calls=collections.Counter(re.findall(rb'"function":"(\w+)"',raw));new_calls=collections.Counter(re.findall(rb'"function":"(\w+)"',nr));delta={n.decode():new_calls[n]-old_calls[n]for n in old_calls.keys()|new_calls.keys()if old_calls[n]!=new_calls[n]}
    need(delta=={'r43_local_getw_scan3920v1_25':-2,'object_address':2},'two exact flag call sites only')
    need([n for n in prior['definitions']if prior['definitions'][n]!=parsed['definitions'][n]]==[NAME],'only one actual HIA function changed')
    m['name']='heptatorch-current110-view-sync-zero-flags-independent-v1';m['runtime'].update({k:parsed[k]for k in('functions','blocks','instructions')});m['runtime']['sha256']=pin(nr)['sha256']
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
    full=enc(dict(schema='heptatorch.view-sync-zero-flags.whole-three-file-inverses.v1',files=inverse));packed=gzip.compress(full,compresslevel=6,mtime=0);need(gzip.decompress(packed)==full,'complete three-file inverse')
    files.append(put('COMPLETE_THREE_FILE_INVERSES.json.gz',packed))
    relation=dict(schema='heptatorch.view-sync-zero-flags.complete-function-inverse.v1',function=NAME,provider=PROVIDER,before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(new),whole_utf8=new.decode()),
                  original_complete_view_suffix_unchanged=True,read_only_scan_callees=['r43_local_getw_scan3920v1_25','getw','dptr','object_address','so_uget','so_data_base'],
                  invalidation='Every active view enters the complete original suffix. Its next iteration enters original b1, discarding all cached values. Every new page also enters original b1.',
                  source_invariant='Between cached iterations no HIA write is reachable. Repeated original next_node and same-page table reads have already succeeded, cannot change, and cannot newly trap. Logical pointer addition is the same modular u64 formula until the next page boundary.',
                  new_private_owner_state=False,new_allocation=False,new_runtime_helpers=False,zero_test_offsets=[304,664],zero_test_bytes_in_order=list(range(8)),zero_test_source_reason='Each original result is used only by a comparison with zero. OR of the same eight unsigned bytes is zero exactly when their little-endian u64 sum is zero. The original object_address call and all eight individual loads remain ordered; all original checked shifts are by0..56 and cannot trap.',cache_predecessor=pin((ROOT/'INPUT_VIEW_CACHE.hepta').read_bytes()))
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
    report=dict(schema='heptatorch.view-sync-zero-flags.actual-source-preparation.v1',status='PASS_COMPLETE_SOURCE_STRUCTURE_ONLY',before=pin(old),after=pin(new),function=NAME,provider=PROVIDER,
                changed_functions=[NAME],all4470_ABI_unchanged=True,unchanged_other_function_call_targets=True,exact_static_call_count_delta=delta,closure_functions=len(closure),source_summary=summary,original14_limits=B['LIMITS'],
                complete_source_reads=reads,whole_inverse=dict(compressed=pin(packed),decoded=pin(full)),files=files,elapsed_seconds=time.monotonic()-start,native_executed=False,original3043_qualification=None)
    report_raw=enc(report);put('REPORT.json',report_raw);(ROOT/'SOURCE_REPORT.json').write_bytes(report_raw)
    print(json.dumps(dict(status=report['status'],body=pin(new),source_summary=summary,whole_inverse=report['whole_inverse']),sort_keys=True))
if __name__=='__main__':main()
