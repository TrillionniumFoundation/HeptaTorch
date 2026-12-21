#!/usr/bin/env python3
"""NON_NATIVE regression of the actual imports-counter/report statements.

This compiles only AST nodes extracted from the whole pinned SOURCE producer and
the unchanged activation census predicate. It does not execute checker.run,
prepare, a HIA parser/compiler, a native image, or Torch. The archived actual
report remains a failed activation input. All results are printed in full.
"""
import ast
import copy
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import traceback
import types

ROOT = Path(__file__).resolve().parents[2]
PINS = {"before":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/check_source.py","blob_sha":"b21bc445097feffc1229e9611b2c2b59f60070df","bytes":51658,"sha256":"4fed6dd588e749d607bf36045537a3374f0918a8d7672739c6685b9128ac0d41"},"after":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/check_source_imports.py","blob_sha":"aad9f3f988244bc24aadc420cad8a45b15a4ba33","bytes":54313,"sha256":"a6de6925299aaae5c2d11b73de6f15c9b5eae662f66613f669af6233150245fa"},"parent_before":{"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source.py","blob_sha":"373da9d6ade9ea0d2fc603fa941a056e04b5422f","bytes":28029,"sha256":"78e616ca0c9b04d90286ae9a1abf21bdb48e53d5925f5c6fed078563b7e5e5d8"},"parent_after":{"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source_imports.py","blob_sha":"2c35bd043b9f19a6d884058a74c51c362f2a4f73","bytes":28047,"sha256":"08f0701f6972172913bebb99e46d45a4390a8df4c8e9505a1bfec2cb1b17b3ad"},"reports":{"path":"tools/public_tensor_training_f64_cumsum_main3908_v1/activation/reports.py","blob_sha":"75cc7f735216efc3a7c2dc50f5978200e9a03983","bytes":28387,"sha256":"446aea0723c5d09a3df1c1060814bad8ee568465896a8b9dc3a123549845d115"},"parent_reports":{"path":"tools/public_tensor_training_main3908_v1/activation/reports.py","blob_sha":"e88f6f10de0fa9a6ca5480d034bc0437fc22ced2","bytes":17981,"sha256":"474f4819f0f1735d7a2ba76035b484cb93968ad8b2151069e67a86d5c8d54039"},"portable":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_native_v1/portable.py","blob_sha":"2c5fc4ea5d306941ad89de7f2f9a0a95659191eb","bytes":18797,"sha256":"9182c60bff15e42343438154b2e771caff311241e57f2286b163d91f9037957d"},"fixture":{"path":"tests/main3908_unified_cumsum_source_report_v1/actual-report-projection.json","blob_sha":"3dc732798bb68b3e0370e1a0afd0625a60347243","bytes":57916,"sha256":"22b4a30d9ad89d35fdcaa4af1f3cb0fe003a6dd363bd8d9316781c2975837072"},"public_checker":{"path":"tests/public_tensor_training_f64_cumsum_main3908_v1/check_source.py","blob_sha":"7ff8ba66bec203d1d7d6eab7933d78a4e9f6fb3f","bytes":22568,"sha256":"a613bc520f88a43ee1f3b01626f0c79d18573c9f484c347482448c4e082e09bf"}}
EDITS = [{"ordinal":0,"offset":32289,"before":"all_calls = external_calls = imports = definitions = 0","after":"all_calls = external_calls = total_imports = definitions = 0"},{"ordinal":1,"offset":32738,"before":"            imports += len(parsed[\"imports\"])","after":"            total_imports += len(parsed[\"imports\"])"},{"ordinal":2,"offset":50311,"before":"imports=imports,native_definitions=definitions","after":"imports=total_imports,native_definitions=definitions"},{"ordinal":3,"offset":731,"before":"FIELDS = (\"st_dev\",\"st_ino\",\"st_mode\",\"st_size\",\"st_mtime_ns\",\"st_ctime_ns\",\"st_nlink\")\n","after":"FIELDS = (\"st_dev\",\"st_ino\",\"st_mode\",\"st_size\",\"st_mtime_ns\",\"st_ctime_ns\",\"st_nlink\")\nREPORTING_PARENT_CHECKER = {\"path\":\"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source_imports.py\",\"blob_sha\":\"2c35bd043b9f19a6d884058a74c51c362f2a4f73\",\"bytes\":28047,\"sha256\":\"08f0701f6972172913bebb99e46d45a4390a8df4c8e9505a1bfec2cb1b17b3ad\"}\nREPORTING_PARENT_PROOF = {\"schema\":\"heptatorch.unified-source.explicit-imports-counter-successor.v1\",\"historical_checker\":{\"path\":\"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source.py\",\"blob_sha\":\"373da9d6ade9ea0d2fc603fa941a056e04b5422f\",\"bytes\":28029,\"sha256\":\"78e616ca0c9b04d90286ae9a1abf21bdb48e53d5925f5c6fed078563b7e5e5d8\"},\"executed_checker\":{\"path\":\"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source_imports.py\",\"blob_sha\":\"2c35bd043b9f19a6d884058a74c51c362f2a4f73\",\"bytes\":28047,\"sha256\":\"08f0701f6972172913bebb99e46d45a4390a8df4c8e9505a1bfec2cb1b17b3ad\"},\"exact_total_counter_edits\":3,\"all_other_checker_bytes_unchanged\":True,\"historical_checker_path_preserved\":True,\"old_actual_report_rewritten\":False}\n"},{"ordinal":4,"offset":17041,"before":"    original = source_module(C[\"immediate_parent_checker\"],\"unified3963_unchanged_parent3960_checker\")\n    original.validate_contract(parent)\n","after":"    historical_raw = bind(C[\"immediate_parent_checker\"])\n    reporting_raw = bind(REPORTING_PARENT_CHECKER)\n    restored = historical_raw\n    for before, after in (\n        (b\"all_calls = external_calls = imports = definitions = 0\",\n         b\"all_calls = external_calls = total_imports = definitions = 0\"),\n        (b\"            imports += len(parsed[\\\"imports\\\"])\",\n         b\"            total_imports += len(parsed[\\\"imports\\\"])\"),\n        (b\"imports=imports,native_definitions=definitions\",\n         b\"imports=total_imports,native_definitions=definitions\"),\n    ):\n        need(restored.count(before) == 1, \"one exact original parent reporting statement\")\n        restored = restored.replace(before, after, 1)\n    need(restored == reporting_raw\n         and REPORTING_PARENT_PROOF[\"historical_checker\"] == C[\"immediate_parent_checker\"],\n         \"complete parent checker inverse; only three counter references changed\")\n    original = source_module(REPORTING_PARENT_CHECKER,\"unified3963_reporting_corrected_parent3960_checker\")\n    original.validate_contract(parent)\n"},{"ordinal":5,"offset":19516,"before":"        complete_original_checker=C[\"immediate_parent_checker\"],\n","after":"        complete_original_checker=C[\"immediate_parent_checker\"],\n        reporting_counter_successor=REPORTING_PARENT_PROOF,\n"},{"ordinal":6,"offset":22185,"before":"    validate_parent_source_report(ancestor[\"complete_report\"], C[\"parent_source\"])\n","after":"    validate_parent_source_report(ancestor[\"complete_report\"], C[\"parent_source\"])\n    need(ancestor.get(\"reporting_counter_successor\") == REPORTING_PARENT_PROOF\n         and REPORTING_PARENT_PROOF[\"historical_checker\"] == C[\"immediate_parent_checker\"]\n         and REPORTING_PARENT_PROOF[\"executed_checker\"] == REPORTING_PARENT_CHECKER,\n         \"actual parent reporting successor and complete historical source stay distinct\")\n    for current in (value, ancestor[\"complete_report\"]):\n        need(type(current[\"imports\"]) is int\n             and current[\"imports\"] == sum(row[\"imports\"] for row in current[\"complete_unit_metrics\"]),\n             \"both actual reporting totals equal their complete64 integer census\")\n"}]
PARENT_EDITS = [{"ordinal":0,"offset":8983,"before":"all_calls = external_calls = imports = definitions = 0","after":"all_calls = external_calls = total_imports = definitions = 0"},{"ordinal":1,"offset":9432,"before":"            imports += len(parsed[\"imports\"])","after":"            total_imports += len(parsed[\"imports\"])"},{"ordinal":2,"offset":26733,"before":"imports=imports,native_definitions=definitions","after":"imports=total_imports,native_definitions=definitions"}]
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")


def need(value, label):
    if not value:
        raise ValueError(label)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(pin, rows):
    path = ROOT
    for part in pin["path"].split("/"):
        need(part not in ("", ".", ".."), "canonical input path")
        path /= part
        need(not path.is_symlink(), "nonsymlink input component")
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode), "complete regular input")
    with path.open("rb") as stream:
        opened = __import__("os").fstat(stream.fileno())
        raw = stream.read()
        ended = __import__("os").fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == first.st_size
         and all(getattr(first,k) == getattr(opened,k) == getattr(ended,k) == getattr(final,k)
                 for k in FIELDS), "whole stable SOURCE input")
    need(identity(raw) == {k:pin[k] for k in ("blob_sha","bytes","sha256")}, "whole SOURCE identity")
    rows[pin["path"]] = dict(identity=identity(raw),physical={k:getattr(final,k) for k in FIELDS})
    return raw


def one(nodes, label):
    need(len(nodes) == 1, label)
    return nodes[0]


def code(node, mode="exec"):
    root = ast.Expression(copy.deepcopy(node)) if mode == "eval" else ast.Module(
        body=[copy.deepcopy(node)],type_ignores=[])
    return compile(ast.fix_missing_locations(root), "<pinned-complete-source-node>",
                   mode, dont_inherit=True, optimize=0)


def selected(raw, status):
    tree = ast.parse(raw)
    run = one([n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="run"],
              "one original complete run function")
    initialize = one([n for n in ast.walk(run) if isinstance(n,ast.Assign)
        and all(isinstance(t,ast.Name) for t in n.targets)
        and {"all_calls","external_calls","definitions"} <= {t.id for t in n.targets}],
        "one actual four-counter initialization")
    counters = {t.id for t in initialize.targets} - {"all_calls","external_calls","definitions"}
    need(len(counters)==1, "one imports total variable")
    counter = counters.pop()
    add = one([n for n in ast.walk(run) if isinstance(n,ast.AugAssign)
               and isinstance(n.target,ast.Name) and n.target.id==counter],
              "one actual imports increment")
    need(isinstance(add.op,ast.Add), "original += imports count")
    local = one([n for n in ast.walk(run) if isinstance(n,ast.Assign)
        and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
        and n.targets[0].id=="imports" and isinstance(n.value,ast.Call)
        and isinstance(n.value.func,ast.Name) and n.value.func.id=="sorted"],
        "one actual unit import reconstruction")
    publication = one([n for n in ast.walk(run) if isinstance(n,ast.Call)
        and isinstance(n.func,ast.Attribute) and n.func.attr=="update"
        and isinstance(n.func.value,ast.Name) and n.func.value.id=="report"
        and any(k.arg=="status" and isinstance(k.value,ast.Constant)
            and k.value.value==status for k in n.keywords)],
        "one actual success report update")
    imported = one([k.value for k in publication.keywords if k.arg=="imports"],
                   "one actual published imports expression")
    return dict(initialize=initialize,add=add,local=local,publication=imported,counter=counter)


def exercise(nodes, sizes, callees, matcher):
    env = {"__builtins__":__builtins__}
    exec(code(nodes["initialize"]), env)
    for size in sizes:
        need(type(size) is int and 0<=size<=256, "finite synthetic import population")
        env["parsed"] = {"imports":{"i"+str(i):None for i in range(size)}}
        exec(code(nodes["add"]), env)
    synthetic = b"\n".join(json.dumps({"function":name},separators=(",",":")).encode("ascii")
                            for name in callees)
    env.update(parsed={"definitions":{"defined":synthetic}},
               builder=types.SimpleNamespace(CALL=matcher),members={"defined"})
    exec(code(nodes["local"]), env)
    published = eval(code(nodes["publication"],"eval"),env)
    return dict(published=published,unit_imports=list(env["imports"]))



def inverse(before, after, edits):
    forward = before
    for item in edits:
        at = item["offset"]
        need(forward[at:at+len(item["before"])]==item["before"], "exact complete producer beforeimage")
        forward = forward[:at]+item["after"]+forward[at+len(item["before"]):]
    need(forward==after, "complete producer forward")
    restored = after
    for item in reversed(edits):
        at = item["offset"]
        need(restored[at:at+len(item["after"])]==item["after"], "exact complete producer afterimage")
        restored = restored[:at]+item["before"]+restored[at+len(item["after"]):]
    need(restored==before, "complete original producer inverse")


def parent_dispatch_controls(raw):
    tree = ast.parse(raw["after"])
    constants = {}
    for name in ("REPORTING_PARENT_CHECKER","REPORTING_PARENT_PROOF"):
        node = one([n for n in tree.body if isinstance(n,ast.Assign)
                    and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
                    and n.targets[0].id==name], "complete actual parent declaration "+name)
        constants[name] = ast.literal_eval(node.value)
    need(constants["REPORTING_PARENT_CHECKER"]==PINS["parent_after"]
         and constants["REPORTING_PARENT_PROOF"]["historical_checker"]==PINS["parent_before"]
         and constants["REPORTING_PARENT_PROOF"]["executed_checker"]==PINS["parent_after"],
         "both complete original/executed parent pins remain distinct")
    whole = one([n for n in tree.body if isinstance(n,ast.FunctionDef)
                 and n.name=="execute_original_parent_source"], "one actual parent execution function")
    end = one([i for i,n in enumerate(whole.body) if isinstance(n,ast.Assign)
               and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
               and n.targets[0].id=="directory"], "unique boundary before parent output IO")
    prefix = copy.deepcopy(whole)
    prefix.body = prefix.body[:end] + [ast.Return(value=ast.Constant(value=True))]
    program = compile(ast.fix_missing_locations(ast.Module(body=[prefix],type_ignores=[])),
                      "<actual-parent-dispatch-prefix>", "exec", dont_inherit=True, optimize=0)
    parent_payload = b"NON_NATIVE exact synthetic parent source, not an HIA program\n"
    source_id = {k:identity(parent_payload)[k] for k in ("bytes","sha256")}
    parent = dict(schema="heptatorch.unified-training3960.source-contract.v1",source=source_id,
                  complete_units=[],complete_changed_function_model={"synthetic":"model"},
                  complete_plan_manifest={"synthetic":"plan"})
    C = dict(parent_source=source_id,parent_units=parent["complete_units"],
             ancestor_model=parent["complete_changed_function_model"],
             ancestor_plan_manifest=parent["complete_plan_manifest"],
             immediate_parent_contract={"path":"NON_NATIVE/parent-contract.json"},
             immediate_parent_checker=copy.deepcopy(PINS["parent_before"]))
    observations = []
    for name,changed,wanted in (
        ("exact-three-edit-parent",None,True),
        ("changed-corrected-parent-body","after",False),
        ("changed-historical-parent-body","before",False),
        ("changed-historical-proof-pin","proof",False),
    ):
        seen = []; modules = []; contracts = []
        proof = copy.deepcopy(constants["REPORTING_PARENT_PROOF"])
        if changed=="proof":
            proof["historical_checker"]["sha256"]="0"*64
        def bind(pin):
            seen.append(copy.deepcopy(pin))
            if pin==C["immediate_parent_contract"]:
                return json.dumps(parent,separators=(",",":")).encode("ascii")
            if pin==PINS["parent_before"]:
                return raw["parent_before"]+(b"\n" if changed=="before" else b"")
            if pin==PINS["parent_after"]:
                return raw["parent_after"]+(b"\n" if changed=="after" else b"")
            raise ValueError("unlisted synthetic parent-prefix input")
        def source_module(pin, label):
            need(pin==PINS["parent_after"],"actual dispatch selects the corrected full checker")
            modules.append(dict(pin=copy.deepcopy(pin),label=label))
            def validate(value):
                need(value==parent,"unchanged complete parent contract forwarded")
                contracts.append(copy.deepcopy(value))
            return types.SimpleNamespace(validate_contract=validate)
        env = dict(__builtins__=__builtins__,need=need,decode=json.loads,
                   identity=lambda value:{k:identity(value)[k] for k in ("bytes","sha256")},
                   REPORTING_PARENT_CHECKER=constants["REPORTING_PARENT_CHECKER"],
                   REPORTING_PARENT_PROOF=proof)
        exec(program,env)
        try:
            returned=env[whole.name](C,parent_payload,None,bind,source_module)
            accepted=returned is True
            detail=dict(returned=returned)
        except ValueError as error:
            accepted=False
            detail=dict(error_type=type(error).__name__,message=str(error))
        need(accepted is wanted and len(modules)==int(wanted) and len(contracts)==int(wanted),
             "actual parent dispatch prefix "+name)
        need(seen==[C["immediate_parent_contract"],PINS["parent_before"],PINS["parent_after"]],
             "whole historical and corrected source both read before selected module")
        observations.append(dict(name=name,classification="NON_NATIVE_ACTUAL_DISPATCH_PREFIX",
            expected=wanted,accepted=accepted,detail=detail,complete_bind_order=seen,
            selected_modules=modules,complete_contracts=contracts,
            actual_parent_run_calls=0,actual_filesystem_output_calls=0))
    return dict(complete_actual_function_ast=ast.dump(whole),selected_prefix_ast=ast.dump(prefix),
                original_function_body_unchanged=True,complete_cases=observations)



def installed_spec_controls(raw):
    tree=ast.parse(raw["public_checker"])
    run_node=one([n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="check"],
                 "complete actual public source run")
    trial=one([n for n in run_node.body if isinstance(n,ast.Try)],"one actual public source try")
    start=one([i for i,n in enumerate(trial.body) if isinstance(n,ast.Assign)
               and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
               and n.targets[0].id=="identity_rows"],"actual installed identity prefix")
    end=one([i for i,n in enumerate(trial.body) if isinstance(n,ast.Expr)
             and isinstance(n.value,ast.Call) and len(n.value.args)==2
             and isinstance(n.value.args[1],ast.Constant) and n.value.args[1].value==
             "complete installed Runtime differs from checked historical afterimage only by exact_SPEC pin"],
            "actual complete installed identity predicate")
    need(start<end,"ordered actual installed identity block")
    statements=trial.body[start:end+1]
    method=one([n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="methods"],
               "original complete class-method extractor")
    program=compile(ast.fix_missing_locations(ast.Module(body=copy.deepcopy(statements),type_ignores=[])),
                    "<actual-installed-spec-block>","exec",dont_inherit=True,optimize=0)
    before="_SPEC = "+json.dumps({"bytes":1,"sha256":"1"*64},separators=(",",":"))+"\nclass Runtime:\n    def unchanged(self):\n        return 1\n"
    new_spec={"bytes":2,"sha256":"2"*64}
    after=before.replace(json.dumps({"bytes":1,"sha256":"1"*64},separators=(",",":")),
                         json.dumps(new_spec,separators=(",",":")),1)
    observations=[]
    for name,kind,wanted in (
        ("only-new-bound-spec",None,True),
        ("changed-runtime-method","method",False),
        ("extra-global-edit","global",False),
        ("stale-spec-literal","stale",False),
        ("duplicate-current-runtime","duplicate",False),
    ):
        changed=after
        if kind=="method": changed=changed.replace("return 1","return 2")
        if kind=="global": changed+="UNRELATED = 1\n"
        if kind=="stale": changed=before
        row=dict(path="NON_NATIVE/tensors.py",current=True,
                 before={"complete_utf8":before},after={"complete_utf8":changed})
        env=dict(__builtins__=__builtins__,ast=ast,C=types.SimpleNamespace(need=need))
        exec(code(method),env)
        env.update(ledger={"rows":[row,row] if kind=="duplicate" else [row]},
            spec={"runtime_source":{"path":"NON_NATIVE/tensors.py"}},
            installed={"heptatorch/profiles/training-source-spec.json":new_spec},
            current_runtime={"after":{"complete_utf8":before}},
            current_after=env["methods"](before))
        def package(name):
            need(name=="tensors.py","only explicit synthetic installed Runtime read")
            return changed.encode("utf-8")
        env["package"]=package
        try:
            exec(program,env);accepted=True;detail=dict(returned=True)
        except ValueError as error:
            accepted=False;detail=dict(error_type=type(error).__name__,message=str(error))
        need(accepted is wanted,"actual installed SPEC block "+name)
        observations.append(dict(name=name,expected=wanted,accepted=accepted,detail=detail,
            classification="NON_NATIVE_ACTUAL_PUBLIC_IDENTITY_BLOCK",
            complete_before=before,complete_after=changed,declared_spec=new_spec))
    return dict(actual_statements=[ast.dump(node) for node in statements],
                actual_method_extractor=ast.dump(method),complete_cases=observations)


def run():
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "isolated CPython3.12 -I -S -B")
    reads = {}
    raw = {name:read(pin,reads) for name,pin in PINS.items()}
    inverse(raw["before"].decode(),raw["after"].decode(),EDITS)
    inverse(raw["parent_before"].decode(),raw["parent_after"].decode(),PARENT_EDITS)
    need(len(EDITS)==7 and len(PARENT_EDITS)==3,"exact complete two-layer edit populations")
    portable = ast.parse(raw["portable"])
    assigned = {}
    for name in ("NAME","CALL"):
        statement = one([n for n in portable.body if isinstance(n,ast.Assign)
            and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
            and n.targets[0].id==name], "original complete portable "+name)
        scope = dict(re=re,**assigned)
        exec(code(statement),scope)
        assigned[name] = scope[name]
    fixture = json.loads(raw["fixture"])
    current, parent = fixture["current"], fixture["parent"]
    need(fixture["old_actual_reports_unchanged"] is True
         and fixture["actual_activation_failed"] is True and fixture["actual_native"] is False
         and current["complete_report"]=={"blob_sha":"57c1e4d770e5f03e278496e74da3b0d2831dc17f",
             "bytes":25474698,"sha256":"925b2ab5e12e91ca2183a4f93ff3f16919a4226568b6082b21414fe5a410a75a"}
         and parent["original_file"]=={"blob_sha":"7696164743a9861ec79cfd6c6450f69afdb78b52",
             "bytes":11546448,"sha256":"0523f91ca102ed80e395cb4ab7be0208bafcca0d55649f7b44a1f7aff0471988"}
         and current["failure_repaired_or_reinterpreted"] is False
         and parent["old_actual_failure_reclassified"] is False,
         "two exact original failed input reports remain unmodified")
    layers = []
    for label,before_role,after_role,reports_role,part,old_imports,total,status in (
        ("current3963","before","after","reports",current,current["counts"]["imports"],5639,
             "PASS_COMPLETE3963_SOURCE_ONLY"),
        ("parent3960","parent_before","parent_after","parent_reports",parent,parent["imports"],5629,
             "PASS_COMPLETE3960_SOURCE_ONLY"),
    ):
        old,new = selected(raw[before_role],status), selected(raw[after_role],status)
        need(old["counter"]=="imports" and new["counter"]=="total_imports"
             and ast.dump(old["local"])==ast.dump(new["local"]),
             "counter fix preserves the exact complete local import expression "+label)
        metrics = part["complete_unit_metrics"]
        need(len(metrics)==64 and part["metric_sums"]["imports"]==total
             and sum(row["imports"] for row in metrics)==total and type(old_imports) is list,
             "whole real received64-row census "+label)
        cases = []
        variants = [
            ("actual64-import-counts", [r["imports"] for r in metrics], old_imports),
            ("zero-import-unit", [0], []),
            ("one-import-unit", [1], ["outside"]),
            ("distinct-last-unit-census", [2,3], ["outside_z","defined","outside_a","outside_z"]),
            ("empty-last-import-set", [3,0], []),
            ("zero-prefix-and-suffix", [0,4,0], ["outside_z","outside_a"]),
            ("sixty-four-small-units", [1]*64, ["defined","outside"]),
        ]
        for name,sizes,callees in variants:
            left=exercise(old,sizes,callees,assigned["CALL"])
            right=exercise(new,sizes,callees,assigned["CALL"])
            unit=sorted(set(callees)-{"defined"})
            need(left["unit_imports"]==right["unit_imports"]==unit
                 and left["published"]==unit and type(right["published"]) is int
                 and right["published"]==sum(sizes), "real extracted counter publication "+label+"/"+name)
            if name=="actual64-import-counts":
                need(left["published"]==old_imports,"original exact actual bad field reproduced")
            cases.append(dict(name=name,classification="NON_NATIVE_ACTUAL_SOURCE_STATEMENTS",
                              old=left,new=right,expected_total=sum(sizes),old_unit_logic_unchanged=True))
        report_tree=ast.parse(raw[reports_role])
        predicate=one([n for n in ast.walk(report_tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Attribute) and n.func.attr=="need" and len(n.args)==2
            and isinstance(n.args[1],ast.Constant)
            and n.args[1].value=="ALL64_REPORTED_CENSUS_ASSOCIATIONS"],
            "one complete unchanged activation census predicate "+label)
        check=code(predicate.args[0],"eval")
        observations=[]
        def test(name,metric_rows,value,wanted):
            try:
                got=eval(check,{"__builtins__":__builtins__},{"metrics":metric_rows,"value":value})
                detail=dict(returned=got)
                accepted=got is True
            except (KeyError,TypeError) as error:
                detail=dict(error_type=type(error).__name__,message=str(error))
                accepted=False
            need(accepted is wanted,"unchanged actual activation predicate "+label+"/"+name)
            observations.append(dict(name=name,expected=wanted,accepted=accepted,detail=detail,
                                     classification="NON_NATIVE_ACTUAL_SOURCE_PREDICATE"))
        test("original-actual-array-refused",metrics,{"imports":old_imports},False)
        test("correct-original-integer-census",metrics,{"imports":total},True)
        test("wrong-integer-census",metrics,{"imports":total-1},False)
        test("missing-imports",metrics,{},False)
        for field in ("all_calls","external_calls","functions","imports"):
            changed=copy.deepcopy(metrics);changed[0][field]+=1
            test("altered-unit-"+field,changed,{"imports":total},False)
        need(len(cases)==7 and len(observations)==8,"complete finite seven/eight population "+label)
        layers.append(dict(name=label,counter_cases=cases,activation_cases=observations,
            producer_nodes={key:ast.dump(value) for key,value in new.items() if key!="counter"},
            unchanged_activation_predicate=ast.dump(predicate.args[0])))
    dispatch=parent_dispatch_controls(raw)
    installed_identity=installed_spec_controls(raw)
    recheck={}
    for name,pin in PINS.items():
        need(read(pin,recheck)==raw[name],"whole input reread")
    need(reads==recheck,"complete physical inputs unchanged")
    return dict(schema="heptatorch.unified3963.two-layer-imports-report-controls.v1",
        status="PASS_NON_NATIVE_ACTUAL_SOURCE_COUNTER_CONTROLS",complete_inputs=reads,
        current_producer_edits=EDITS,parent_producer_edits=PARENT_EDITS,
        whole_forward=True,whole_inverse=True,complete_layers=layers,parent_dispatch=dispatch,
        counter_cases=14,activation_cases=16,parent_dispatch_cases=4,
        installed_identity_cases=5,installed_identity=installed_identity,
        original_actual_failure_preserved=True,actual_CPython_SOURCE_control_execution=True,
        actual_HIA_parser=False,actual_complete_SOURCE_checker=False,actual_compiler=False,
        actual_native=False,actual_Torch=False,qualification_granted=False,complete_inputs_after=recheck)


if __name__=="__main__":
    try:
        result=run()
    except BaseException as error:
        print(json.dumps(dict(status="FAIL_IMPORTS_SOURCE_CONTROLS",classification="NON_NATIVE",
            error_type=type(error).__name__,message=str(error),complete_traceback=traceback.format_exc(),
            actual_native=False,qualification_granted=False),sort_keys=True,allow_nan=False))
        raise
    print(json.dumps(result,sort_keys=True,allow_nan=False))
