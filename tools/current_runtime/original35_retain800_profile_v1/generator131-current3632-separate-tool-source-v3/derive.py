"""Whole-source-only derivation of explicit tools for the fixed3632 Generator profile."""
import ast
import hashlib
import json
from pathlib import Path

TOOL_DIRECTORY='tools/current_runtime/generator131_current3632_tools_v1'
SOURCE_GIT='9291bae7aeace834fa59bea82440377e07bd8be9'
OLD_PRODUCER='c77287ea13e98acc8b098697d5578a4df6e75b2d57b2e012aa0989ceaab7bd40'
NEW_PRODUCER='f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e'
OLD_INPUT32='897156a42208e6de7c749c7153d2f363e0b7eab2747892b330be55d8aa734091'
NEW_INPUT32='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e'

def need(ok,message):
    if not ok:raise ValueError('Generator3632 source: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ident(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def definitions(raw):
    return{n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body
           if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def edits(raw,changes,expected):
    current=raw
    ledger=[]
    for label,before,after in changes:
        before=before.encode();after=after.encode()
        need(before!=after and current.count(before)==1 and after not in current,'one complete anchor '+label)
        current=current.replace(before,after,1)
        ledger.append(dict(label=label,before=before.decode(),after=after.decode(),count=1))
    inverse=current
    for row in reversed(ledger):
        before=row['before'].encode();after=row['after'].encode()
        need(inverse.count(after)==1,'complete inverse anchor '+row['label'])
        inverse=inverse.replace(after,before,1)
    need(inverse==raw,'entire original byte inverse')
    before,after=definitions(raw),definitions(current)
    need(before.keys()==after.keys()and{name for name in before if before[name]!=after[name]}==set(expected),
         'only explicit whole function definitions change')
    return current,dict(original=ident(raw),derived=ident(current),edits=ledger,
                        changed_definitions=sorted(expected),whole_file_inverse_exact=True)

def tool_source(basis,population_pin):
    need(git(basis)==SOURCE_GIT,'complete fixed previously published tool adapter')
    changes=[]
    for line in basis.decode().splitlines(keepends=True):
        after=line.replace('generator131_full35_tools_r151_v1','generator131_current3632_tools_v1')
        after=after.replace('generator3397-original','generator3632-original').replace('current3397','current3632')
        after=after.replace(OLD_PRODUCER,NEW_PRODUCER).replace(OLD_INPUT32,NEW_INPUT32)
        if after!=line:changes.append(('explicit current3632 profile/producer/path line '+str(len(changes)+1),line,after))
    need(len(changes)==8,'exact eight whole-line source adaptations')
    current,proof=edits(basis,changes,{'_tools_portable','repository_sources'})
    current,population_binding=edits(current,[('complete explicitly derived current3632 process population reader identity',
        '"sha256": "886f0e100acc7c9e8c149e7a27cb8c70c0a121daa7760d0a966cc0d16732ec42"',
        '"sha256": "'+population_pin['sha256']+'"')],set())
    need(population_pin['bytes']==31857,'same complete independently observed process reader byte count')
    proof['edits']+=population_binding['edits'];proof['derived']=ident(current)
    node=next(n for n in ast.parse(current).body if isinstance(n,ast.Assign)
              and any(isinstance(t,ast.Name)and t.id=='NEW_TOOL_BLOCK'for t in n.targets))
    before=ast.get_source_segment(current.decode(),node)
    block=ast.literal_eval(node.value)
    suffix=("    history_path=args.repository/'tools/current_runtime/generator131_current3632_tools_v1/historical.py'\n"
        "    role_lock=json.loads(inputs.bind(history_path.with_name('tool-role-lock.json')))\n"
        "    history=loaded_module(history_path,inputs.bind(history_path,role_lock['historical_gate_sha256']),\n"
        "                          'complete_original_and_actual_generator_tool_profiles')\n"
        "    historical_tool_admission=history.admit(args.repository,candidate,build,\n"
        "        Path(role_lock['historical_tool_build']),Path(role_lock['historical_stack_build']),inputs)\n")
    current,history_binding=edits(current,[
        ('retain both complete historical and actual tool gates during every original admission',
         before,'NEW_TOOL_BLOCK = '+repr(block+suffix)),
        ('retain full historical-tool admission alongside complete new-tool admission',
         "'separate_tool_admission':tool_readback,",
         "'separate_tool_admission':tool_readback,'historical_tool_admission':historical_tool_admission,"),
    ],{'_tools_portable'})
    proof['edits']+=history_binding['edits'];proof['derived']=ident(current)
    return current,proof

def process_population(basis,image_pins):
    need(sha(basis)=='886f0e100acc7c9e8c149e7a27cb8c70c0a121daa7760d0a966cc0d16732ec42',
         'entire original independent process population reader')
    need(image_pins['preparation_report_sha256']=='2e46142af8a47b1eb778039dde34716d02e052a7a7eccf213ceaf0e82f69f8ad'
         and image_pins['probe']==dict(bytes=13357056,sha256='4b4d4ac159ac16c2ce03239ecbf4e84e98e88c95e87ce49bb973a1eee5d5a0ec')
         and image_pins['reordered']==dict(bytes=13352960,sha256='ef6be0ab8c0cf04c04e3466d20c6fdc9af853e32e715fd53a65e124d19d54648'),
         'complete actual independently built current31 probe and reordered image identities')
    return edits(basis,[
        ('actual complete current31 original probe ELF',
         'PROBE = "2f68bf2ff9457e4e4eb9324dcb6e8d59caa2dbbebae34cd38e601c8623c8d8b1"',
         'PROBE = "'+image_pins['probe']['sha256']+'"'),
        ('actual complete current31 original reordered ELF',
         'REORDER = "b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893"',
         'REORDER = "'+image_pins['reordered']['sha256']+'"'),
        ('same complete131 result under exact current3632 profile',
         'report["status"] == "PASS_CURRENT2831_GENERATOR131"',
         'report["status"] == "PASS_CURRENT3632_GENERATOR131"'),
        ('whole current3632 generated source package',
         'manifest["schema"] == "heptatorch.generator2831-original-qualification-source.v1"',
         'manifest["schema"] == "heptatorch.generator3632-original-qualification-source.v1"'),
        ('complete current3632 Tensor Owner observer binding',
         'owner.bind_profile(report["source_sha256"], report["native_sha256"], 2831)',
         'owner.bind_profile(report["source_sha256"], report["native_sha256"], 3632)'),
    ],{'readback_population'})

def candidate_sources(parent,tool_basis,helpers,historical,original_admission,image_pins):
    parent=Path(parent)
    result={'tests/'+p.relative_to(parent/'candidate-tests').as_posix():p.read_bytes()
            for p in sorted((parent/'candidate-tests').rglob('*'))if p.is_file()}
    need(len(result)==7,'all seven whole existing Owner/712 restoration source files')
    population,population_proof=process_population(helpers['process_population.py'],image_pins)
    current,tool_proof=tool_source(tool_basis,ident(population))
    result[TOOL_DIRECTORY+'/source.py']=current
    result[TOOL_DIRECTORY+'/basis-source.py']=tool_basis
    result[TOOL_DIRECTORY+'/source-inverse.json']=encoded(tool_proof)
    for name,pin in {
        'common.py':'5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4',
        'process_births.py':'1ee2500fff0c8071bd5ddfdf89d5f95ebbcd56b123aefcc33e07d0e8085f7185',
        'process_population.py':'886f0e100acc7c9e8c149e7a27cb8c70c0a121daa7760d0a966cc0d16732ec42',
    }.items():
        need(sha(helpers[name])==pin,'whole fixed original reader/process source '+name)
        result[TOOL_DIRECTORY+'/'+name]=helpers[name]
    result[TOOL_DIRECTORY+'/basis-process_population.py']=helpers['process_population.py']
    result[TOOL_DIRECTORY+'/process_population.py']=population
    result[TOOL_DIRECTORY+'/process-population-inverse.json']=encoded(population_proof)
    need(sha(original_admission)=='e1721031ba1dc3e765595d79b0b161fc020f7f056756ae28eda6301c666946e8',
         'whole original740 historical admission')
    result[TOOL_DIRECTORY+'/original-admission.py']=original_admission
    result[TOOL_DIRECTORY+'/historical.py']=historical
    result[TOOL_DIRECTORY+'/tool-role-lock.json']=encoded(dict(
        historical_entropy_report_sha256='0903f08bd4b0aafd10db2bc0b0bc48d85d3a4491001f9c2418e7e07cfa200341',
        actual_current_cold_report_sha256='54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e',
        actual_new_three_tool_report_sha256='0aa76551646122a3a9cdf46e8cc66cf794a24e0fa3f0f093b54299c1dabb699b',
        historical_entropy_sha256='761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e',
        actual_current_cold_linker_sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68',
        actual_new_entropy_sha256='02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33',
        actual_new_runtime_sha256='083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89',
        actual_new_legacy_sha256='c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb',
        historical_gate_sha256=sha(historical),
        historical_tool_build='/tmp/HeptaTorch-original35-ai395-exact-tool-chain-v1/actual-v1/entropy-build',
        historical_stack_build='/tmp/HeptaTorch-original35-ai395-exact-tool-chain-v1/actual-v1/stack-build',
        independent_current31_image_preparation=image_pins,
        original_entry_deadline_seconds=30,source_or_numeric_qualification_transferred=False))
    fixture='tests/current_runtime_generator_fixtures.py'
    before='    return output, file_modes, manifest, original_proof\n'
    after=("    import types\n"
        "    tool_path = Path(__file__).resolve().parents[1] / "+repr(TOOL_DIRECTORY+'/source.py')+"\n"
        "    tool_raw = read(tool_path, "+repr(sha(current))+", inputs)\n"
        "    tool_source = types.ModuleType('explicit_current3632_separate_generator_tools')\n"
        "    tool_source.__file__ = str(tool_path)\n"
        "    exec(compile(tool_raw, str(tool_path), 'exec', dont_inherit=True, optimize=0), tool_source.__dict__)\n"
        "    output, file_modes, manifest = tool_source.portable(output, file_modes, manifest,\n"
        "        bind=lambda path, expected: read(path, expected, inputs))\n"+before)
    result[fixture],fixture_proof=edits(result[fixture],[('complete independent tool overlay after original complete3632/Owner/source proof',before,after)],{'successor_qualifier'})
    reader='tests/current_runtime_generator131.py'
    raw=(parent/'basis-current-generator131-reader.py').read_bytes()
    need(sha(raw)=='b0d38995b732b54c819733edcbbd5939e8449862661f598338c052e60f2b6d1f','complete original current3632 evidence reader')
    result[reader],reader_proof=edits(raw,[('same separately admitted actual entropy tool in complete process inventory',
        "tools[str((build / 'toolchain/stack-linker-session').resolve())] = admission.LINKER",
        "tools[str((stack_build / 'native/stack-linker-entropy').resolve())] = admission.LINKER")],{'verify_current_object_links'})
    need(len(result)==19,'exact19 installed files: three explicit observer replacements and sixteen additions')
    return result,dict(schema='heptatorch.generator131.current3632-complete-tool-source-inverse.v1',
        tool_adapter=tool_proof,fixture=fixture_proof,reader=reader_proof,process_population=population_proof,
        original131_case_bodies_expectations_and_controls_unchanged=True,
        complete_owner_and_original712_inverse_preserved=True,
        original_current31_cold_products_unchanged=True,
        original_entry_deadline_seconds=30,native_or_Torch_executed=False,
        old_runtime_qualification_transferred=False,full_pytorch_rewrite_complete=False)
