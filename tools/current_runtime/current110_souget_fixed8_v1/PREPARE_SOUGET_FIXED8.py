"""One exact HIA word-reader expansion; no canonical or native qualification."""
from pathlib import Path
import argparse, gzip, hashlib, json, re, time

EXPECTED_RUNTIME = {'bytes': 15697409, 'sha256': '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}
EXPECTED_GETW = {'bytes': 813, 'sha256': 'a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4'}

def need(v,m):
    if not v: raise AssertionError(m)
def pin(b): return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x): return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(root,name,b):
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    need(p.read_bytes()==b,'whole created file '+name)
    return {'name':name,**pin(b)}

def expanded():
    lines=['fn so_uget(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)',
           'block b0(v0:mutbuf,v1:u64)',
           '  storage_base:u64 = const() {"value":139264}',
           '  v2:u64 = int.add.wrap(storage_base,v1)',
           '  accumulator_0:u64 = const() {"value":0}']
    for i in range(8):
        lines.extend([
          '  offset_%d:u64 = const() {"value":%d}'%(i,i),
          '  address_%d:u64 = int.add.wrap(v2,offset_%d)'%(i,i),
          '  index_%d:usize = int.cast(address_%d) {"mode":"wrap"}'%(i,i),
          '  byte_%d:u8 = buffer.load(v0,index_%d)'%(i,i),
          '  word_%d:u64 = int.cast(byte_%d) {"mode":"wrap"}'%(i,i),
          '  shift_%d:u64 = const() {"value":%d}'%(i,8*i),
          '  shifted_%d:u64 = int.shl.checked(word_%d,shift_%d)'%(i,i,i),
          '  accumulator_%d:u64 = bit.or(accumulator_%d,shifted_%d)'%(i+1,i,i)])
    lines.extend(['  ret(accumulator_8)','end',''])
    return '\n'.join(lines).encode()

def main():
    p=argparse.ArgumentParser();p.add_argument('--canonical',type=Path,required=True);p.add_argument('--output',type=Path,required=True);q=p.parse_args()
    need(not q.output.exists(),'fresh overlay output');q.output.mkdir(parents=True)
    start=time.monotonic();source=q.canonical/'source82/tools/current_runtime/source'
    r=(source/'runtime.hepta').read_bytes();need(pin(r)==EXPECTED_RUNTIME,'exact canonical aggregate')
    old=re.search(rb'^fn so_uget\([^\n]*\n.*?^end\n',r,re.M|re.S).group(0)
    need(pin(old)==EXPECTED_GETW,'exact old complete getw')
    new=expanded();need(r.count(old)==1,'unique aggregate definition');nr=r.replace(old,new)
    unit=(source/'units/scan3920v1_00.hepta').read_bytes();need(unit.count(old)==1,'same complete provider body');nu=unit.replace(old,new)
    mr=(source/'manifest.json').read_bytes();m=json.loads(mr)
    builder_raw=(source.parent/'build.py').read_bytes();B={'__name__':'frozen_build','__file__':str(source.parent/'build.py')};exec(compile(builder_raw,B['__file__'],'exec'),B)
    parsed=B['parse_source'](nr)
    nm=json.loads(mr);nm['name']='heptatorch-current110-souget-fixed8-independent-v1';nm['runtime'].update({k:parsed[k] for k in ('functions','blocks','instructions')});nm['runtime']['sha256']=pin(nr)['sha256']
    for row in nm['units']:
        if row['name']=='scan3920v1_00':row['sha256']=pin(nu)['sha256']
    nmr=enc(nm);over={'runtime.hepta':nr,'units/scan3920v1_00.hepta':nu,'manifest.json':nmr};reads=[]
    def bind(path,expected):
        rel=path.relative_to(source).as_posix();b=over.get(rel)
        if b is None:b=path.read_bytes()
        need(pin(b)['sha256']==expected,'complete source read '+rel);reads.append({'path':str(path),'logical':rel,**pin(b)});return b
    _,units,summary=B['check_sources'](nm,source,bind)
    prior=B['parse_source'](r)
    need(parsed['signatures']==prior['signatures'],'all4470 ABI/effects unchanged')
    need(set(parsed['definitions'])==set(prior['definitions']),'all4470 names unchanged')
    changed=[n for n in prior['definitions'] if prior['definitions'][n]!=parsed['definitions'][n]]
    need(changed==['so_uget'],'one exact changed body')
    need(parsed['calls']==prior['calls'],'all original call targets unchanged')
    files=[];inverse=[]
    for name,before,after in [('runtime.hepta',r,nr),('units/scan3920v1_00.hepta',unit,nu),('manifest.json',mr,nmr)]:
        files.append(put(q.output,'candidate/'+name,after))
        inverse.append({'name':name,'before':{**pin(before),'whole_utf8':before.decode()},'after':{**pin(after),'whole_utf8':after.decode()}})
    whole=enc({'schema':'heptatorch.getw-fixed8.three-whole-file-inverses.v1','files':inverse})
    packed=gzip.compress(whole,compresslevel=6,mtime=0);need(gzip.decompress(packed)==whole,'whole inverse lossless roundtrip')
    files.append(put(q.output,'COMPLETE_THREE_FILE_INVERSES.json.gz',packed))
    relation={'schema':'heptatorch.souget-fixed8.complete-function-inverse.v1','before':{**pin(old),'whole_utf8':old.decode()},'after':{**pin(new),'whole_utf8':new.decode()},'ordered_byte_offsets':list(range(8)),'storage_base':139264,'all_other_bodies_unchanged':True,'body_replacement_count':2,'no_state_write':True}
    files.append(put(q.output,'COMPLETE_FUNCTION_INVERSE.json',enc(relation)))
    allfiles=[]
    source_members=[f for family in ('source82','client14','canonical-client14') for f in (q.canonical/family).rglob('*') if f.is_file()]
    for f in sorted(source_members):
        if not f.is_file():continue
        logical=f.relative_to(q.canonical).as_posix();before=f.read_bytes();k=logical.removeprefix('source82/tools/current_runtime/source/');after=over.get(k,before) if logical.startswith('source82/tools/current_runtime/source/') else before
        allfiles.append({'logical':logical,'before':pin(before),'after':pin(after),'unchanged':before==after})
    need(len(allfiles)==110 and sum(not x['unchanged'] for x in allfiles)==3,'whole110 exact three changes')
    files.append(put(q.output,'COMPLETE110_SOURCE_RELATION.json',enc({'files':allfiles,'changed_files':3,'unchanged_files':107,'native_qualification':None})))
    report={'schema':'heptatorch.getw-fixed8.preparation.v1','status':'PASS_COMPLETE_SOURCE_STRUCTURE_ONLY','runtime_before':pin(r),'runtime_after':pin(nr),'getw_before':pin(old),'getw_after':pin(new),'changed_functions':changed,'all4470_abi_and_calls_preserved':True,'summary':summary,'all14_limits':B['LIMITS'],'complete_reads':reads,'whole_inverse':{'compressed':pin(packed),'decoded':pin(whole)},'files':files,'elapsed_seconds':time.monotonic()-start,'native_executed':False,'fresh65_qualification':None,'original3043_qualification':None}
    put(q.output,'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'getw':pin(new),'summary':summary,'inverse':report['whole_inverse']},sort_keys=True))
if __name__=='__main__':main()
