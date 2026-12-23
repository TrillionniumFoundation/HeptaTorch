"""Complete source proof for original parameterized commands 125 and 127."""
import hashlib,itertools,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ACTUAL="5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError("original125/127 actual source: "+msg)
def module(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def whole_variant(raw,before,after,path,name):
    need(raw.count(before)==1 and after not in raw,"unique complete source-domain extension")
    new=raw.replace(before,after,1)
    need(new.replace(after,before,1)==raw,"entire original proof including every assertion retained")
    return module(path,new,name),dict(original_bytes=len(raw),original_sha256=sha(raw),derived_bytes=len(new),derived_sha256=sha(new),before=before.decode(),after=after.decode(),count=1,whole_file_inverse_exact=True,original_assertions_removed=False)
def prefix(a,G):
    from _heptatorch_original_command_v1_current_delta import unary57_outside_opcode
    current_unary={op:unary57_outside_opcode(a,G,op)for op in(125,127)}
    rows=[]
    for opcode,error in itertools.product((125,127),(0,G.Symbol("any-nonzero-original-error",minimum=1))):
        request,output,state,record,at,floor=(G.Symbol(x)for x in("request","output","state","record","at","floor"))
        arguments=(request,output,state,record,at,floor);returned=G.Symbol("entire-original-result");calls=[]
        def getr(args):
            need(args[0]==request and isinstance(args[1],G.Symbol)and args[1].name==record.name,"same original record and arbitrary remaining words")
            return opcode if args[1].offset==0 else G.Symbol("unconstrained-original-record-word-"+str(args[1].offset))
        def previous(args):
            need(args==arguments,"all six original command arguments remain identical");calls.append(args);return returned
        def getw(args):
            if args==(state,4088):return 0
            if args==(state,0):return error
            if args==(output,G.add(at,16)):return G.Symbol("original-output-handle")
            raise ValueError("unadmitted extra state or output read: "+repr(args))
        def unary57(args):
            need(args==(request,output,state,record,at),"complete current prefix argument identity")
            need(current_unary[opcode]["status"]=="PASS_ENTIRE_UNARY57_PREFIX_OUTSIDE_OPCODE57","complete actual prefix proof")
            return 0
        readers={"getr":getr,"getw":getw};delegates={"softmin_protocol_previous_command":previous,"unary57_try_command_v1":unary57}
        vm=G.GuardVM(a,readers=readers,delegates=delegates,inline=set(a)-set(readers)-set(delegates))
        got=vm.run("command",arguments)
        need(got==returned and calls==[arguments],"complete current wrapper chain delegates exactly once with unchanged result and no writes")
        rows.append(dict(opcode=opcode,original_error_domain="zero"if error==0 else"all_nonzero_u64",complete_evidence=vm.evidence()))
    return dict(status="PASS_ALL_FOUR_ORIGINAL_PARAMETER_PREFIX_PARTITIONS",cases=4,rows=rows,complete_current_unary57_proof={str(op):value for op,value in current_unary.items()},
                required_session_family_word=0,all_other_arguments_and_result_unconstrained=True,
                old_valid_frame_and_complete_initialized_owner_domain_required=True,writes_or_allocations=False)
def prove(source,canonical,bind=None):
    need(__debug__ and not sys.flags.optimize,"all old and new predicates active")
    need(sha(source)==ACTUAL and sha(canonical)==CANONICAL,"whole unchanged actual retained3950 and canonical800 source")
    def read(path,expected=None):
        b=bind(path,expected)if bind else Path(path).read_bytes()
        need(expected is None or sha(b)==expected,"whole frozen source member");return b
    api_path=HERE.parent/"command_domains_v1/api.py";api=module(api_path,read(api_path),"remaining33_complete_original_commands")
    M,C,G,contents=api.load(bind);a,h=C.functions(source),C.functions(canonical)
    need(len(a)==3950 and len(h)==800,"complete source definition population")
    old_entry=M["entry"].prove(a,h,G,C)
    entry,entry_inverse=whole_variant(contents["entry.py"],b"for opcode in range(120):",b"for opcode in (125,127):",HERE/"parameter-entry-derived.py","original_parameter_complete_family_extension")
    scan=entry.family_scan(a,h,G,C);entry_adapter=entry.adapter(a,h,G,C,scan)
    publishing,publishing_inverse=whole_variant(contents["publish.py"],b"[x for x in range(115)if x!=3]",b"(125,127)",HERE/"parameter-publish-derived.py","original_parameter_complete_publishing_extension")
    publication=publishing.prove(a,h,G)
    need(publication["cases"]==16,"both commands times all four original dtypes times original error partitions")
    outer=prefix(a,G);inner=api.core_command(a,h,C,G)
    name="softmin_protocol_previous_command";body=a[name]
    declaration=("fn "+name+"(").encode();need(body.count(declaration)==1,"unique complete original command declaration")
    normalized=body.replace(declaration,b"fn command(",1)
    current=b'  v1940:u64 = call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}\n'
    previous=b'  v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}\n'
    need(normalized.count(current)==1 and previous not in normalized,"one entire publication call")
    recovered=normalized.replace(current,previous,1)
    need(recovered.replace(previous,current,1).replace(b"fn command(",declaration,1)==body,"whole actual alias and publication inverse")
    proof=dict(schema="heptatorch.original125127.complete-retained3950-source-domain.v1",
        status="PASS_EXPLICIT_ORIGINAL125127_SOURCE_DOMAIN_ONLY",source_sha256=sha(source),functions=3950,
        actual_entry_sha256=sha(a["entry"]),actual_command_sha256=sha(a["command"]),
        actual_inner_command_sha256=sha(body),source_only_normalized_inner_sha256=sha(recovered),
        whole_original_entry_domain=old_entry,additional_opcode_family_scan=scan,additional_entry_adapter=entry_adapter,
        family_extension_whole_inverse=entry_inverse,publication_extension_whole_inverse=publishing_inverse,
        complete_actual_outer_command_domain=outer,complete_actual_inner_command_inverse=inner,
        complete_actual_publication_domain=publication,original_parameter_opcodes=[125,127],
        required_original_protocol="HTORCH03",required_initialized_original_owner=True,
        native_executed=False,Torch_executed=False,numerical_qualification=False,
        normalized_body_is_source_proof_only=True,production_source_modified=False,
        original_numeric_status_transaction_owner_and_resource_cases_still_required=True)
    return recovered,proof

