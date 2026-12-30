"""Explicit physical builder/tool binding for unchanged numerical populations.

The original full build verifier remains present and unmodified. A separately
proved derivative changes only classification of two physical execution-source
paths and the actual linker path; every other build predicate remains exact.
"""
import ast,copy,json,types,zlib
from pathlib import Path
ORIGINAL_BUILD_BODY = {"bytes":7273,"sha256":"7d2d7abb07d434da5dc3a58c31a81a5d9c13cf931dae901c868691f474deb6c5"}
ORIGINAL_VERIFIER = {"bytes":15075,"sha256":"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f"}
OLD_LINKER = {"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}
NEW_LINKER = {"bytes":450560,"sha256":"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"}
TOOL_AUTHORITY = {"bytes":20481,"sha256":"1971fbc54ae766746193185804252348595e5598c5c066f96250361e63b88148"}
def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole_function(raw,name):
    text=raw.decode()
    nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name]
    if len(nodes)!=1:raise AssertionError('one complete original function')
    return ast.get_source_segment(text,nodes[0]).encode()
def derive_build(strict,verifier,verifier_raw,frozen,frozen_raw,source_rows,tool_rows):
    need,pin=strict.need,strict.pin
    need(pin(verifier_raw)==ORIGINAL_VERIFIER,'entire original15075 build verifier unchanged')
    before=whole_function(verifier_raw,'build')
    need(pin(before)==ORIGINAL_BUILD_BODY,'entire original7273 generic build function')
    need(frozen_raw==encode(frozen)and frozen['toolchain']['stack-linker-session']==OLD_LINKER,
         'whole original frozen declarations and prior tool identity retained')
    need(len(source_rows)==2 and {r['logical_source']for r in source_rows.values()}=={
        'source82/tools/current_runtime/build.py','source82/tools/stack_budget/inspect_stack.py'},
         'exact two separately proved execution-source positions')
    need(len(tool_rows)==2 and {r['logical_tool']for r in tool_rows.values()}=={
        'stack-module-compiler','stack-linker-session'},'exact two actually observed tool positions')
    new_frozen=copy.deepcopy(frozen)
    new_frozen['toolchain']['stack-linker-session']=dict(NEW_LINKER)
    for row in tool_rows.values():
        need(row['identity']==new_frozen['toolchain'][row['logical_tool']],
             'only explicitly proved linker identity differs from the original frozen tools')
    old='''        if "/source82/" in name:
            relative = "source82/" + name.rsplit("/source82/", 1)[1]
'''
    new='''        if name in PAGE_STACK_PHYSICAL_SOURCE_ROWS:
            mapped = PAGE_STACK_PHYSICAL_SOURCE_ROWS[name]
            relative = mapped["logical_source"]
            C.need(relative in required_source_inputs and identity == mapped["executed_identity"]
                   and files[relative] == mapped["original_identity"],
                   "exact separately proved physical execution-source binding")
            C.need(relative not in observed_source_inputs, "duplicate source input")
            observed_source_inputs[relative] = identity
        elif "/source82/" in name:
            relative = "source82/" + name.rsplit("/source82/", 1)[1]
'''
    old_tool='''            tool = Path(name).name
            C.need(tool in frozen["toolchain"] and identity == frozen["toolchain"][tool],
'''
    new_tool='''            C.need(name in PAGE_STACK_PHYSICAL_TOOL_ROWS,
                   "actual tool input is one of the two exact complete authority paths")
            mapped = PAGE_STACK_PHYSICAL_TOOL_ROWS[name]
            tool = mapped["logical_tool"]
            C.need(identity == mapped["identity"], "actual physical tool row has its complete pin")
            C.need(tool in frozen["toolchain"] and identity == frozen["toolchain"][tool],
'''
    after=before;edits=[]
    for label,a,b in [('two exact physical execution sources',old.encode(),new.encode()),
                      ('two exact actual tool paths',old_tool.encode(),new_tool.encode())]:
        need(after.count(a)==1,'one exact full function edit: '+label)
        at=after.index(a);out=after[:at]+b+after[at+len(a):]
        edits.append(dict(label=label,offset=at,before=pin(after),after=pin(out),removed=a.decode(),inserted=b.decode()))
        after=out
    inverse=after
    for row in reversed(edits):
        a,b=row['removed'].encode(),row['inserted'].encode();at=row['offset']
        need(pin(inverse)==row['after']and inverse[at:at+len(b)]==b,'complete reverse derivative input')
        inverse=inverse[:at]+a+inverse[at+len(b):]
        need(pin(inverse)==row['before'],'complete reverse derivative output')
    need(inverse==before,'every original build function byte restored')
    namespace=dict(verifier.build.__globals__)
    need('PAGE_STACK_PHYSICAL_SOURCE_ROWS'not in namespace and 'PAGE_STACK_PHYSICAL_TOOL_ROWS'not in namespace,
         'two explicit new binding globals do not replace existing globals')
    namespace['PAGE_STACK_PHYSICAL_SOURCE_ROWS']=copy.deepcopy(source_rows)
    namespace['PAGE_STACK_PHYSICAL_TOOL_ROWS']=copy.deepcopy(tool_rows)
    exec(compile(after,str(Path(verifier.__file__))+'#explicit-page-stack-physical-binding','exec'),namespace)
    derived=namespace['build']
    need(all(namespace[k]is v for k,v in verifier.build.__globals__.items()if k!='build'),
         'all original build verifier globals remain identical')
    need(verifier.build.__globals__['build']is verifier.build,
         'original module build function remains untouched')
    proof=dict(schema='r54.page-stack.numeric-complete-build-derivation.v1',
         original_verifier=pin(verifier_raw),before=dict(**pin(before),whole_utf8=before.decode()),
         after=dict(**pin(after),whole_utf8=after.decode()),edits=edits,
         original_frozen=dict(**pin(frozen_raw),whole_utf8=frozen_raw.decode()),
         derived_frozen=dict(**pin(encode(new_frozen)),whole_utf8=encode(new_frozen).decode()),
         frozen_changed_leaves=[dict(path=['toolchain','stack-linker-session','sha256'],before=OLD_LINKER['sha256'],after=NEW_LINKER['sha256'])],
         original_build_function_untouched=True,all_original_globals_identical=True,
         exact_physical_source_rows=source_rows,exact_physical_tool_rows=tool_rows,
         all64_65_70_14_and_whole_objects_EOF_stack_predicates_retained=True,
         native_execution=False,numerical_qualification=None)
    return derived,new_frozen,proof

def prepare(strict,repository,controls,expected,request,supervised,verifier,frozen,frozen_raw):
    need,pin=strict.need,strict.pin
    spec=expected['page_stack_binding']
    need(type(spec)is dict and set(spec)=={'schema','cold_request','canonical_source_index','machine_report','machine_proof'}
         and spec['schema']=='r54.page-stack.numerical-executed-toolchain-binding.v1',
         'closed explicit genuine page-stack numerical binding')
    watched={}
    def read(row):
        need(type(row)is dict and set(row)=={'path','bytes','sha256'}and Path(row['path']).is_absolute(),
             'complete exact authority input row')
        raw=strict.read(row['path'],row)
        need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'whole explicit physical authority input')
        need(row['path']not in watched or watched[row['path']]==row,'one identity for each full input')
        watched[row['path']]=dict(row);return raw
    cold_raw=read(spec['cold_request']);cold=json.loads(cold_raw)
    need(cold['schema']=='r54.page-stack.complete110.supervised-original65-request.v1'
         and cold['ready']is True and cold['qualification']is None and cold['full_SOURCE_admission']is None,
         'new explicit cold request without inherited qualification')
    need(cold['candidate']==request['candidate']and cold['composition_index']==request['source_index']
         and cold['source_index']==spec['canonical_source_index']
         and cold['limits']==expected['limits']==frozen['limits']and len(cold['limits'])==14,
         'same complete110 and all original build limits')
    index=json.loads(read(spec['canonical_source_index']))
    flat={prefix+name:{k:row[k]for k in('bytes','sha256')}
        for group,prefix in [('source82','source82/'),('client14','client14/'),('canonical_client14','canonical-client14/')]
        for name,row in index[group].items()}
    need(flat==expected['files']and len(flat)==110,'whole original110 canonical and composition relationship')
    authority_raw=read(cold['tool_authority_module'])
    need(pin(authority_raw)==TOOL_AUTHORITY,'complete reviewed actual53 verifier identity')
    TB=types.ModuleType('_numeric_current_page_stack_authority');TB.__file__=cold['tool_authority_module']['path']
    exec(compile(authority_raw,TB.__file__,'exec'),TB.__dict__)
    authority=TB.verify(read,cold['tool_authority'])
    need(authority['candidate']==cold['linker']and {k:cold['linker'][k]for k in('bytes','sha256')}==NEW_LINKER,
         'fresh whole53/four-process new linker authority')
    def actual_record(name,value,row):
        want=dict(path=cold['output']+'/'+name,**pin(encode(value)))
        need(row==want and read(row)==encode(value),'complete genuine cold relation reconstructed: '+name)
    actual_record('COMPLETE_ACTUAL_LINKER_AUTHORITY.json',authority,supervised['actual_linker_authority'])
    original_builder=read(index['source82']['tools/current_runtime/build.py'])
    original_inspector=read(index['source82']['tools/stack_budget/inspect_stack.py'])
    builder_raw,builder_relation=TB.builder_relation(read,cold,original_builder,original_inspector)
    actual_record('COMPLETE_EXECUTED_BUILDER_RELATION.json',builder_relation,supervised['executed_builder_relation'])
    need(supervised['schema']=='r54.page-stack.supervised-original65-build.v1'
         and supervised['executed_builder']==cold['derived_builder']
         and supervised['all_original_builder_algorithms_unchanged']is True,
         'actual original65 uses the explicit one-constant derived builder')
    build=json.loads(read(request['build_report']));prior_build=json.loads(read(cold['prior_build']))
    old_image=read(cold['prior_native']);new_image=read(request['native'])
    need(build['units']==prior_build['units']and len(build['units'])==64
         and build['stack']==prior_build['stack']and build['limits']==prior_build['limits']==frozen['limits'],
         'all64 actual compiler records and original complete stack remain identical')
    need(pin(old_image)==dict(bytes=prior_build['native_bytes'],sha256=prior_build['native_sha256'])
         and pin(new_image)==dict(bytes=build['native_bytes'],sha256=build['native_sha256']),
         'both complete original and freshly rebuilt image bytes')
    image_relation=TB.image_transition(old_image,new_image,build['stack']['maximum_path_bytes'],build['stack']['required_stack_bytes'])
    actual_record('COMPLETE_IMAGE_FOUR_IMMEDIATE_RELATION.json',image_relation,supervised['complete_image_relation'])
    need(supervised['all64_object_records_identical']is True and supervised['original_24MiB_test_unchanged']is True
         and supervised['actual_reserved_usable_stack_bytes']==image_relation['reserved_usable_bytes'],
         'the original resource-test predicate is preserved')
    machine=json.loads(read(spec['machine_report']))
    need(machine['schema']=='r54.page-stack.h-original65-all64-diagnostic-machine-readback.v1'
         and machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['units_decoded']==64
         and machine['source_index']==spec['canonical_source_index']and machine['native']==request['native']
         and machine['original65']==request['build_report']and machine['original_limits']==frozen['limits']
         and machine['all_inputs_unchanged']is True and machine['all64_call_matrices_recomputed']is True
         and machine['all64_machine_frames_decoded']is True and machine['whole_stack_longest_path_recomputed']is True
         and machine['complete_machine_proof']==spec['machine_proof'],
         'actual full64 machine evidence binds the fresh image and same complete source')
    compressed=read(spec['machine_proof']['compressed']);limit=spec['machine_proof']['decoded']['bytes']
    need(type(limit)is int and 0<limit<=16<<20,'original complete machine proof bound unchanged')
    decoder=zlib.decompressobj();raw=decoder.decompress(compressed,limit+1)
    need(len(raw)<=limit and not decoder.unconsumed_tail,'complete bounded machine stream')
    raw+=decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw)==spec['machine_proof']['decoded']
         and raw.decode().encode()==raw,'whole machine stream, full UTF8 and no trailing bytes')
    proof=json.loads(raw)
    need(proof['native']==request['native']and proof['source_index']==spec['canonical_source_index']
         and proof['original_build']==request['build_report']and len(proof['units'])==64
         and proof['page_stack_authority']['whole_image']==image_relation,
         'entire current machine evidence and newly reconstructed image relation agree')
    source_rows={cold['derived_builder']['path']:dict(logical_source='source82/tools/current_runtime/build.py',original_identity=pin(original_builder),executed_identity=pin(builder_raw)),
        cold['derived_inspector']['path']:dict(logical_source='source82/tools/stack_budget/inspect_stack.py',original_identity=pin(original_inspector),executed_identity=pin(original_inspector))}
    tool_rows={cold['compiler']['path']:dict(logical_tool='stack-module-compiler',identity={k:cold['compiler'][k]for k in('bytes','sha256')}),
        cold['linker']['path']:dict(logical_tool='stack-linker-session',identity={k:cold['linker'][k]for k in('bytes','sha256')})}
    need(len(source_rows)==2 and len(tool_rows)==2 and not set(source_rows)&set(tool_rows),
         'four distinct complete executed support and tool files')
    manifest=json.loads(read(index['source82']['tools/current_runtime/source/manifest.json']))
    source_names={'tools/current_runtime/source/manifest.json','tools/current_runtime/source/runtime.hepta',
                  *('tools/current_runtime/source/'+u['path']for u in manifest['units'])}
    need(len(source_names)==66 and len(manifest['units'])==64,'all66 actual compiler source inputs')
    actual_inputs={index['source82'][name]['path']:{k:index['source82'][name][k]for k in('bytes','sha256')}for name in source_names}
    for row in (cold['derived_builder'],cold['derived_inspector'],cold['compiler'],cold['linker']):
        need(row['path']not in actual_inputs,'distinct actual execution support or tool input')
        actual_inputs[row['path']]={k:row[k]for k in('bytes','sha256')}
    need(build['inputs']==actual_inputs and len(actual_inputs)==70,
         'exact full70 physical paths, all66 sources, two execution supports and two actual tools')
    for path,identity in build['inputs'].items():read(dict(path=path,**identity))
    verifier_raw=strict.read(Path(verifier.__file__))
    derived,new_frozen,derivation=derive_build(strict,verifier,verifier_raw,frozen,frozen_raw,source_rows,tool_rows)
    def final_read():
        for row in list(watched.values()):read(row)
    final_read()
    relation=dict(schema='r54.page-stack.numerical-complete-executed-toolchain-relation.v1',
         actual53_authority=supervised['actual_linker_authority'],whole_builder_relation=supervised['executed_builder_relation'],
         whole_image_relation=supervised['complete_image_relation'],image_relation=image_relation,
         machine_report=spec['machine_report'],machine_proof=spec['machine_proof'],
         verifier_derivation=derivation,full_original_input_rows=list(watched.values()),
         original24MiB_resource_test_preserved=True,native_executed=False,numerical_qualification=None)
    return dict(build=derived,frozen=new_frozen,relation=relation,final_read=final_read)
