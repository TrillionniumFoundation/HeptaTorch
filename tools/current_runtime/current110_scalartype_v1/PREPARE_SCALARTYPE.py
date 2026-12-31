"""Prepare the unchanged complete ScalarType observer against the fixed current110 pair."""
import argparse, base64, hashlib, importlib.util, io, json, os, re, stat, zipfile
from pathlib import Path, PurePosixPath

ASSET_ZIP={'bytes':429745,'sha256':'9eb341a306fb9331349d7be8a6d561221ff1711bf51ecbaed16ee0674b11ea04'}
ASSET_INDEX={'bytes':15694,'sha256':'e65191f899fac723bfa4823da27a331ed5b1e397374345b09942ee0eb98301d5'}
OLD_ARGUMENT={'bytes':1678,'sha256':'8c78eeec5f8051d6036daa13e485b8bdb20941c891a7204224af12b3332ee8f6'}
CURRENT_ARGUMENT={'bytes':2680,'sha256':'624f6c01ed1a46f984f81ae4644ebf37218163136e1453086e42bb1b75022341'}
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    path.chmod(mode);need(path.read_bytes()==raw,'whole prepared output readback');return {'path':str(path),**pin(raw)}
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def decode_response(value):
    need(value.get('isError') is not True,'original reference transport result')
    texts=[r['text'] for r in value['content'] if r['type']=='text'];need(len(texts)==1,'one original reference response');return json.loads(texts[0])
def reference(groups,out,V):
    progress=json.loads((groups/'TRANSPORT_PROGRESS_CURRENT.json').read_bytes());source=progress['source'];parts=[]
    need(source['size']==11629329 and source['sha256']==V.LOCKS['reference']['sha256']
         and source['version']=='66306:94705729:11629329:1798608180948914150:1798608180988234638'
         and len(progress['groups'])==23,'exact unchanged original reference')
    for index,row in enumerate(progress['groups']):
        need(row['name']==f'REFERENCE_MCP_GROUP_{index:02d}.json','ordered complete reference groups')
        raw=(groups/row['name']).read_bytes();need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'full original frozen transport group')
        need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1'],'complete original Git group identity')
        group=json.loads(raw);need(group['source']==source and row['first_page']==len(parts),'fixed source and continuous page start')
        for record in group['responses']:
            page=len(parts);offset=65536*page;q=record['request'];r=decode_response(record['original_response'])
            need(record['page']==page and q=={'host':'ai395','path':source['path'],'expected_version':source['version'],'offset':offset,'limit':65536},'whole original request identity')
            chunk=base64.b64decode(r['data_base64'],validate=True)
            need(r['path']==source['path'] and r['version']==source['version'] and r['size']==source['size'] and r['offset']==offset
                 and r['next_offset']==offset+len(chunk) and len(chunk)==min(65536,source['size']-offset)
                 and r['eof'] is (offset+len(chunk)==source['size']) and hashlib.sha256(chunk).hexdigest()==r['chunk_sha256'],'complete contiguous original reference chunk')
            parts.append(chunk)
        need(row['last_page']==len(parts)-1 and row['pages']==len(group['responses']),'whole reference group page count')
    need(len(parts)==178 and decode_response(json.loads((groups/'REFERENCE_FINAL_FILE_INFO.json').read_bytes()))==source,'all original reference pages and final version')
    raw=b''.join(parts);need(pin(raw)==V.LOCKS['reference'],'whole original reference ZIP')
    archive=V.Archive(raw,V.LOCKS['reference'],True);provenance=V.check_reference_provenance(V.Bundle([archive]))
    return put(out/'reference.zip',raw),provenance

def prepare(args):
    here=Path(__file__).resolve().parent;out=Path(os.path.abspath(args.output));need(not out.exists(),'fresh complete preparation output')
    out.mkdir(parents=True)
    V=load(here/'ORIGINAL_R53_VERIFIER.py','_prepare_original_r53');C=load(here/'CURRENT110_COLD_PAIR.py','_prepare_current_pair')
    capsule_raw=base64.b64decode((here/'ORIGINAL_ASSETS.zip.b64').read_bytes().strip(),validate=True)
    index_raw=(here/'ORIGINAL_ASSETS.json').read_bytes();need(pin(capsule_raw)==ASSET_ZIP and pin(index_raw)==ASSET_INDEX,'whole original source capsule and census')
    index=json.loads(index_raw);need(index['zip']==ASSET_ZIP and len(index['members'])==75,'complete original75 source population')
    assets=out/'original-assets'
    with zipfile.ZipFile(io.BytesIO(capsule_raw)) as z:
        need(len(z.infolist())==75 and set(z.namelist())=={r['name'] for r in index['members']},'all and only original capsule members')
        for row in index['members']:
            name=row['name'];p=PurePosixPath(name);info=z.getinfo(name)
            need(not p.is_absolute() and str(p)==name and '..' not in p.parts and not info.is_dir() and stat.S_ISREG(info.external_attr>>16),'ordinary original source member')
            raw=z.read(name);need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'entire original source file');put(assets/name,raw)
    archives=[]
    for name,spec in zip((args.first_archive,args.second_archive),C.ARCHIVES):
        path=Path(os.path.abspath(name));need(path.resolve(strict=True)==path,'ordinary complete CI archive path');raw=path.read_bytes()
        need(pin(raw)=={k:spec[k] for k in ('bytes','sha256')},'original complete fixed CI archive bytes')
        archives.append({'path':str(path),'run_id':spec['run_id'],'artifact_id':spec['artifact_id'],**pin(raw)})
    with zipfile.ZipFile(archives[0]['path']) as z:
        aggregate=z.read('restored/source82/tools/current_runtime/source/runtime.hepta');image=z.read('native/result/cold/heptatorch')
    need(pin(aggregate)['sha256']==C.SOURCE_SHA and pin(image)==C.NATIVE,'whole canonical current110 source/native')
    functions={m[1]:m[0] for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',aggregate.decode(),re.M)}
    need(len(functions)==4470,'entire current source function census')
    previous=assets/'observer-r53-v1';old_index_raw=(previous/'source-index.json').read_bytes();old_index=json.loads(old_index_raw)
    old_entry_raw=(previous/'basis-entry-contracts.json').read_bytes();old_entry=json.loads(old_entry_raw)
    need(len(old_entry)==17 and set(old_entry)<=set(functions),'complete original17 entry bindings')
    changed=[n for n,b in old_entry.items() if functions[n]!=b];need(changed==['command_argument'],'all other16 complete entry functions unchanged')
    old=old_entry['command_argument'];new=functions['command_argument'];need(pin(old.encode())==OLD_ARGUMENT and pin(new.encode())==CURRENT_ARGUMENT,'exact whole changed argument bodies')
    old_head,tail=old.split('\n',1);at=new.index('block start(');new_head=new[:at]
    need(new[at:]==tail and new_head+tail==new and old_head+'\n'+new[at:]==old,'complete function forward/reverse inverse retains entire old body')
    gate='  module_opcode:u64 = const() {"value":8}\n  module_position:u64 = const() {"value":1}\n  module_op_selected:bool = compare.eq(mo,module_opcode)\n  module_pos_selected:bool = compare.eq(mp,module_position)\n  module_selected:bool = bool.and(module_op_selected,module_pos_selected)\n  branch module_selected module_lookup(ms,mo,mp,mh) start(ms,mo,mp,mh)\n'
    need(new_head.count(gate)==1 and all(op!=8 for op in (61100,61101)),'whole declared new prefix gate bypassed by both pure type opcodes')
    argument={'schema':'heptatorch.current110.scalartype.command-argument-whole-inverse.v1','before':dict(**pin(old.encode()),utf8=old),
              'after':dict(**pin(new.encode()),utf8=new),'old_prefix_utf8':old_head+'\n','new_prefix_utf8':new_head,
              'unchanged_complete_tail':dict(**pin(tail.encode()),utf8=tail),'all16_other_entry_bodies_unchanged':True,
              'prefix_selection':{'opcode':8,'position':1},'both_pure_type_opcodes_reach_original_start':True,
              'original_refusals_removed':0,'full_contract_qualified':False}
    put(out/'COMMAND_ARGUMENT_WHOLE_INVERSE.json',enc(argument))
    observer=out/'observer';new_entry={name:functions[name] for name in old_entry};new_entry_raw=enc(new_entry)
    new_index=json.loads(old_index_raw);new_index['files']['basis-entry-contracts.json']=pin(new_entry_raw);new_index_raw=enc(new_index)
    for path in sorted(previous.rglob('*')):
        if path.is_file():
            name=path.relative_to(previous).as_posix();raw=new_entry_raw if name=='basis-entry-contracts.json' else new_index_raw if name=='source-index.json' else path.read_bytes()
            put(observer/name,raw)
    inverse={'schema':'heptatorch.r53.puretype.observer-current-binding.whole-inverse.v1','source':pin(aggregate),
             'full_contract_qualified':False,'original_observer_implementation_unchanged':True,'original_owner25_unchanged':True,
             'binding_origin':'complete previous R53 observer to canonical current110; original R53 profile preserved',
             'rows':[{'relative':name,'before':dict(**pin(before),utf8=before.decode()),'after':dict(**pin(after),utf8=after.decode())}
                      for name,before,after in [('basis-entry-contracts.json',old_entry_raw,new_entry_raw),('source-index.json',old_index_raw,new_index_raw)]]}
    inverse_row=put(out/'OBSERVER_BINDING_WHOLE_INVERSE.json',enc(inverse))
    paired=out/'paired';put(paired/'composed/aggregate.hepta',aggregate);put(paired/'native-first/heptatorch',image,0o700)
    profile={'schema':'heptatorch.current110.scalartype.paired-original-ci.v1','paired':str(paired),'archives':archives,
             'source':pin(aggregate),'native':pin(image),'functions':4470,'original14_limits':V.LIMITS,'full_contract_qualified':False}
    put(paired/'PAIR_PROFILE.json',enc(profile))
    owner=assets/'repository/tests/f64_rankn_fill_cross40_v4'
    config={'schema':'heptatorch.current110.scalartype.actual-native-config.v1','admission':str(here/'ADMISSION.py'),
            'admission_pin':pin((here/'ADMISSION.py').read_bytes()),'functions':4470,'native':pin(image),'source':pin(aggregate),
            'owner_root':str(owner),'paired':str(paired),'source_index':pin(new_index_raw)}
    source_paths=[p for p in assets.rglob('*') if p.is_file()]+[p for p in observer.rglob('*') if p.is_file()]
    source_paths += [p for p in here.iterdir() if p.is_file() and p.suffix=='.py']
    source_paths += [out/'COMMAND_ARGUMENT_WHOLE_INVERSE.json',out/'OBSERVER_BINDING_WHOLE_INVERSE.json',paired/'PAIR_PROFILE.json']
    inputs=[{'path':str(p),**pin(p.read_bytes())} for p in sorted(set(source_paths))]
    stage_output=out/'native-observation'
    q={'config':config,'driver':str(observer/'native.py'),'driver_pin':{'bytes':16222,'sha256':'4ac1d9cf4f0f42a60a45cd6c16c2b9d8e458a2c83a96b8169f0ccd5360e12979'},
       'files':[],'inputs':inputs,'observer':str(observer),'observer_inverse':inverse_row['path'],
       'original_observer':str(previous),'output':str(stage_output),'process':str(owner/'observer-basis/process.py')}
    request=put(out/'NATIVE_REQUEST.json',enc(q));reference_row,provenance=reference(Path(args.reference_transport),out,V)
    return {'schema':'heptatorch.current110.scalartype.prepared-original-population.v1','status':'PASS_PREPARED_ORIGINAL_COMPLETE_POPULATION',
            'request':request,'reference':reference_row,'reference_provenance':provenance,'source':pin(aggregate),'native':pin(image),
            'stage_controller':{'path':str(assets/'puretype-native-r53-v1/STAGE_CONTROLLER.py'),**pin((assets/'puretype-native-r53-v1/STAGE_CONTROLLER.py').read_bytes())},
            'original_resources':{'child_seconds':1500,'outer_seconds':1800,'aggregate_memory_max_bytes':4294967296,'nice':19,'cpu_quota':None},
            'original_population':{'matrix':4608,'raw_frames':4961,'Owner_endpoints':9922,'oracle_records':16554,'family_refusals':50,'protocol_boundaries':117,'frame_boundaries':12,'foreign_refusals':4},
            'new_native_execution':False,'new_reference_execution':False,'full_contract_qualified':False}

if __name__=='__main__':
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('first-archive','second-archive','reference-transport','output'):p.add_argument('--'+name,required=True)
    args=p.parse_args();report=prepare(args);row=put(Path(args.output)/'PREPARED.json',enc(report));print(json.dumps({'status':report['status'],'report':row},sort_keys=True))
