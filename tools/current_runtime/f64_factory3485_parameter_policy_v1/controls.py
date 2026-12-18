"""Finite source-only controls for actual final3485 opcode125/127 admission."""
import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
import traceback

HERE=Path(__file__).resolve().parent
READER={"bytes":37810,"sha256":"226fd28d5b4961d4001f3b80aa5a66832a8e7ba0d0a287b3efc59c93c76642c3"}


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(source_path,canonical_path,repository):
    m=load(HERE/"source_policy.py","_parameter_policy_control_reader")
    m.need(m.pin(m.read(HERE/"source_policy.py"))==READER,"entire reviewed parameter reader")
    paths=[source_path,canonical_path,*m.source_paths(),Path(__file__).resolve()]
    before={str(p):m.read(p) for p in paths}
    source,canonical=m.read(source_path),m.read(canonical_path)
    m.need(m.pin(source)==m.SOURCE and m.pin(canonical)==m.CANONICAL,"both complete fixed control inputs")
    actual,old=m.functions(source,3485),m.functions(canonical,800)
    publication,basis,guard,dispatch=m.helpers()
    policy,loops=m.required_functions(actual)
    restored,_=m.retained_inverse(actual,old,policy,publication,basis)
    bound=[]
    def bind(path,expected=None):
        raw=m.read(path)
        m.need(expected is None or m.sha(raw)==expected,"caller complete fixed SHA binding")
        bound.append(dict(path=str(path),expected_sha256=expected,actual=m.pin(raw)))
        return raw
    positive=m.verify_policy(source,repository,bind)
    m.need(len(bound)==11 and len({r['path'] for r in bound})==11,"all ten complete producers and canonical bound")
    rows=[]
    def reject(name,run,mutation,fragment=None):
        try:run()
        except (ValueError,AssertionError) as exc:
            if fragment is not None:m.need(fragment in str(exc),"intended rejection for "+name+": "+str(exc))
            rows.append(dict(name=name,status="REJECTED_AS_REQUIRED",exception_type=type(exc).__name__,
                exception=str(exc),complete_traceback=traceback.format_exc(),mutation=mutation,
                expected_error_fragment=fragment))
        else:raise ValueError("negative control unexpectedly passed: "+name)
    def change(name,before_text,after_text):
        bad=dict(actual)
        bad[name]=m.once(actual[name],before_text,after_text,"negative control actual body")
        mutation=dict(function=name,complete_original_identity=m.pin(actual[name]),
            complete_mutated_identity=m.pin(bad[name]),before=before_text.decode(),after=after_text.decode(),
            complete_mutated_body=bad[name].decode())
        return bad,mutation
    def probe(name,function,before_text,after_text,check,fragment=None):
        bad,mutation=change(function,before_text,after_text)
        reject(name,lambda:check(bad),mutation,fragment)
    reject("complete_source_changed",lambda:m.prove(source+b'\n',canonical),
        dict(input='source',append_utf8='\n',complete_mutated_identity=m.pin(source+b'\n')),"complete actual final")
    reject("complete_canonical_changed",lambda:m.prove(source,canonical+b'\n'),
        dict(input='canonical',append_utf8='\n',complete_mutated_identity=m.pin(canonical+b'\n')),"complete original canonical")
    reject("duplicate_source_function",lambda:m.functions(source+actual['command'],3485),
        dict(input='source',append_complete_function=actual['command'].decode()),"contiguous unique")
    probe("required_original_predicate_changed","terror",b'  ret(v13)\n',b'  ret(v1)\n',
        m.required_functions,"entire original parameter predicate")
    bad=dict(actual);bad['command']=publication.rename(actual[m.LEGACY],m.LEGACY,'command')
    reject("retained_alias_cannot_impersonate_actual_root",lambda:m.parameter_prefixes(bad,guard),
        dict(function='command',complete_mutated_body=bad['command'].decode()),"unadmitted call")
    probe("factory_steals_opcode125","command",b'{"value":60029}',b'{"value":125}',
        lambda b:m.parameter_prefixes(b,guard),"unadmitted call")
    probe("command_prefix_swaps_buffers","command",b'call(pr,po,ps,prec,pat,pfloor)',b'call(po,pr,ps,prec,pat,pfloor)',
        lambda b:m.parameter_prefixes(b,guard),"parameter prefix")
    probe("command_prefix_discards_return","command",b'  ret(previous_result)\n',
        b'  control_zero:u64 = const() {"value":0}\n  ret(control_zero)\n',
        lambda b:m.parameter_prefixes(b,guard),"unchanged return")
    probe("family220_routes_as_base",m.FAMILY,b'  v7:u64 = const() {"value":220}\n',
        b'  v7:u64 = const() {"value":221}\n',lambda b:m.parameter_family(b,old,guard,basis,dispatch))
    probe("frame125_claims_new_family","ua_frame_family",b'  v34:u64 = const() {"value":168}\n',
        b'  v34:u64 = const() {"value":125}\n',lambda b:m.parameter_entry(b,old,guard,basis,dispatch))
    probe("retained_inverse_rejects_unary_target",m.LEGACY,b'{"function":"native_parameterized_elu_unary"}',
        b'{"function":"native_parameterized_leaky_unary"}',
        lambda b:m.retained_inverse(b,old,policy,publication,basis),"entire actual unary3")
    probe("retained_inverse_rejects_other_command_byte",m.LEGACY,b'  arg2_off:u64 = const() {"value":16}\n',
        b'  arg2_off:u64 = const() {"value":24}\n',
        lambda b:m.retained_inverse(b,old,policy,publication,basis),"entire original parameter command policy hash")
    wire=lambda b:m.parameter_wire_routes(b,restored,policy,publication,basis,guard)
    probe("wire_second_word_comes_from_third",m.LEGACY,b'  arg2_off:u64 = const() {"value":16}\n',
        b'  arg2_off:u64 = const() {"value":24}\n',wire,"every full64 wire word")
    probe("wire125_calls_wrong_original_operation",m.LEGACY,
        b'call(sa,sx,sy,sb,st,spad,sd,sg) {"function":"conv_bias_forward"}',
        b'call(sa,sx,sy,sb,st,spad,sd,sg) {"function":"conv_cpu_route"}',wire,"unadmitted call")
    probe("wire_error_branch_is_reversed",m.LEGACY,b'  ok:bool = compare.eq(error,z)\n',
        b'  ok:bool = compare.ne(error,z)\n',wire,"original success/error continuation")
    probe("wire_snapshot_written_to_wrong_field",m.LEGACY,b'  snap_off:u64 = const() {"value":88}\n',
        b'  snap_off:u64 = const() {"value":80}\n',wire,"one original allocation snapshot write")
    probe("wire_publication_swaps_state_node",m.LEGACY,
        b'call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}',
        b'call(v1924,v1916,v1920) {"function":"int64mm2962_publish"}',wire,"one original successful publication")
    publication_check=lambda b:m.parameter_publication(b,old,guard)
    probe("publication125_touches_AD_graph","int64mm2962_publish",b'  v1:u64 = const() {"value":3}\n',
        b'  v1:u64 = const() {"value":125}\n',publication_check,"unadmitted call")
    probe("publication_returns_forged_zero","int64mm2962_publish",b'  ret(v7)\n',
        b'  control_zero:u64 = const() {"value":0}\n  ret(control_zero)\n',publication_check,"preserves every return bit")
    probe("publication_duplicates_original_terminal","int64mm2962_publish",b'  ret(v7)\n',
        b'  control_second:u64 = call(previous_s,previous_node,previous_opcode) {"function":"ranknf64legacy3_previous_int64mm2962_publish"}\n  ret(v7)\n',
        publication_check,"one identical terminal")
    probe("public_lookup_rejects_old_rank_domain","public_node",b'  v6:u64 = const() {"value":4}\n',
        b'  v6:u64 = const() {"value":0}\n',
        lambda b:m.parameter_public_lookup(b,old,publication,guard),"comparison is not decided")
    refusal=lambda b:m.parameter_refusals(b,policy,guard)
    probe("public_lookup_ignores_existing_error","rankn_previous_public_node",
        b'  v4:bool = compare.ne(v3,v2)\n',b'  v4:bool = compare.eq(v3,v2)\n',refusal)
    probe("terror_overwrites_existing_error","terror",b'  branch v4 b1(v0,v1) b3(v0)\n',
        b'  jump b1(v0,v1)\n',refusal,"one exact original configuration refusal")
    probe("public_f32_wrong_admitted_dtype","public_f32",b'  v13:u64 = const() {"value":0}\n',
        b'  v13:u64 = const() {"value":1}\n',refusal)
    probe("conv125_checks_weight_before_first_input","conv_bias_forward",
        b'  x:u64 = call(a,xpub) {"function":"public_f32"}\n  w:u64 = call(a,wpub) {"function":"public_f32"}\n',
        b'  w:u64 = call(a,wpub) {"function":"public_f32"}\n  x:u64 = call(a,xpub) {"function":"public_f32"}\n',refusal,"owner lookup")
    probe("conv127_admits_original_refused_configuration","conv_cpu_route",
        b'  onepair:u64 = const() {"value":4294967297}\n',b'  onepair:u64 = const() {"value":0}\n',refusal,"unadmitted call")
    probe("conv127_changes_error10","conv_cpu_route",b'  unsupported:u64 = const() {"value":10}\n',
        b'  unsupported:u64 = const() {"value":1}\n',refusal,"one exact original configuration refusal")
    for filename in ('native-policy.json','native_policy.py','basis-source-policy.py'):
        with tempfile.TemporaryDirectory(prefix='parameter3485-original-pin-control-') as tmp:
            directory=Path(tmp)
            for p in m.source_paths():(directory/p.name).write_bytes(m.read(p))
            original=m.read(directory/filename);(directory/filename).write_bytes(original+b'\n')
            cloned=load(directory/'source_policy.py','_parameter_control_changed_'+filename.replace('.','_'))
            reject('entire_original_file_changed_'+filename,cloned.helpers,
                dict(file=filename,original=m.pin(original),append_utf8='\n',complete_mutated_body=(original+b'\n').decode()),
                'whole original input')
    def forged_bind(path,expected=None):
        raw=m.read(path)
        return raw+b'\n' if path.name=='source_policy.py' else raw
    reject('caller_cannot_bind_different_producer',lambda:m.verify_policy(source,repository,forged_bind),
        dict(file='source_policy.py',caller_returns_append_utf8='\n'),'caller binds the entire actual producer')
    m.need(len(rows)==31,"every declared negative control executed and rejected")
    m.need({str(p):m.read(p) for p in paths}==before,"all complete original inputs and producers unchanged")
    return dict(schema='heptatorch.f64-factory3485.parameter-policy-source-controls.v1',
        status='PASS_SOURCE_PARAMETER_POLICY_CONTROLS_ONLY',positive_controls=1,negative_controls=len(rows),
        complete_positive_actual_API_report=positive,complete_actual_caller_bindings=bound,controls=rows,
        complete_inputs_and_producers_before_after={p:m.pin(raw) for p,raw in before.items()},
        all_negative_controls_rejected=True,source_only=True,native_execution_performed=False,Torch_executed=False,
        original_tests_changed=False,numerical_qualification_transferred=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','canonical','repository','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    result=run(args.source,args.canonical,args.repository)
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with args.output.open('xb') as stream:stream.write(raw)
    if args.output.read_bytes()!=raw:raise ValueError('complete control report readback')
    print(json.dumps(dict(status=result['status'],positive_controls=1,negative_controls=result['negative_controls'],
        native_execution_performed=False),sort_keys=True))


if __name__=='__main__':main()
