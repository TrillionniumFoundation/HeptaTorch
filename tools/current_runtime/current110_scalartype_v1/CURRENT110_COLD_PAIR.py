"""Immutable complete current110 cold-pair admission for ScalarType.

The two inputs are the unchanged complete CI artifacts, not rewritten reports.
Source parsing, every object frame, both stack algorithms, ELF relocation, and
the original startup evaluator are supplied by the unchanged source-owned R53
verifier. The new page-stack header is accepted only after its whole-source
forward/reverse relation to the old header has been independently recomputed.
This module's verification entry points perform no filesystem or process I/O.
"""
import hashlib, io, json, re, stat, struct, zipfile, zlib
from pathlib import PurePosixPath

ARCHIVES = (
    {'run_id':52901716347, 'artifact_id':18303779201, 'prefix':'', 'members':12075,
     'bytes':73749709, 'sha256':'aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd'},
    {'run_id':52918443892, 'artifact_id':18312311335, 'prefix':'native-root/', 'members':36263,
     'bytes':79945722, 'sha256':'d46967aafd187d70e5dce54da837367f9c5f7970bdc0f82099e545bfb6d81ac4'},
)
PROFILE = {'bytes':21724,'sha256':'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'}
NATIVE = {'bytes':16756736,'sha256':'8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d'}
SOURCE_SHA = '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'
LINKER_SOURCE = {'bytes':309879,'sha256':'0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'}
PARENT_LINKER = {'bytes':307129,'sha256':'cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c'}
PAGE_SOURCE = {'bytes':7824,'sha256':'d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c'}
BUILDER = {'bytes':18797,'sha256':'1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717'}
OLD_BUILDER = {'bytes':18797,'sha256':'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}
INSPECTOR = {'bytes':4962,'sha256':'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}
COUNTS = {'functions':4470,'blocks':44441,'instructions':210404,'external_calls':26562,'unit_count':64}
def need(value, message):
    if not value: raise ValueError(message)
def pin(raw): return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def ident(row): return {k:row[k] for k in ('bytes','sha256')}
def encode(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

class CapturedCI:
    def __init__(self, raw, specification, parse):
        need(type(raw) is bytes and pin(raw)==ident(specification),'entire fixed independent CI archive')
        self.spec=specification; self.z=zipfile.ZipFile(io.BytesIO(raw)); self.reads={}; self.parse=parse
        infos=self.z.infolist()
        need(len(infos)==specification['members'] and len({i.filename for i in infos})==len(infos),'complete unique fixed CI member population')
        need(sum(i.file_size for i in infos)<=1024*1024*1024,'bounded entire CI expansion')
        for i in infos:
            p=PurePosixPath(i.filename)
            need(not p.is_absolute() and str(p)==i.filename and '..' not in p.parts and '\\' not in i.filename
                 and not i.is_dir() and not i.flag_bits&1 and stat.S_ISREG(i.external_attr>>16)
                 and 0<=i.file_size<=128*1024*1024,'ordinary complete CI archive member')
            self.z.read(i)  # Full decompression and CRC of every original member.
        self.logical_bytes=sum(i.file_size for i in infos)
    def read(self, name, wanted=None):
        member=self.spec['prefix']+name; raw=self.z.read(member); got=pin(raw)
        if wanted is not None: need(got==ident(wanted),'whole original member identity: '+member)
        need(member not in self.reads or self.reads[member]==got,'immutable captured member')
        self.reads[member]=got
        return raw
    def document(self,name,wanted=None): return self.parse(self.read(name,wanted))

def header(V, page, parent, candidate, image_bytes, step, close, maximum_stack):
    need(pin(parent)==PARENT_LINKER and pin(candidate)==LINKER_SOURCE,'complete parent/current linker source')
    derived, relation=page.derive(parent)
    need(derived==candidate and relation['complete_original_whole_source_inverse'] is True
         and relation['unchanged_complete_functions']==42,'all44 complete linker bodies and exact two-function inverse')
    old, original=V.prefix(parent.decode(),image_bytes,step,close,maximum_stack)
    need(0<=maximum_stack<=8384512,'unchanged full stack-path bound')
    exact=maximum_stack+4096; rounded=(exact+4095)&~4095
    need(rounded>=exact and rounded<=8388608,'source page-stack guards')
    result=bytearray(old); patches=[]
    for offset,value in ((248,rounded+8192),(305,rounded+8192),(317,rounded),(353,rounded+4096)):
        previous=bytes(result[offset:offset+4]); struct.pack_into('<I',result,offset,value)
        patches.append({'offset':offset,'before_hex':previous.hex(),'after_hex':bytes(result[offset:offset+4]).hex(),'value':value})
    need(struct.unpack_from('<Q',result,372)[0]==exact,'unchanged exact whole-path plus reserve')
    return bytes(result),{'original_complete_prefix':original,'parent_source':pin(parent),'current_source':pin(candidate),
                         'whole_source_relation':relation,'page_stack_writes':patches,'required_stack_bytes':exact,
                         'usable_stack_bytes':rounded,'all_original_header_bytes_retained_except_four_proved_fields':True}

def reconstruct(V,page,parent,candidate,entries,objects,sources,views,image):
    parsed=[];cursor=4096;layout=[]
    for index,(entry,raw,source) in enumerate(zip(entries,objects,sources)):
        current=None
        for line in source.decode().splitlines():
            if line.startswith('fn '): current=None if line.endswith('external()') else line[3:line.index('(')]
            elif line=='end': current=None
            elif current is not None:
                need(current not in re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',line),'original direct-self-call exclusion')
        obj=V.parse_elf(raw,entry['name'])
        for section in obj['sections']:
            if not section['flags']&2: continue
            need(section['name']=='.text' and section['type']==1 and section['flags']==6,'all original RX text-only sections')
            alignment=section['alignment'] or 1;start=(cursor+alignment-1)&-alignment;section['image_offset']=start
            layout.append({'object':entry['name'],'object_index':index,'start':start,'bytes':section['size'],'padding':start-cursor})
            cursor=start+section['size']
        parsed.append(obj)
    stack,graph=V.stack_paths(views)
    need(stack==V.longest(views),'independent DFS and queue stack values for every function')
    extent=(cursor+4095)&-4096
    need(extent==len(image)<=V.LIMITS['image_bytes'],'whole image section extent')
    globals_={}
    for obj in parsed:
        for table in obj['symbol_tables'].values():
            for symbol in table:
                if symbol['binding']==1 and symbol['section']:
                    need(symbol['name'] not in globals_,'unique global export')
                    globals_[symbol['name']]=obj['sections'][symbol['section']]['image_offset']+symbol['value']
    need('step' in globals_ and 'close' in globals_,'both original native session exports')
    prefix,proof=header(V,page,parent,candidate,extent,globals_['step'],globals_['close'],stack['maximum_path_bytes'])
    result=bytearray(extent);result[:4096]=prefix
    for raw,obj in zip(objects,parsed):
        for section in obj['sections']:
            if 'image_offset' in section:
                at,source_at,size=section['image_offset'],section['offset'],section['size']
                result[at:at+size]=raw[source_at:source_at+size]
    relocations=[];patches=[]
    for obj in parsed:
        for table in obj['symbol_tables'].values():
            need(all(s['name'] in globals_ for s in table if s['binding']==1 and not s['section']),'all external symbols resolved')
        for relocation in obj['relocations']:
            symbol=obj['symbol_tables'][relocation['table']][relocation['symbol']]
            target=(obj['sections'][symbol['section']]['image_offset']+symbol['value'] if symbol['section'] else globals_[symbol['name']])
            place=obj['sections'][relocation['section']]['image_offset']+relocation['offset'];displacement=target+relocation['addend']-place
            need(-(1<<31)<=displacement<1<<31,'original signed PLT32 displacement')
            struct.pack_into('<i',result,place,displacement);patches.append((place,place+4))
            relocations.append({'object':obj['name'],'symbol':symbol['name'],'place':place,'target':target,'addend':relocation['addend'],'displacement':displacement})
    patches.sort();need(all(a[1]<=b[0] for a,b in zip(patches,patches[1:])),'all relocation writes disjoint')
    need(bytes(result)==image,'every linked image byte independently reconstructed')
    return {'objects':parsed,'source_machine_stack_tables':views,'layout':layout,'global_symbols':globals_,
            'relocations':relocations,'stack':stack,'graph':graph,'complete_prefix':proof,'prefix':pin(prefix),
            'reconstructed_image':pin(image),'all_image_bytes_equal':True,'all_function_stack_paths_equal':True,
            'all_source_direct_self_calls':0}

def check_cold(V,page,c):
    profile=c.document('restored/PROFILE.json',PROFILE)
    need(profile['schema']=='heptatorch.current110.production-source.v1' and profile['original14_limits']==V.LIMITS
         and len(V.LIMITS)==14 and profile['source_counts']=={'functions':4470,'blocks':44441,'instructions':210404,'units_planned':64}
         and profile['expected_native_sha256'] is None,'fixed whole current110 canonical profile without inherited native')
    index=c.document('machine/result/CANONICAL_SOURCE_INDEX.json')
    need(index['counts']==COUNTS and index['original_limits']==V.LIMITS
         and index['historical_H_source_index_fabricated'] is False,'actual canonical source projection and limits')
    files={};physical={}
    for group,prefix,count in (('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)):
        need(len(index[group])==count,'complete original source82/client14/canonical-client14 population')
        for name,row in index[group].items():
            logical=prefix+'/'+name;need(logical in profile['files'] and ident(row)==profile['files'][logical],'whole original source/profile identity')
            raw=c.read('restored/'+logical,row);files[logical]=raw;physical[row['path']]=raw
    need(set(files)==set(profile['files']) and len(files)==110,'all and only canonical110 files')
    actual_names={n[len(c.spec['prefix']+'restored/'):] for n in c.z.namelist() if any(n.startswith(c.spec['prefix']+'restored/'+p+'/') for p in ('source82','client14','canonical-client14'))}
    need(actual_names==set(files),'closed canonical source archive population')
    request=c.document('native/result/REQUEST.json');report=c.document('native/result/REPORT.json')
    build=c.document('native/result/cold/build.json',report['build']);cold=PurePosixPath(report['build']['path']).parent
    package=PurePosixPath(request['package'])
    for logical,raw in files.items():
        need(str(package/logical) in physical and physical[str(package/logical)]==raw,'every canonical source path exact')
    need(report['schema']=='heptatorch.current110.ci-original65-build.v1' and report['status']=='PASS_CI_FRESH_ORIGINAL65_BUILD'
         and report['error'] is None and report['preserved_build_status']=='PASS_NATIVE_BUILD_ONLY'
         and report['execution_origin']=='new-independent-CI-execution' and report['historical_H_job_completion_claimed'] is False,'actual independently executed CI65 record')
    need(build['schema']=='heptatorch.complete-runtime-build.v1' and build['status']=='PASS_NATIVE_BUILD_ONLY'
         and build['objects_reused'] is False and build['all_inputs_unchanged'] is True and build['limits']==V.LIMITS,'original cold build and all14 limits')
    need(build['processes']==report['preserved_original_process_records'] and len(build['processes'])==65
         and len(build['units'])==build['units_planned']==64,'whole original65 process records unchanged')
    children=[]
    for i in range(65):
        tool=str(cold/'toolchain'/('stack-module-compiler' if i<64 else 'stack-linker-session'))
        children.append({'argv':[tool],'executable':tool,'cwd':str(cold),'env':{'PATH':''}})
    need(report['children']==children and report['original65_child_argv_cwd_env_runtime_observed'] is True,'all65 actual argv/cwd/env/executable observations')
    old=files['source82/tools/current_runtime/build.py'];new=c.read('restored/tools/current_runtime/build.py',BUILDER)
    need(pin(old)==OLD_BUILDER,'whole original source-owned builder')
    before=b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
    after=b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
    need(old.count(before)==new.count(after)==1 and old.replace(before,after,1)==new and new.replace(after,before,1)==old,'complete exact executed-builder forward and reverse inverse')
    inspector=c.read('restored/tools/stack_budget/inspect_stack.py',INSPECTOR)
    need(inspector==files['source82/tools/stack_budget/inspect_stack.py'],'whole unchanged original stack inspector')
    physical[str(package/'tools/current_runtime/build.py')]=new;physical[str(package/'tools/stack_budget/inspect_stack.py')]=inspector
    for role,member in (('compiler','toolchain/build/inputs/stack-module-compiler'),('linker','toolchain/build/candidate-linker')):
        tool=c.read(member,profile['toolchain'][role]);physical[request[role]]=tool
        need(c.read('native/result/cold/toolchain/'+('stack-module-compiler' if role=='compiler' else 'stack-linker-session'))==tool,'whole original cold tool snapshots')
    mpath='source82/tools/current_runtime/source/';mraw=files[mpath+'manifest.json'];manifest=V.strict_json(mraw)
    selected={mpath+'manifest.json',mpath+'runtime.hepta'}|{mpath+e['path'] for e in manifest['units']}
    expected={str(package/n):pin(files[n]) for n in selected}
    expected.update({str(package/'tools/current_runtime/build.py'):pin(new),str(package/'tools/stack_budget/inspect_stack.py'):pin(inspector)})
    expected.update({request[role]:profile['toolchain'][role] for role in ('compiler','linker')})
    need(len(expected)==70 and build['inputs']==expected,'all70 actual source/builder/inspector/tool inputs exact')
    for name,wanted in expected.items(): need(pin(physical[name])==wanted,'every actual input fully read')
    source_root=package/mpath
    def bind(path,wanted=None):
        raw=physical[str(path)]
        if wanted is not None:need(pin(raw)['sha256']==wanted,'whole source manifest pin')
        return raw
    aggregate,units,shape=V.check_sources(manifest,source_root,bind)
    need(pin(aggregate)['sha256']==SOURCE_SHA and len(units)==64 and shape['functions']==4470,'complete current4470 aggregate')
    need(all(build[k]==v for k,v in shape.items()) and build['manifest_sha256']==pin(mraw)['sha256']
         and build['source_sha256']==SOURCE_SHA,'all original source summary and full manifest predicates')
    need(c.read('native/result/cold/runtime.hepta')==aggregate and c.read('native/result/cold/manifest.json')==mraw,'whole actual cold runtime/manifest snapshots')
    need(build['compiler_sha256']==profile['toolchain']['compiler']['sha256'] and build['linker_sha256']==profile['toolchain']['linker']['sha256']
         and build['stack_inspector_sha256']==INSPECTOR['sha256'],'actual compiler/linker/inspector identities')
    views=[];objects=[];sources=[];imported=0
    for (entry,source,parsed),compiled,process in zip(units,build['units'],build['processes'][:64]):
        name=entry['name'];need(process['name']==name,'original ordered compiler process')
        obj=c.read('native/result/cold/'+name+'.o')
        need(c.read('native/result/cold/'+name+'.hepta')==source,'whole original cold unit source')
        need(compiled==dict(name=name,source_sha256=pin(source)['sha256'],object_sha256=pin(obj)['sha256'],object_bytes=len(obj),
             functions=parsed['functions'],blocks=parsed['blocks'],instructions=parsed['instructions'],compiler_exit=0,compiler_stderr_bytes=0),'entire original compiler product record')
        need(pin(source)=={'bytes':process['input_bytes'],'sha256':process['input_sha256']}
             and pin(obj)=={'bytes':process['stdout_bytes'],'sha256':process['stdout_sha256']}
             and c.read('native/result/cold/'+name+'.stderr')==b'','whole compiler input/output/empty stderr')
        need(64<=len(obj)<=V.LIMITS['object_bytes'] and obj[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',obj,16)==(1,62),'complete bounded original ELF object')
        views.append(V.inspect(source,obj));objects.append(obj);sources.append(source)
        imported+=sum(target.decode() in set(parsed['imports']) for target in V.CALL.findall(source))
    need(imported==26562,'all imported source calls')
    for p in build['processes']:
        need(p['started'] is True and type(p['exit_code']) is int and p['exit_code']==0 and p['stdout_EOF'] is True and p['stderr_EOF'] is True
             and p['stderr_bytes']==0 and p['stderr_sha256']==pin(b'')['sha256'] and not p.get('timed_out'),'every actual original65 clean terminal')
    budget=V.longest(views);stack={k:v for k,v in budget.items() if k!='per_function_path_bytes'}
    need(stack==build['stack'] and stack['maximum_path_bytes']<=V.LIMITS['stack_path_bytes']
         and stack['required_stack_bytes']<=V.LIMITS['stack_bytes'] and stack['reserved_helper_and_startup_bytes']==4096,'all original decoded stack limits')
    link=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
    image=c.read('native/result/cold/heptatorch',NATIVE);lp=build['processes'][-1]
    need(lp['name']=='link' and len(link)<=V.LIMITS['link_bytes'] and c.read('native/result/cold/link.request.bin')==link
         and pin(link)=={'bytes':lp['input_bytes'],'sha256':lp['input_sha256']} and pin(image)=={'bytes':lp['stdout_bytes'],'sha256':lp['stdout_sha256']}
         and c.read('native/result/cold/link.stderr')==b'','entire original link request, output and stderr')
    need(image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',image,16)==(2,62) and build['native_basename']=='heptatorch'
         and build['native_bytes']==len(image) and build['native_sha256']==pin(image)['sha256'] and build['link_exit']==0,'whole actual native image record')
    machine=c.document('machine/result/REPORT.json')
    need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and machine['error'] is None
         and ident(machine['actual_ci65_report'])==pin(c.read('native/result/REPORT.json')),'actual independent complete machine64 record')
    proofraw=zlib.decompress(c.read('machine/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib',machine['complete_machine_proof']['compressed']))
    need(pin(proofraw)==machine['complete_machine_proof']['decoded'],'whole original machine proof inverse')
    proof=V.strict_json(proofraw)
    need(proof['complete_stack']==budget and proof['original_processes']==build['processes']
         and [r['decoded'] for r in proof['units']]==views and proof['runtime_observed_children']==children,'every actual machine unit/stack/process independently recomputed')
    outer=c.document('native/REPORT.json');child=c.document('native/CHILD.json');limits=c.document('native/OBSERVED_LIMITS.json')
    need(outer['native_result']==report and outer['limits']==limits and outer['all_watched_inputs_unchanged'] is True,'actual original outer origin and limits')
    need(limits['aggregate_memory_max_bytes']==4294967296 and limits['runtime_max_seconds']==600
         and limits['service_CPU_quota'] is None and limits['nice']==0 and limits['properties']['KillMode']=='control-group'
         and limits['properties']['MemoryMax']=='4294967296' and all(x['quota']=='max' for x in limits['ancestor_CPU_limits']),'real original aggregate cgroup memory, timeout and CPU policy')
    need(child['exit_code']==0 and child['stdout_EOF'] is True and child['stderr_EOF'] is True and child['child_reaped'] is True
         and child['all_child_processes_terminated'] is True and not child['child_cgroups'],'whole actual outer child EOF and no descendants')
    for channel in ('stdout','stderr'): c.read('native/child.'+channel,child[channel])
    need(child['stderr']['bytes']==0,'original outer empty stderr')
    parent=c.read('toolchain/build/sources/parent-linker.hepta',PARENT_LINKER)
    candidate=c.read('toolchain/build/sources/candidate-linker.hepta',LINKER_SOURCE)
    c.read('toolchain/build/sources/page_stack_source.py',PAGE_SOURCE)
    full_machine=reconstruct(V,page,parent,candidate,[e for e,_,_ in units],objects,sources,views,image)
    need(full_machine['stack']==budget,'whole current machine reconstruction shares exact original stack result')
    facts={'run_id':c.spec['run_id'],'archive':ident(c.spec),'whole_archive_members':c.spec['members'],
           'whole_archive_logical_bytes':c.logical_bytes,'all_original_archive_CRCs':True,'physical_sources':110,
           'source':pin(aggregate),'native':pin(image),'source_summary':shape,'build':pin(c.read('native/result/cold/build.json')),
           'source_inputs':expected,'toolchain':profile['toolchain'],'objects':64,'processes':build['processes'],
           'observed_children':children,'stack':stack,'link_request':pin(link),'complete_machine':full_machine,
           'outer_resource_observation':limits,'outer_child':child,'all_read_members':dict(c.reads)}
    return {'facts':facts,'source_files':files,'objects':objects,'link':link,'native':image,'aggregate':aggregate}

def verify_pair(V,page,first_raw,second_raw):
    first=check_cold(V,page,CapturedCI(first_raw,ARCHIVES[0],V.strict_json))
    second=check_cold(V,page,CapturedCI(second_raw,ARCHIVES[1],V.strict_json))
    for key in ('source_files','objects','link','native','aggregate'):
        need(first[key]==second[key],'both independently cold original products whole-byte equal: '+key)
    need(first['facts']['run_id']!=second['facts']['run_id'],'two independent original CI executions')
    report={'schema':'heptatorch.current110.scalartype.complete-cold-pair.v1','status':'PASS_COMPLETE_CURRENT110_INDEPENDENT_COLD_PAIR',
            'source':pin(first['aggregate']),'native':NATIVE,'current_functions':4470,'physical_sources':110,
            'cold_builds':[first['facts'],second['facts']],'original14_limits':V.LIMITS,
            'all64_objects_whole_bytes_equal':True,'whole_link_requests_equal':True,'whole_native_images_equal':True,
            'all_image_bytes_independently_reconstructed_twice':True,'all_original65_process_records_verified_twice':True,
            'full_contract_qualified':False,'full_SOURCE_admission':False,'whole_pytorch_rewrite_complete':False}
    return report, first
