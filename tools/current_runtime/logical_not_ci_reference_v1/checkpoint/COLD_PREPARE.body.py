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
