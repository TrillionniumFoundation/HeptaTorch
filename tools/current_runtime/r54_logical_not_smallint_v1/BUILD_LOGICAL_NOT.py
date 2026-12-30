"""Derive a two-function logical_not candidate from the complete fixed 1cf8 source.

This creates an isolated source tree and source evidence. It does not compile,
execute a native image, alter a reference, or authorize any qualification.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import shutil

HERE = Path(__file__).resolve().parent
BASE = HERE / 'inputs/current110'
RUNTIME = 'source82/tools/current_runtime/source/runtime.hepta'
UNIT = 'source82/tools/current_runtime/source/units/scan3920v1_08.hepta'
MANIFEST = 'source82/tools/current_runtime/source/manifest.json'
COMMON = 'rankn_logical_not_common_tensor'
VALUE = 'rankn_logical_not_value'
FIXED_RUNTIME = {'bytes':15711275,'sha256':'1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'}
BUILDER = Path('/workspace/scratch/d5c0a953b5f8/r54-smallint-classify-v1/ORIGINAL_BUILD.py')

def need(ok, message):
    if not ok: raise ValueError(message)

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def enc(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def put(path, raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): need(path.read_bytes()==raw,'existing output differs: '+str(path))
    else:
        with path.open('xb') as f: f.write(raw)

def replace(raw, before, after, rows):
    before,after=before.encode(),after.encode()
    need(raw.count(before)==1 and before!=after,'unique replacement')
    offset=raw.index(before)
    new=raw[:offset]+after+raw[offset+len(before):]
    rows.append({'offset':offset,'before_utf8':before.decode(),'after_utf8':after.decode(),
                 'whole_before':pin(raw),'whole_after':pin(new)})
    return new

def undo(raw, rows):
    for row in reversed(rows):
        need(pin(raw)==row['whole_after'],'inverse complete after identity')
        p=row['offset'];a=row['after_utf8'].encode();b=row['before_utf8'].encode()
        need(raw[p:p+len(a)]==a,'inverse complete span')
        raw=raw[:p]+b+raw[p+len(a):]
        need(pin(raw)==row['whole_before'],'inverse complete before identity')
    return raw

def functions(raw):
    rows=list(re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
    return {m[1].decode():m.group() for m in rows}

def derive():
    current=(BASE/RUNTIME).read_bytes()
    need(pin(current)==FIXED_RUNTIME,'exact current physical runtime')
    whole=functions(current)
    need(len(whole)==4470,'complete original population')
    patch={}
    common=whole[COMMON]; edits=[]
    old='fn rankn_logical_not_common_tensor(s:mutbuf,left:u64,right:u64,action:u64) -> (u64) effects(read,write,trap) entry(start)\n'
    new='''fn rankn_logical_not_common_tensor(ln_s:mutbuf,ln_left:u64,ln_right:u64,ln_action:u64) -> (u64) effects(read,write,trap) entry(smallint_entry)
block smallint_entry(ln_s:mutbuf,ln_left:u64,ln_right:u64,ln_action:u64)
  ln_dtype:u64 = call(ln_s,ln_left) {"function":"tensor_dtype"}
  ln_first:u64 = const() {"value":9}
  ln_last:u64 = const() {"value":12}
  ln_lower:bool = compare.ge(ln_dtype,ln_first)
  ln_upper:bool = compare.le(ln_dtype,ln_last)
  ln_small:bool = bool.and(ln_lower,ln_upper)
  branch ln_small admit_right(ln_s,ln_left,ln_right,ln_action) start(ln_s,ln_left,ln_right,ln_action)
'''
    common=replace(common,old,new,edits)
    old='block admit_right(ar_s:mutbuf,ar_left:u64,ar_right:u64,ar_action:u64)\n'
    new='''block admit_right(lr_s:mutbuf,lr_left:u64,lr_right:u64,lr_action:u64)
  lr_dtype:u64 = call(lr_s,lr_right) {"function":"tensor_dtype"}
  lr_first:u64 = const() {"value":9}
  lr_last:u64 = const() {"value":12}
  lr_lower:bool = compare.ge(lr_dtype,lr_first)
  lr_upper:bool = compare.le(lr_dtype,lr_last)
  lr_small:bool = bool.and(lr_lower,lr_upper)
  branch lr_small geometry(lr_s,lr_left,lr_right,lr_action) legacy_admit_right(lr_s,lr_left,lr_right,lr_action)
block legacy_admit_right(ar_s:mutbuf,ar_left:u64,ar_right:u64,ar_action:u64)
'''
    common=replace(common,old,new,edits)
    need(common.split(b'block geometry',1)[1]==whole[COMMON].split(b'block geometry',1)[1],
         'all geometry allocation fill and failure blocks unchanged')
    patch[COMMON]={'before':pin(whole[COMMON]),'after':pin(common),'before_utf8':whole[COMMON].decode(),'after_utf8':common.decode(),'edits':edits}
    value=whole[VALUE]; edits=[]
    old='fn rankn_logical_not_value(v0:u64,v1:u64,v2:u64,v3:u64,v4:u64,v5:u64) -> (u64) effects(read,write,trap) entry(start)\n'
    new='''fn rankn_logical_not_value(lv_raw:u64,lv_other:u64,lv_dtype:u64,lv_action:u64,lv_reserved:u64,lv_index:u64) -> (u64) effects(read,write,trap) entry(smallint_value)
block smallint_value(lv_raw:u64,lv_other:u64,lv_dtype:u64,lv_action:u64,lv_reserved:u64,lv_index:u64)
  lv_first:u64 = const() {"value":9}
  lv_last:u64 = const() {"value":12}
  lv_lower:bool = compare.ge(lv_dtype,lv_first)
  lv_upper:bool = compare.le(lv_dtype,lv_last)
  lv_small:bool = bool.and(lv_lower,lv_upper)
  branch lv_small integer_zero(lv_raw) start(lv_raw,lv_other,lv_dtype,lv_action,lv_reserved,lv_index)
block integer_zero(lz_raw:u64)
  lz_zero:u64 = const() {"value":0}
  lz_one:u64 = const() {"value":1}
  lz_equal:bool = compare.eq(lz_raw,lz_zero)
  lz_result:u64 = select(lz_equal,lz_one,lz_zero)
  ret(lz_result)
'''
    value=replace(value,old,new,edits)
    need(value.split(b'block start',1)[1]==whole[VALUE].split(b'block start',1)[1],
         'complete old value fallback unchanged')
    patch[VALUE]={'before':pin(whole[VALUE]),'after':pin(value),'before_utf8':whole[VALUE].decode(),'after_utf8':value.decode(),'edits':edits}
    for name,row in patch.items(): need(undo(row['after_utf8'].encode(),row['edits'])==whole[name],'entire function restored')
    candidate=HERE/'candidate'
    source_files=sorted(x for x in BASE.rglob('*') if x.is_file())
    need(len(source_files)==110,'complete source110 baseline')
    for path in source_files:
        rel=path.relative_to(BASE).as_posix()
        if rel not in (RUNTIME,UNIT,MANIFEST): put(candidate/rel,path.read_bytes())
    file_rows={}
    for rel in (RUNTIME,UNIT):
        before=(BASE/rel).read_bytes(); after=before; rows=[]
        for name,row in patch.items():
            after=replace(after,row['before_utf8'],row['after_utf8'],rows)
        need(undo(after,rows)==before,'complete source file inverse: '+rel)
        put(candidate/rel,after)
        file_rows[rel]={'before':pin(before),'after':pin(after),'edits':rows}
    builder_raw=BUILDER.read_bytes()
    module_spec=importlib.util.spec_from_file_location('original_complete64_logical_not',BUILDER)
    B=importlib.util.module_from_spec(module_spec); module_spec.loader.exec_module(B)
    before_m=(BASE/MANIFEST).read_bytes(); m=json.loads(before_m)
    need(enc(m)==before_m,'original manifest exact canonical encoding')
    parsed=B.parse_source((candidate/RUNTIME).read_bytes())
    m['runtime']['sha256']=file_rows[RUNTIME]['after']['sha256']
    for key in ('functions','blocks','instructions'):m['runtime'][key]=parsed[key]
    found=[x for x in m['units'] if x['name']=='scan3920v1_08']
    need(len(found)==1,'one exact owner unit')
    found[0]['sha256']=file_rows[UNIT]['after']['sha256']
    after_m=enc(m);put(candidate/MANIFEST,after_m)
    file_rows[MANIFEST]={'before':pin(before_m),'after':pin(after_m),'before_utf8':before_m.decode(),'after_utf8':after_m.decode()}
    reads=[]
    def bind(path,sha):
        raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==sha,'original complete64 input SHA')
        reads.append({'path':str(path),'bytes':len(raw),'sha256':sha});return raw
    _,units,summary=B.check_sources(m,candidate/'source82/tools/current_runtime/source',bind)
    baseline_m=json.loads(before_m)
    _,old_units,old_summary=B.check_sources(baseline_m,BASE/'source82/tools/current_runtime/source',bind)
    need(summary['functions']==4470 and summary['units_planned']==64,'original population')
    need(summary['module_dependencies']==old_summary['module_dependencies'],'complete original dependency DAG')
    for (_,_,old),(_,_,new) in zip(old_units,units):
        need(old['signatures']==new['signatures'],'all complete64 ABI and effects unchanged')
        need(old['imports']==new['imports'] and old['exports']==new['exports'],'complete declarations unchanged')
    candidate_functions=functions((candidate/RUNTIME).read_bytes())
    changed=[n for n in whole if whole[n]!=candidate_functions[n]]
    need(set(changed)=={COMMON,VALUE},'only two complete function changes')
    all_members=[]
    for path in source_files:
        rel=path.relative_to(BASE).as_posix();old=path.read_bytes();new=(candidate/rel).read_bytes()
        all_members.append({'member':rel,'before':pin(old),'after':pin(new),'changed':old!=new})
    need(sum(r['changed'] for r in all_members)==3,'exact three changed source files')
    body={n:row for n,row in patch.items()}
    put(HERE/'prepared/PATCH_WITH_WHOLE_INVERSES.json',enc({'schema':'r54.smallint-logical-not.two-whole-functions.v1','runtime':FIXED_RUNTIME,'functions':body,'files':file_rows}))
    put(HERE/'prepared/COMPLETE110_RELATION.json',enc({'schema':'r54.smallint-logical-not.complete110.v1','members':all_members,'unchanged_members':107,'changed_members':3,'unchanged_functions':4468,'changed_functions':changed,'baseline':old_summary,'candidate':summary,'original14limits':B.LIMITS,'original_builder':pin(builder_raw),'complete64_reads':reads,'SOURCE_qualified':False,'native_qualified':False}))
    cut={'alloc','rankn_make_descriptor','rankn_descriptor_valid','terror','so_storage_live','private_hold','hold_release'}
    roots=[COMMON,VALUE,'rankn_logical_not_fill','rankn_minmax_layout','rankn_logical_not_command']
    seen=set();outside=set();todo=roots[:]
    # The protocol layer remains a separate complete caller with named external boundaries.
    cut |= {'rankn_lookup','rankn_created_result','rankn_logical_not_emit_response'}
    while todo:
        name=todo.pop()
        if name in seen:continue
        if name in cut or name not in whole:outside.add(name);continue
        seen.add(name);todo+=re.findall(r'"function":"([^"]+)"',whole[name].decode())
    supporting={n:{'pin':pin(whole[n]),'text':whole[n].decode()} for n in sorted(seen|outside) if n in whole}
    put(HERE/'prepared/SUPPORT_FUNCTIONS.json',enc({'runtime':FIXED_RUNTIME,'roots':roots,'interpreted':sorted(seen),'external_boundaries':sorted(outside),'functions':supporting}))
    result={'status':'PASS_COMPLETE110_ORIGINAL64_SOURCE_CHECKS_ONLY','changed_functions':changed,'unchanged_functions':4468,'changed_files':3,'unchanged_files':107,'counts':{k:summary[k] for k in ('functions','blocks','instructions','units_planned')},'source_sha256':summary['source_sha256'],'interpreted_functions':len(seen),'external_boundaries':sorted(outside),'native_execution':False,'SOURCE_execution':False}
    put(HERE/'prepared/BUILD_ACTUAL.json',enc(result));print(json.dumps(result,sort_keys=True))

if __name__=='__main__':derive()
