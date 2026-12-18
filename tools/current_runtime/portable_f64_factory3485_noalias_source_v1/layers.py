"""Execute and independently replay the complete final FE and argument layers.

This module reconstructs source-only evidence. It grants no cold or numerical
qualification. All original producer and control functions execute in full.
"""
from pathlib import Path
import re
import sys
import types


def number(K,value,expected,label):
    K.need(type(value) is int and value==expected,label)


def interpreter(K):
    path=Path('/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12')
    K.need(sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16)
        and sys.executable==str(path) and path.resolve(strict=True)==path,
        'the explicit actual CPython3.12.16 source executable and canonical alias')
    K.read(path,{'bytes':13363368,'sha256':'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'},0o755)
    return 'original312'


def inverse(K,basis,derived,proof):
    K.need(K.same(K.pin(basis),proof['original']) and K.same(K.pin(derived),proof['derived']),
           'both complete inverse endpoints')
    raw=derived
    for row in reversed(proof['edits']):
        i=row['offset'];old=row['before'].encode();new=row['after'].encode()
        K.need(type(i) is int and i>=0 and raw[i:i+len(new)]==new,'exact inverse span')
        raw=raw[:i]+old+raw[i+len(new):]
    K.need(raw==basis and proof['whole_inverse'] is True,'complete original source inverse')
    return proof


def supervisor(K):
    here=Path(__file__).resolve().parent
    inverse(K,K.read(here/'basis-factory-common.py')[0],K.read(here/'source_stage.py')[0],
            K.parse_json(K.read(here/'stage-inverse.json')[0]))
    return K.load(here/'source_stage.py','_final3485_bounded_original_source_stage')


def final_fe(C,K,out,prepare=False):
    """Bind the original FE reader to the final whole source by two literals.

    All actual FE99 predicates remain the same complete functions. The final
    command_argument change is admitted separately by its original producer.
    """
    original=out/'fe-producer';target=out/'final-fe-producer'
    originals=C.files(K,original,'fe',True)
    before=K.read(original/'fe_domain.py',originals['fe_domain.py'],0o644)[0]
    replacements=[(C.FE['sha256'].encode(),C.SOURCE['sha256'].encode()),
                  (str(C.FE['bytes']).encode(),str(C.SOURCE['bytes']).encode())]
    after=before;edits=[]
    for old,new in replacements:
        K.need(after.count(old)==1,'one complete final FE source literal')
        i=after.index(old);edits.append(dict(offset=i,before=old.decode(),after=new.decode()))
        after=after[:i]+new+after[i+len(old):]
    proof=dict(schema='heptatorch.final3485.FE-reader-complete-source-inverse.v1',
        original=K.pin(before),derived=K.pin(after),edits=edits,whole_inverse=True,
        original_FE_predicate_functions_unchanged=True,native_qualified=False)
    inverse(K,before,after,proof)
    if prepare:
        K.need(not target.exists() and not target.is_symlink(),'fresh final FE reader')
        target.mkdir()
        for name,row in originals.items():
            K.save(target/name,after if name=='fe_domain.py' else K.read(Path(row['path']),row,0o644)[0])
        K.save(out/'final-fe-reader-inverse.json',proof)
    rows=K.census(target);K.need(set(rows)==set(originals),'all thirty-three final FE source files')
    for name,row in rows.items():
        actual=K.read(target/name,row,0o644)[0]
        expected=after if name=='fe_domain.py' else K.read(original/name,originals[name],0o644)[0]
        K.need(actual==expected,'all final FE reader source bytes')
    K.need(K.same(K.parse_json(K.read(out/'final-fe-reader-inverse.json')[0]),proof),
           'complete final FE reader derivation')
    return dict(proof=proof,original_inputs=originals,derived_inputs=rows)


def control_order(C,K,out,prepare=False):
    module=K.load(Path(__file__).resolve().parent/'control_order.py','_final3485_explicit_control_DFS_order')
    return module.derive(C,K,out,prepare=prepare)


def specifications(C,K,out,python):
    flags=[python,'-I','-S','-B'];f=out/'fe-producer';b=out/'fe-basis'
    factory=out/'factory-original/source-output/aggregate.hepta'
    fe=out/'fe-output/source.hepta';argument_result=out/'argument-output/aggregate.hepta';entry_result=out/'entry-output/aggregate.hepta';final=out/'source-output/aggregate.hepta'
    noalias=K.load(Path(__file__).resolve().parent/'noalias_layer.py','_noalias3485_declared_outputs')
    original=interpreter(K)=='original312'
    argument=out/'argument-producer/source.py' if original else out/'compatibility/derived/producer/source.py'
    controls=out/'argument-controls/controls.py' if original else out/'compatibility/derived/tests/controls.py'
    domain=['--canonical',str(b/'canonical800.hepta'),'--support',str(b/'rng03.hepta'),
            '--contract',str(b/'half_addsub_fe_owner_contract.json'),
            '--tombstone',str(b/'half_addsub_fe_tombstone_contract.json')]
    def row(script,args,output,files,kind):
        return dict(argv=[*flags,str(script),*args,'--output',str(output)],
                    output=str(output),files=sorted(files),kind=kind)
    return {
      'fe-source':row(f/'candidate.py',['--source',str(factory)],out/'fe-output',{'source.hepta','source.json'},'fe-producer'),
      'fe-relations':row(f/'candidate_relations.py',['--basis',str(factory),'--candidate',str(fe)],out/'fe-relations/report.json',{'report.json'},'fe-relations'),
      'fe-domain':row(f/'fe_domain.py',['--source',str(fe),*domain],out/'fe-domain/report.json',{'report.json'},'fe-domain'),
      'fe-controls':row(out/'ordered-fe-controls-producer/controls.py',['--basis',str(factory),'--candidate',str(fe),*domain,'--original-fe',str(b/'fe_domain.py')],out/'fe-controls/report.json',{'report.json'},'fe-controls'),
      'argument-version':row(out/'compatibility-producer/prepare.py',
          ['--original-package',str(out/'argument-producer'),'--original-controls',str(out/'argument-controls/controls.py'),
           '--expected-lock-sha256',C.COMPATIBILITY_LOCK],out/'compatibility',set(),'compatibility'),
      'argument-source':row(argument,['--parent',str(fe)],out/'argument-output',{'aggregate.hepta','report.json'},'argument-source'),
      'argument-controls':row(controls,['--producer',str(argument),'--parent',str(fe),'--candidate',str(argument_result)],
          out/'argument-controls-output',{'report.json'},'argument-controls'),
      'entry-source':row(out/'entry-producer/source.py',['--parent',str(argument_result)],out/'entry-output',{'parent8c029.hepta','aggregate.hepta','parent8c029.hepta.gz','aggregate.hepta.gz','entry-parameters.json','function-provenance.json','report.json'},'entry-source'),
      'noalias-source':row(out/'noalias-producer/source.py',['--parent',str(entry_result)],out/'source-output',noalias.SOURCE_FILES,'noalias-source'),
      'noalias-controls':row(out/'noalias-producer/controls.py',['--producer',str(out/'noalias-producer/source.py'),'--parent',str(entry_result),'--candidate',str(final)],out/'noalias-controls-output',noalias.CONTROL_FILES,'noalias-controls'),
      'final-fe-domain':row(out/'final-fe-producer/fe_domain.py',['--source',str(final),*domain],out/'final-fe-domain/report.json',{'report.json'},'fe-domain'),
    }


def run(C,K,F,out,cwd):
    runner=supervisor(K);stages={}
    for name,spec in specifications(C,K,out,sys.executable).items():
        stages[name]=runner.stage(K,spec['argv'],cwd,out/'processes'/name)
    return stages


def compatibility(C,K,out):
    C.files(K,out/'compatibility-producer','compatibility',True)
    M=K.load(out/'compatibility-producer/prepare.py','_final3485_complete_version_only_readback')
    raw=K.read(out/'compatibility/report.json',mode=0o644)[0]
    args=types.SimpleNamespace(original_package=out/'argument-producer',original_controls=out/'argument-controls/controls.py',
        expected_lock_sha256=C.COMPATIBILITY_LOCK,output=out/'compatibility',verify=True,
        expected_report_sha256=K.pin(raw)['sha256'])
    result=M.prepare(args)
    K.need(result['status']=='PASS_COMPLETE_ARGUMENT_VERSION_DERIVATION_REPLAY_ONLY',
           'all thirteen original and derived version-only files')
    return result


def script_pin(C,K,out,name,spec,version):
    path=Path(spec['argv'][4])
    if name.startswith('noalias-'):return C.fixed(K)['groups']['noalias'][path.name]
    if name=='entry-source':return C.fixed(K)['groups']['entry'][path.name]
    if name=='final-fe-domain':return final_fe(C,K,out)['derived_inputs']['fe_domain.py']
    if name=='fe-controls':return control_order(C,K,out)['derived_inputs'][path.name]
    if name.startswith('fe-'):return C.fixed(K)['groups']['fe'][path.name]
    if interpreter(K)=='original312':
        group='argument_controls' if name=='argument-controls' else 'argument'
        return C.fixed(K)['groups'][group][path.name]
    key='tests/controls.py' if name=='argument-controls' else 'producer/source.py'
    return version['complete_result']['complete_derived_copies'][key]


def replay(C,K,out,python):
    version=compatibility(C,K,out)
    reader=K.load(Path(__file__).resolve().parent/'final_replay.py','_final3485_whole_original_CLI_reader')
    values={}
    for name,spec in specifications(C,K,out,python).items():
        if name=='argument-version':continue
        argv=spec['argv'];target=Path(spec['output'])
        if name.startswith('noalias-'):
            noalias_reader=K.load(Path(__file__).resolve().parent/'noalias_replay.py','_noalias3485_original_output_reader')
            values[name]=noalias_reader.execute(K,Path(argv[4]),script_pin(C,K,out,name,spec,version),argv,target,
                set(spec['files']),K.read(out/'processes'/name/'stdout',mode=0o644)[0],spec['kind'])
        elif name=='entry-source':
            entry_reader=K.load(Path(__file__).resolve().parent/'entry_replay.py','_entry3485_unchanged_CLI_output_reader')
            values[name]=entry_reader.execute(K,Path(argv[4]),script_pin(C,K,out,name,spec,version),argv,target,
                set(spec['files']),K.read(out/'processes'/name/'stdout',mode=0o644)[0])
        else:
            values[name]=reader.execute(K,Path(argv[4]),script_pin(C,K,out,name,spec,version),argv,target,
                set(spec['files']),K.read(out/'processes'/name/'stdout',mode=0o644)[0],spec['kind'])
    K.need(len(values)==10,'all ten complete original final CLI readbacks')
    return dict(original_cli_readbacks=values,complete_version_inverse=version)


def static_gate(K,report,source):
    number(K,report['functions'],3485,'all original function checks')
    K.need(report['all_function_SSA_checked'] is True and report['original_call_arity_and_DAG'] is True,
           'unchanged original SSA, arity and acyclic call graph')
    number(K,report['original_highest_SSA_limit'],2047,'original slot bound')
    number(K,report['native_block_parameter_limit'],16,'original block parameter bound')
    K.need(type(report['maximum_highest_SSA_slot']) is int and report['maximum_highest_SSA_slot']<=2047,
           'entire source respects original slot limit')
    K.need(K.same(report['whole_source'],source) and report['native_or_Torch_executed'] is False,
           'complete source checked without native execution')


def fe_domain(K,report,source):
    for key,n in [('selected_functions',99),('aggregate_functions',97),('linked_support_functions',2),
                  ('actual_functions',3485),('canonical_functions',800)]:number(K,report[key],n,key)
    K.need(report['actual_source_sha256']==source['sha256'] and len(report['unchanged_actual_body_sha256'])==88
        and len(report['changed_actual_body_identities'])==9,'original FE99 complete source domain')
    actual=report['actual_FE_domain']
    number(K,actual['complete_guard_cases'],380,'all original FE cases')
    number(K,actual['total_completed_leaves'],524,'all original completed FE leaves')
    for key in ('unknown_names_discarded','historical_bodies_substituted_for_actual_bodies',
                'native_execution_performed','Torch_executed','numerical_qualification_transferred'):
        K.need(report[key] is False,'original complete FE scope '+key)


def body_chain(C,K,out,factory):
    parser=K.load(out/'fe-producer/basis-factory-source.py','_entry3485_original_complete_function_parser')
    raw=[K.read(out/p,w,0o644)[0] for p,w in [
        ('factory-original/source-output/aggregate.hepta',C.FACTORY),('fe-output/source.hepta',C.FE),
        ('argument-output/aggregate.hepta',C.ARGUMENT),('entry-output/aggregate.hepta',C.ENTRY),('source-output/aggregate.hepta',C.SOURCE)]]
    bodies=[parser.functions(b) for b in raw]
    K.need(list(bodies[0])==list(bodies[1])==list(bodies[2])==list(bodies[3])==list(bodies[4]) and len(bodies[0])==3485,
           'all five complete ordered function inventories')
    changed_fe=[n for n in bodies[0] if bodies[0][n]!=bodies[1][n]]
    manifest=K.parse_json(K.read(out/'fe-producer/candidate.json')[0])
    K.need(set(changed_fe)=={r['function'] for r in manifest['patches']} and len(changed_fe)==8,
           'exact eight whole FE functions')
    K.need([n for n in bodies[1] if bodies[1][n]!=bodies[2][n]]==['command_argument'],
           'exact one original argument function')
    M=K.load(out/'entry-producer/source.py','_entry3485_complete_block_preserving_inverse')
    N=K.load(out/'noalias-producer/source.py','_noalias3485_complete_command_inverse')
    noalias_parent,noalias_inverse=N.inverse(raw[4]);noalias_candidate,noalias_forward=N.transform(raw[3])
    K.need(noalias_parent==raw[3] and noalias_candidate==raw[4]
        and [n for n in bodies[3] if bodies[3][n]!=bodies[4][n]]==['command'],
        'entire one-command noalias forward and inverse and all other 3484 functions')
    recovered,entry_inverse=M.inverse(noalias_parent)
    reproduced,entry_forward=M.transform(raw[2])
    K.need(recovered==raw[2] and reproduced==raw[3],'both complete original eight-header directions')
    changed_headers=[n for n in bodies[2] if bodies[2][n]!=bodies[3][n]]
    K.need(tuple(changed_headers)==M.CHANGED and len(changed_headers)==8,
           'exact eight new formal parameter headers')
    K.need(all(bodies[2][n].split(b'\n',1)[1]==bodies[3][n].split(b'\n',1)[1] for n in bodies[2]),
           'every complete block body, instruction and call remains byte-identical')
    for origin,destination,names in [(bodies[1],bodies[2],['command_argument']),
                                   (bodies[0],bodies[1],list(reversed(changed_fe)))]:
        for name in names:
            K.need(recovered.count(destination[name])==1,'unique whole reverse function')
            recovered=recovered.replace(destination[name],origin[name],1)
    K.need(recovered==raw[0],'entire repaired source inverses to all original factory bytes')
    inherited=factory['complete_factory']['inherited_all193_complete_bodies']
    K.need(len(inherited)==193,'all original Int64 admission callees')
    for row in inherited:
        n=row['name'];K.need(all(bodies[0][n]==b[n] for b in bodies[1:]) and
            K.same(parser.pin(bodies[4][n]),row['pin']),'each inherited complete body unchanged')
    provenance={n:dict(parser.pin(b),callees=sorted(set(x.decode() for x in
        re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',b))),
        factory_unchanged=bodies[0][n]==b) for n,b in bodies[4].items()}
    return dict(whole_final_to_factory_inverse=True,exact_FE_changed_functions=changed_fe,
        exact_argument_changed_functions=['command_argument'],exact_entry_header_changes=changed_headers,
        complete_entry_forward=entry_forward,complete_entry_inverse=entry_inverse,
        complete_noalias_forward=noalias_forward,complete_noalias_inverse=noalias_inverse,exact_noalias_changed_functions=['command'],
        all3485_complete_block_bodies_unchanged_by_entry_layer=True,
        all193_original_bodies=inherited,all3485_complete_function_provenance=provenance)


def complete(C,K,out,factory):
    specs=specifications(C,K,out,sys.executable);censuses={};reports={}
    for name,spec in specs.items():
        if name=='argument-version':continue
        target=Path(spec['output']);directory=target if spec['kind'] in ('fe-producer','argument-source','argument-controls','entry-source','noalias-source','noalias-controls') else target.parent
        rows=K.census(directory);K.need(set(rows)==set(spec['files']),'complete CLI output population '+name)
        for row in rows.values():K.need(row['mode']==0o644,'original output creation mode644')
        censuses[name]=rows
        report='source.json' if name=='fe-source' else 'report.json'
        reports[name]=K.parse_json(K.read(directory/report,mode=0o644)[0])
    f=reports['fe-source']
    K.need(f['status']=='PASS_COMPLETE_SOURCE_DERIVATION_AND_ORIGINAL_STATIC_GATES_ONLY'
        and f['complete_forward_and_inverse'] is True and f['complete_ordered_function_census_preserved'] is True,
        'whole original FE source inverse')
    number(K,f['unchanged_functions'],3477,'all unmodified FE function bodies')
    static_gate(K,f['original_static_gates'],C.FE)
    r=reports['fe-relations']
    K.need(r['status']=='PASS_GENERIC_GC_SOURCE_RELATIONS_ONLY' and r['basis_sha256']==C.FACTORY['sha256']
        and r['candidate_sha256']==C.FE['sha256'] and r['unknown_names_discarded'] is False,
        'complete generic FE source relations')
    number(K,r['full_gc_return_relation']['case_count'],152,'all generic GC return cases')
    number(K,r['six_half_gc_guard_reorderings']['case_count'],48,'all Half reorder cases')
    fe_domain(K,reports['fe-domain'],C.FE);fe_domain(K,reports['final-fe-domain'],C.SOURCE)
    f=reports['fe-controls']
    K.need(f['status']=='PASS_SOURCE_REJECTION_CONTROLS_ONLY' and f['all_negative_controls_rejected'] is True,
        'all original FE source refusals')
    number(K,f['positive_controls'],2,'both FE positive controls');number(K,f['negative_controls'],27,'all FE refusals')
    K.need(len(f['controls'])==27 and all(x['status']=='REJECTED_AS_REQUIRED' for x in f['controls']),
        'every complete original FE refusal record')
    a=reports['argument-source'];K.need(a['status']=='PASS_ORIGINAL_RANK_SOURCE_SSA_RELATIONS_ONLY'
        and a['all_inputs_unchanged'] is True,'whole original argument source gate')
    static_gate(K,a['gates']['original_static_gates'],C.ARGUMENT)
    rel=a['gates']['original_rank_relations']
    number(K,rel['original_graph_rank_requirement']['complete_cases'],36,'all graph rank return cases')
    number(K,rel['actual_rank_prefix']['complete_cases'],4,'all actual rank prefix cells')
    a=reports['argument-controls'];K.need(a['status']=='PASS_SOURCE_RELATIONS_AND_SEMANTIC_CONTROLS_ONLY'
        and a['all_inputs_unchanged'] is True,'complete original argument controls')
    for name,want in [('positive_cases',1),('semantic_refusals',18),('whole_parent_refusals',2)]:number(K,a[name],want,name)
    K.need(len(a['complete_semantic_cases'])==18 and len(a['whole_parent_cases'])==2
        and all(x['rejected'] is True for x in a['complete_semantic_cases']+a['whole_parent_cases']),
        'every original argument semantic and whole-parent refusal')
    for name in ('argument-source','argument-controls'):
        for flag in ('native_executed','Torch_executed','full_original35_qualified'):
            K.need(reports[name][flag] is False,'original argument source-only scope')
    for name in ('fe-source','fe-relations','fe-controls'):
        for flag in ('native_execution_performed','Torch_executed'):
            K.need(reports[name][flag] is False,'original FE source-only scope')
    E=K.load(Path(__file__).resolve().parent/'entry_layer.py','_entry3485_complete_original_entry_proof')
    entry=E.complete(C,K,out,reports['entry-source'])
    N=K.load(Path(__file__).resolve().parent/'noalias_layer.py','_noalias3485_complete_original_source_relation')
    noalias=N.complete(C,K,out,reports['noalias-source'],reports['noalias-controls'])
    return dict(complete_original_reports=reports,whole_original_output_censuses=censuses,complete_original_entry_source=entry,complete_original_noalias_source=noalias,
        complete_FE_control_order_inverse=control_order(C,K,out),
        complete_version_inverse=compatibility(C,K,out),complete_final_FE_reader=final_fe(C,K,out),
        complete_source_body_chain=body_chain(C,K,out,factory),native_or_Torch_executed=False,
        numerical_or_historical_qualification_transferred=False)
