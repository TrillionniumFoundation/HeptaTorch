#!/usr/bin/env python3
"""Complete saved-reference replay of LogSigmoid lifecycle and forward resource predicates."""
import argparse
import ast
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
LIBRARY="c24828eb3451787b880a7fc5ecc9808b0b42e718cc7e0e6fed0556f26cd90433"
QUALIFIER="95d5090258ff9edebb1d594216af83f51e3b9ccdd48d94c04fd2c6899d692ced"
MAIN_ROLE=dict(path="tools/current_runtime/integrated_logsigmoid_f32/qualify_logsigmoid.py",
               sha256="2dabb311f528311e194ed9b87142c69b8230e169eec56f5bc97ce23877b0a858")

LIFECYCLE_TORCH_SETUP="""            tr = tensor(torch, source).requires_grad_()
            tv = torch.as_strided(tr, shape, input_strides, 0)
            tv.retain_grad()
            tsr = tensor(torch, seed_raw)
            ts = torch.as_strided(tsr, shape, seed_strides, 0)
            ty = torch.nn.functional.logsigmoid(tv)
"""
LIFECYCLE_VERSION_OBSERVATION="""                with torch.no_grad():
                    tr.add_(1)
                refused = False
                try:
                    ty.backward(ts, retain_graph=True)
                except RuntimeError:
                    refused = True
"""
FORWARD_TORCH_SETUP="""    tr = tensor(torch, source).requires_grad_()
    tv = torch.as_strided(tr, shape, strides, 0)
    ty = torch.nn.functional.logsigmoid(tv)
"""


def need(value,message):
    if not value:raise AssertionError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()



EXTRA_TORCH_SETUP="""            tr=tensor(torch,source).requires_grad_()
            tv=torch.as_strided(tr,shape,input_strides,0)
            ts=torch.as_strided(tensor(torch,seed_raw),shape,seed_strides,0)
            ty,tbuffer=torch.ops.aten.log_sigmoid_forward.default(tv)
            reference=dict(output=snapshot(ty),buffer=snapshot(tbuffer),mode=mode,name=label)
"""
EXTRA_MUTATION="""                with torch.no_grad():ty.add_(1)
"""
EXTRA_DEFAULT_REFUSAL="""                    refused=False
                    try:ty.backward(ts)
                    except RuntimeError:refused=True
"""

def private_replacements():
    return [
      ("def extra_lifetime(state, torch, native, ctx, output, counters):",
       "def saved_extra_lifetime(state, torch, native, ctx, output, counters):",1),
      (EXTRA_TORCH_SETUP,
       '            saved_reference=SAVED_PRIVATE[(label,mode)]\n'
       '            reference=dict(output=saved_reference["output"],buffer=saved_reference["buffer"],mode=mode,name=label)\n',1),
      (EXTRA_MUTATION,'                saved_output_mutation=True\n',1),
      ('snapshot(ty)','saved_reference["mutated_output"]',1),
      ('                ty.backward(ts,retain_graph=not default)',
       '                saved_reference_backward_completed=True',1),
      ('snapshot(tr.grad)','saved_reference["root_gradient"]',1),
      (EXTRA_DEFAULT_REFUSAL,
       '                    refused=saved_reference["default_saved_free_refusal"]\n',1),
    ]

def replacements(name):
    if name=="extra_lifetime":return private_replacements()
    if name=="lifecycle":
        return [
            ("def lifecycle(torch, native, ctx, output):","def saved_lifecycle(torch, native, ctx, output):",1),
            (LIFECYCLE_TORCH_SETUP,'            saved_case = SAVED_LIFECYCLE[(label, mode)]\n',1),
            (LIFECYCLE_VERSION_OBSERVATION,
             '                refused = SAVED_VERSION_REFUSALS[label]["actual_Torch_saved_version_refusal"]\n',1),
            ("                    ty.backward(ts, retain_graph=True)",
             '                    saved_round = saved_case["rounds"][number]',1),
            ("logical_raw(tr.grad).hex()", 'saved_round["root_gradient_hex"]',1),
            ("snapshot(tv.grad)",'saved_round["retained_gradient"]',1),
        ]
    need(name=="forward_resource","one declared original resource function")
    return [
        ("def forward_resource(state, torch, native, ctx, output, counters):",
         "def saved_forward_resource(state, torch, native, ctx, output, counters):",1),
        (FORWARD_TORCH_SETUP,'    saved_forward_observation = SAVED_FORWARD\n',1),
        ("snapshot(ty)",'SAVED_FORWARD["output"]',2),
        ('    before_limits = Path("/proc/%d/limits" % native.pid).read_bytes()',
         '    before_limits = SAVED_LIMITS["before_bytes"]',1),
        ('Path("/proc/%d/status" % native.pid).read_bytes()', 'SAVED_LIMITS["status_before_bytes"]',1),
        ("original_limit = resource.prlimit(native.pid, resource.RLIMIT_AS)",
         'original_limit = SAVED_LIMITS["before"]',1),
        ("restricted = vm_size(native.pid) + 65536",
         'restricted = SAVED_LIMITS["vm_size_bytes"] + 65536',1),
        ("        resource.prlimit(native.pid, resource.RLIMIT_AS, (restricted, original_limit[1]))",
         '        need(SAVED_LIMITS["restricted"] == (restricted, original_limit[1]), "complete actual restricted limits")',1),
        ('(output / "resource-limits-restricted.txt").write_bytes(Path("/proc/%d/limits" % native.pid).read_bytes())',
         '(output / "resource-limits-restricted.txt").write_bytes(SAVED_LIMITS["restricted_bytes"])',1),
        ("        resource.prlimit(native.pid, resource.RLIMIT_AS, original_limit)",
         '        need(SAVED_LIMITS["after"] == original_limit, "complete actual restored limits")',1),
        ('after_limits = Path("/proc/%d/limits" % native.pid).read_bytes()',
         'after_limits = SAVED_LIMITS["after_bytes"]',1),
        ("    ts = tensor(torch, seed_raw).reshape(shape)", "    saved_seed_observation = None",1),
        ("    ty.backward(ts)",
         '    need(SAVED_FORWARD["backward_reference_captured"], "actual saved backward reference is complete")',1),
        ("logical_raw(tr.grad)", 'SAVED_FORWARD["root_raw"]',2),
        ("snapshot(tr.grad)", 'SAVED_FORWARD["root_snapshot"]',1),
    ]


def adapt(source,module,name,namespace):
    need(sha(source)==QUALIFIER,"entire original observed resource qualifier")
    text=source.decode();tree=ast.parse(text)
    nodes=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name==name]
    need(len(nodes)==1,"one full original function definition")
    original=ast.get_source_segment(text,nodes[0]);derived=original
    pairs=replacements(name)
    for before,after,count in pairs:
        need(derived.count(before)==count,"exact declared observation replacement count: "+before)
        derived=derived.replace(before,after)
    recovered=derived
    for before,after,count in reversed(pairs):
        need(recovered.count(after)==count,"unambiguous complete original source inverse: "+after)
        recovered=recovered.replace(after,before)
    need(recovered==original,"all original function bytes recovered")
    parsed=ast.parse(derived)
    def native_calls(tree):
        return [ast.dump(node,include_attributes=False) for node in ast.walk(tree)
                if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
                and isinstance(node.func.value,ast.Name) and node.func.value.id=="native"]
    need(native_calls(ast.parse(original))==native_calls(parsed),
         "all original native calls and entire request argument subtrees unchanged")
    forbidden={"torch","tr","tv","ty","ts","tsr"}
    need(not any(isinstance(node,ast.Name) and node.id in forbidden for node in ast.walk(parsed)),
         "no remaining live or emulated Torch observation object")
    need('"/proc/' not in derived and "resource.prlimit(" not in derived and "vm_size(" not in derived,
         "no live process inspection or limit mutation by the reader")
    scope=dict(module.__dict__);scope.update(namespace)
    exec(compile(derived,"<frozen-saved-"+name+">","exec",dont_inherit=True,optimize=0),scope)
    proof=dict(function=name,original_sha256=sha(original.encode()),derived_sha256=sha(derived.encode()),
        complete_original_definition=original,complete_saved_definition=derived,
        exact_replacements=[list(pair) for pair in pairs],whole_original_definition_inverse_verified=True,
        all_original_native_statements_and_predicates_preserved=True,
        only_Torch_or_process_observations_and_limit_effects_replaced=True,
        no_Torch_object_emulated=True,no_process_limit_mutation=True)
    return scope["saved_"+name],proof


def limit_pair(raw):
    rows=[line.split() for line in raw.decode("utf-8").splitlines() if line.startswith("Max address space")]
    need(len(rows)==1 and len(rows[0])==6 and rows[0][:3]==["Max","address","space"]
         and rows[0][-1]=="bytes","complete Linux address-space limit record")
    values=[]
    for field in rows[0][3:5]:
        need(field=="unlimited" or field.isdecimal(),"original AS limit spelling")
        values.append(-1 if field=="unlimited" else int(field))
    return tuple(values)


def status_field(raw,name):
    rows=[line.split() for line in raw.decode("utf-8").splitlines() if line.startswith(name+":")]
    need(len(rows)==1,"one complete native status field "+name)
    return rows[0][1:]


def replay_lifecycle(record,library):
    common,lib,strict,qualifier,main=(record[key] for key in ("common","lib","strict","qualifier","main"))
    target,report,spec=record["target"],record["report"],record["spec"]
    need(spec["kind"]=="lifecycle" and spec["qualifier"]==
         dict(path="tools/current_runtime/integrated_logsigmoid_f32/qualify_lifecycle.py",sha256=QUALIFIER)
         and qualifier.MAIN==MAIN_ROLE["sha256"] and qualifier.LOGSIGMOID==65550,
         "one exact original observed lifecycle producer and image")
    need(report["schema"]=="heptatorch.integrated-logsigmoid-f32.lifecycle-resource.v1"
         and report["status"]=="PASS_LIFECYCLE_DTYPE_AND_FORWARD_RESOURCE_ONLY"
         and report["lifecycle_cases"]==29 and report["real_forward_resource_cases"]==1
         and report["additional_transactional_saved_free_controls"]==3
         and report["partial_saved_free_controls"]==3,
         "all29 lifecycle/dtype cases, three additional transactional saved-free controls and one actual forward refusal")
    need(len(record["processes"])==2 and
         [(p["path"],p["family"],p["first_case"],p["cases"]) for p in record["processes"]]==
         [("native-lifecycle","logsigmoid-lifecycle",0,29),
          ("native-forward-resource","logsigmoid-real-forward-OOM",0,1)],
         "both original physical sessions and exact scoped case counts")
    rows=lib.jsonfile(target/"lifecycle.json")
    private_rows=lib.jsonfile(target/"private-buffer-lifecycle.json")
    need(len(rows)==14 and len(private_rows)==15 and rows+private_rows==report["lifecycle"],
         "all14 original lifecycle/dtype rows and15 added private-buffer rows")
    private_keys=[(row["name"],row["mode"]) for row in private_rows]
    modes={"release-without-backward","release-input-first","output-mutation",
           "default-saved-free","atomic-prefix-rollback"}
    need(len(set(private_keys))==15 and set(private_keys)==
         {(label,mode) for label in ("dense","overlap","empty") for mode in modes},
         "all15 fixed private-buffer scenarios")
    saved_free_rows=[row for row in private_rows if row["mode"]=="default-saved-free"]
    need(len(saved_free_rows)==3 and all(
         row["transactional_saved_free_owner_rollback"] is True
         and row["partial_saved_free_payload_words"]==[10,0,0,71]
         and row["partial_saved_free_root_gradient_preserved"] is True
         and row["partial_saved_free_owner_audit"] is True for row in saved_free_rows),
         "three exact partial saved-free refusals and separate complete transactional Owner rollbacks")
    saved_private={}
    for label,mode in private_keys:
        row=lib.jsonfile(target/("private-buffer-reference-"+label+"-"+mode+".json"))
        keys={"output","buffer","mode","name"}
        if mode!="release-without-backward":keys.add("root_gradient")
        if mode=="output-mutation":keys.add("mutated_output")
        if mode=="default-saved-free":keys.add("default_saved_free_refusal")
        need(set(row)==keys and row["name"]==label and row["mode"]==mode,
             "complete actual private-buffer reference observation")
        if mode=="default-saved-free":need(row["default_saved_free_refusal"] is True,
            "actual Torch second default backward was refused")
        saved_private[(label,mode)]=row
    keys=[(row["name"],row["mode"]) for row in rows[:9]]
    need(len(set(keys))==9 and set(keys)=={(label,mode)
         for label in ("overlap","dense-singleton","empty")
         for mode in ("repeat","release-root-first","saved-version")},
         "all original geometries and lifecycle modes")
    saved_rows=dict(zip(keys,rows[:9]))
    saved_versions={}
    for label in ("overlap","dense-singleton","empty"):
        row=lib.jsonfile(target/("saved-version-reference-%s.json"%label))
        need(row==dict(label=label,mode="saved-version",actual_Torch_saved_version_refusal=True),
             "actual captured Torch saved-version refusal")
        saved_versions[label]=row
    output_reference=lib.jsonfile(target/"forward-recovery-reference.json")
    root_reference=lib.jsonfile(target/"forward-root-gradient-reference.json")
    root_raw=lib.read(target/"forward-root-gradient-reference.bin")
    need(root_raw==bytes.fromhex(root_reference["logical_hex"]) and len(root_raw)==16256*4,
         "complete independent actual Torch root cotangent bytes and snapshot")
    saved_forward=dict(output=output_reference,root_snapshot=root_reference,
                       root_raw=root_raw,backward_reference_captured=True)
    limits={key:lib.read(target/name) for key,name in (
        ("before_bytes","resource-limits-before.txt"),
        ("restricted_bytes","resource-limits-restricted.txt"),
        ("after_bytes","resource-limits-after.txt"),
        ("status_before_bytes","resource-status-before.txt"))}
    for label in ("before","restricted","after"):limits[label]=limit_pair(limits[label+"_bytes"])
    pid=status_field(limits["status_before_bytes"],"Pid")
    vm=status_field(limits["status_before_bytes"],"VmSize")
    need(pid==[str(record["processes"][1]["pid"])] and len(vm)==2 and vm[1]=="kB" and vm[0].isdecimal(),
         "saved Linux status belongs to the original native process and exact VmSize")
    limits["vm_size_bytes"]=int(vm[0])*1024
    need(limits["restricted"]==(limits["vm_size_bytes"]+65536,limits["before"][1])
         and limits["after"]==limits["before"] and limits["after_bytes"]==limits["before_bytes"],
         "actual bounded AS pressure and byte-exact restored original limits")
    globals_=dict(main_gate=main,SAVED_LIFECYCLE=saved_rows,SAVED_VERSION_REFUSALS=saved_versions,
                  SAVED_FORWARD=saved_forward,SAVED_LIMITS=limits,SAVED_PRIVATE=saved_private)
    globals_.update({name:getattr(strict,name) for name in
                    ("tensor","logical_raw","snapshot","need","dump","sha","release","check_tensor")})
    source=lib.read(record["qualifier_path"],QUALIFIER)
    lifecycle,life_proof=adapt(source,qualifier,"lifecycle",globals_)
    private,private_proof=adapt(source,qualifier,"extra_lifetime",globals_)
    forward,forward_proof=adapt(source,qualifier,"forward_resource",globals_)
    common.dump(record["output"]/"source-inverses.json",
        dict(lifecycle=life_proof,private_buffer=private_proof,forward_resource=forward_proof))
    derived_output=record["output"]/"original-functions";derived_output.mkdir()
    tree=ast.parse(source)
    main_node=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="main")
    assignments=[node for node in ast.walk(main_node) if isinstance(node,ast.Assign)
                 and any(isinstance(t,ast.Name) and t.id=="counters" for t in node.targets)]
    need(len(assignments)==1 and isinstance(assignments[0].value,ast.Call)
         and isinstance(assignments[0].value.func,ast.Name) and assignments[0].value.func.id=="dict"
         and not assignments[0].value.args,"complete original resource numerical-counter initialization")
    counters={k.arg:ast.literal_eval(k.value) for k in assignments[0].value.keywords}
    need(set(counters)=={"words","finite","NaN_classification","infinity","zero_sign",
         "max_absolute_error","max_relative_error"} and all(value==0 for value in counters.values()),
         "all original numerical categories begin at zero")
    replay=library.session(record,0)
    actual_rows=lifecycle(None,replay,record["ctx"],derived_output)
    need(actual_rows==rows,"every original lifecycle/refusal/gradient/metadata/release predicate")
    actual_private=private(record["state"],None,replay,record["ctx"],derived_output,counters)
    need(actual_private==private_rows,"every private-buffer lifetime/alias/transaction/gradient predicate")
    library.close_session(record,replay,details=dict(cases=29,all_original_predicates_replayed=True,
        additional_transactional_saved_free_controls=3,partial_saved_free_controls=3))
    replay=library.session(record,1)
    recovery=forward(record["state"],None,replay,record["ctx"],derived_output,counters)
    need(recovery==lib.jsonfile(target/"resource.json")==report["resource"]
         and counters==report["numerical_checks"],"complete original pressure/recovery result and numerical checks")
    library.close_session(record,replay,details=dict(cases=1,all_original_predicates_replayed=True,
        successful_pressure_allocations=recovery["successful_pressure_allocations"]))
    scope=dict(saved_reference_only=True,all_original_numerical_predicates_replayed=True,
        cases=30,lifecycle_cases=29,private_buffer_cases=15,real_forward_resource_cases=1,
        additional_transactional_saved_free_controls=3,partial_saved_free_controls=3,
        all_original_lifecycle_and_forward_resource_definitions_recovered=True,
        complete_private_buffer_definition_recovered=True,
        original_source_inverse_sha256=sha((record["output"]/"source-inverses.json").read_bytes()),
        numerical_checks=counters,actual_saved_version_refusals=3,
        actual_dynamic_pressure_attempt=recovery["attempt"],
        actual_process_limits_replayed_without_mutation=True,
        no_Torch_object_emulated=True)
    return library.finish_record(record,scope)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","spec","outer-terminal-status","outer-stdout","outer-stderr","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-seal-sha256","expected-reader-sha256","expected-outer-run-id",
                 "expected-outer-terminal-sha256","expected-outer-stdout-sha256","expected-outer-stderr-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    need(sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"complete lifecycle physical reader")
    path=ROOT/"tools/current_runtime/activation_matrix_execution/resource_record_local.py"
    raw=path.read_bytes();need(sha(raw)==LIBRARY,"complete original shared resource admission and finalizer")
    spec=importlib.util.spec_from_file_location("logsigmoid_lifecycle_resource_physical_record",path)
    library=importlib.util.module_from_spec(spec);sys.modules[spec.name]=library
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),library.__dict__)
    record=None
    try:
        record=library.open_record(args,Path(__file__).resolve(),args.expected_reader_sha256,
            MAIN_ROLE,expected_library_sha256=LIBRARY)
        derivation=record["common"].load(HERE/"derive_resources.py",
            "integrated_logsigmoid_resource_reader_derivation",
            '92cb60001de93940a6ef50c458d0ab2f286af1a4dcbb83931cffcd3ef673083b',record["lib"].read)
        derivation.verify_generated(Path(__file__).resolve(),'f466f87ecf57820ea63a4573bfe0eb1a97b70e69454d79cdff88ac8501cc0e56',
                                    bind=record["lib"].read)
        replay_lifecycle(record,library)
    except BaseException:
        if record is not None:library.failure(record)
        raise


if __name__=="__main__":main()
