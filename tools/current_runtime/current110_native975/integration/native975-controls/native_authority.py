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
    spec=expected['numerical_binding']
    need(type(spec)is dict and set(spec)=={'schema','admission','source_lock'}
         and spec['schema']=='r54.logical-not.current-native975-source65-machine-binding.v1',
         'closed independent current numerical source65/machine declaration')
    actual=spec['admission'];lock=spec['source_lock']
    need(type(actual)is dict and type(lock)is dict,
         'genuine current65 and full64 proof remain unbound')
    watched={}
    def read(row):
        need(type(row)is dict and set(row)=={'path','bytes','sha256'}
             and Path(row['path']).is_absolute(),'whole exact current authority row')
        raw=strict.read(row['path'],row)
        need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'whole exact current authority bytes')
        need(row['path']not in watched or watched[row['path']]==row,
             'one full identity per original/current input')
        watched[row['path']]=dict(row);return raw
    def parse(raw):
        def pairs(items):
            result={}
            for key,value in items:
                need(key not in result,'no duplicate evidence field');result[key]=value
            return result
        return json.loads(raw,object_pairs_hook=pairs)
    admission_raw=strict.read(Path(controls)/'NUMERIC_ACTUAL_ADMISSION.py')
    need(pin(admission_raw)=={'bytes':19560,'sha256':'8dedd359a83d51926dcaae4b12608d922cc1dbdb71c446444bb31ac02b810c65'},
         'entire separately proved numerical admission')
    scope=dict(__name__='_logical_not_complete_native975_admission',
        __file__=str(Path(controls)/'NUMERIC_ACTUAL_ADMISSION.py'),need=need,pin=pin,parse=parse,enc=encode,Path=Path)
    exec(compile(admission_raw,scope['__file__'],'exec',dont_inherit=True,optimize=0),scope)
    plan=parse(strict.read(Path(controls)/'FIXED_PLAN.json'))
    need(actual['cold_report']==request['supervised_report']
         and actual['build']==request['build_report']and actual['native']==request['native']
         and lock['counts']==expected['counts']and lock['limits']==expected['limits']
         and lock['required_functions']==expected['required_functions'],
         'one complete current physical endpoint and semantic function set')
    index=parse(read(actual['source_index']))
    admission_request=dict(ready=True,admission=actual,source_index=actual['source_index'],
        build_report=actual['cold_report'],native=actual['native'],base_clients=index['client14'])
    admission=scope['admit_numeric'](read,admission_request,lock,actual,plan)
    need(admission['units_decoded']==64 and admission['processes']==65
         and admission['native_execution']is False and admission['numerical_qualification']is None,
         'complete physical proof is separate from numerical execution')
    cold_raw=read(actual['cold']['request']);cold=parse(cold_raw)
    need(cold['ready']is True and cold['qualification']is None
         and cold['full_SOURCE_admission']is None
         and cold['candidate']==request['candidate']
         and cold['composition_index']==request['source_index']
         and cold['source_index']==actual['source_index']
         and cold['source_preparation_report']==actual['source_report']
         and cold['limits']==expected['limits']==frozen['limits']and len(cold['limits'])==14,
         'same complete110 and all original14 bounds in the real current cold invocation')
    flat={prefix+name:{k:row[k]for k in('bytes','sha256')}
        for group,prefix in [('source82','source82/'),('client14','client14/'),('canonical_client14','canonical-client14/')]
        for name,row in index[group].items()}
    composition=parse(read(request['source_index']))
    need(flat==expected['files']==composition['files']and len(flat)==110
         and composition['limits']==frozen['limits'],
         'whole110 canonical and original flat composition relationship')
    authority_raw=read(cold['tool_authority_module'])
    need(pin(authority_raw)=={'bytes':33024,'sha256':'fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422'},
         'entire existing four-tool/fresh-image authority module')
    TB=types.ModuleType('_logical_not_complete_current_tool_authority')
    TB.__file__=cold['tool_authority_module']['path']
    exec(compile(authority_raw,TB.__file__,'exec',dont_inherit=True,optimize=0),TB.__dict__)
    authority=TB.verify(read,cold['tool_authority'])
    need(authority['candidate']==cold['linker']
         and {k:cold['linker'][k]for k in('bytes','sha256')}==NEW_LINKER,
         'full actual53/four-process page-stack linker authority')
    def actual_record(name,value,row):
        want=dict(path=cold['output']+'/'+name,**pin(encode(value)))
        need(row==want and read(row)==encode(value),
             'complete original current cold relation freshly reconstructed: '+name)
    actual_record('COMPLETE_ACTUAL_LINKER_AUTHORITY.json',authority,supervised['actual_linker_authority'])
    original_builder=read(index['source82']['tools/current_runtime/build.py'])
    original_inspector=read(index['source82']['tools/stack_budget/inspect_stack.py'])
    builder_raw,builder_relation=TB.builder_relation(read,cold,original_builder,original_inspector)
    actual_record('COMPLETE_EXECUTED_BUILDER_RELATION.json',builder_relation,supervised['executed_builder_relation'])
    need(supervised['executed_builder']==cold['derived_builder']
         and supervised['all_original_builder_algorithms_unchanged']is True,
         'all actual compiler/builder algorithms with explicit one-constant tool binding')
    build=parse(read(request['build_report']));image=read(request['native'])
    image_relation=TB.fresh_image_stack(read,cold,image,
        build['stack']['maximum_path_bytes'],build['stack']['required_stack_bytes'])
    actual_record('COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json',image_relation,
                  supervised['complete_current_image_startup_stack'])
    need(image_relation['current_native']==pin(image)
         and image_relation['whole_actual_HIA_header_executed']is True
         and image_relation['complete64_machine_replay_required']is True
         and supervised['old_object_equality_required']is False
         and supervised['old_native_equality_required']is False
         and supervised['prior_native_execution_qualification_inherited']is False
         and supervised['original_24MiB_test_unchanged']is True,
         'new source gets its own actual64 and header, without prior image/object qualification')
    source_rows={cold['derived_builder']['path']:dict(logical_source='source82/tools/current_runtime/build.py',original_identity=pin(original_builder),executed_identity=pin(builder_raw)),
        cold['derived_inspector']['path']:dict(logical_source='source82/tools/stack_budget/inspect_stack.py',original_identity=pin(original_inspector),executed_identity=pin(original_inspector))}
    tool_rows={cold['compiler']['path']:dict(logical_tool='stack-module-compiler',identity={k:cold['compiler'][k]for k in('bytes','sha256')}),
        cold['linker']['path']:dict(logical_tool='stack-linker-session',identity={k:cold['linker'][k]for k in('bytes','sha256')})}
    need(len(source_rows)==2 and len(tool_rows)==2 and not set(source_rows)&set(tool_rows),
         'four distinct full executed source and tool inputs')
    manifest=parse(read(index['source82']['tools/current_runtime/source/manifest.json']))
    source_names={'tools/current_runtime/source/manifest.json','tools/current_runtime/source/runtime.hepta',
                  *('tools/current_runtime/source/'+u['path']for u in manifest['units'])}
    need(len(source_names)==66 and len(manifest['units'])==64,'all66 actual compiler source inputs')
    inputs={index['source82'][name]['path']:{k:index['source82'][name][k]for k in('bytes','sha256')}for name in source_names}
    for row in (cold['derived_builder'],cold['derived_inspector'],cold['compiler'],cold['linker']):
        need(row['path']not in inputs,'distinct actual tool/source input');inputs[row['path']]={k:row[k]for k in('bytes','sha256')}
    need(build['inputs']==inputs and len(inputs)==70,'all70 real source/tool input paths')
    for path,identity in inputs.items():read(dict(path=path,**identity))
    verifier_raw=strict.read(Path(verifier.__file__))
    derived,new_frozen,derivation=derive_build(strict,verifier,verifier_raw,frozen,frozen_raw,source_rows,tool_rows)
    def final_read():
        for row in list(watched.values()):read(row)
    final_read()
    relation=dict(schema='r54.logical-not.current-native975-complete-build-relation.v1',
        actual_source65_machine=admission,actual53_authority=supervised['actual_linker_authority'],
        whole_builder_relation=supervised['executed_builder_relation'],
        whole_current_image_relation=supervised['complete_current_image_startup_stack'],
        image_relation=image_relation,verifier_derivation=derivation,
        full_original_input_rows=list(watched.values()),original24MiB_resource_test_preserved=True,
        old_native_or_object_qualification_inherited=False,native_executed=False,numerical_qualification=None)
    return dict(build=derived,frozen=new_frozen,relation=relation,final_read=final_read)
