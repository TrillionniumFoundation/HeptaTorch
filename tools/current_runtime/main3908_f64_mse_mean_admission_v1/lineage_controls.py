#!/usr/bin/env python3
"""Finite controls for the new3963 ancestry layer; no HIA/native/Torch execution."""
import ast
import copy

def run(layer, builder, component_raw, candidate_raw, parent_checker_raw):
    rows = []
    def need(value, name):
        layer.need(value, "lineage control: " + name)
        rows.append(dict(name=name, accepted=True, classification="CPYTHON_NON_NATIVE"))
    def refuse(name, call):
        try:
            call()
        except ValueError as error:
            rows.append(dict(name=name, rejected=True,
                             exception_type=type(error).__name__,
                             message=str(error), classification="CPYTHON_NON_NATIVE"))
        else:
            raise ValueError("lineage control unexpectedly accepted: " + name)
    component = layer.decode(component_raw)
    layer.whole(component_raw, layer.COMPONENT, "complete control component")
    layer.whole(parent_checker_raw, layer.PARENT_CHECKER, "original checker for API control")
    result = layer.describe_component(component, candidate_raw, builder)
    need(result["complete_functions"] == layer.EXPECTED_FUNCTIONS
         and result["exact_edits"] == 8
         and len(result["before"]) == 6 and len(result["after"]) == 34,
         "complete-six-replacement-eight-edit-twenty-eight-addition-forward-inverse")
    def mutate(name, edit):
        altered = copy.deepcopy(component)
        edit(altered)
        refuse(name, lambda: layer.describe_component(altered, candidate_raw, builder))
    mutate("stale-before-body",lambda c:c["replacements"][0].update(
        complete_before=c["replacements"][0]["complete_before"] + "\n"))
    mutate("wrong-forward-coordinate",lambda c:c["replacements"][0]["edits"][0].update(offset=1))
    mutate("wrong-edit-after",lambda c:c["replacements"][0]["edits"][0].update(
        after=c["replacements"][0]["edits"][0]["after"] + " "))
    mutate("missing-postscan-edit",lambda c:c["replacements"][3]["edits"].pop())
    mutate("reversed-postscan-edit-order",lambda c:c["replacements"][3]["edits"].reverse())
    mutate("replacement-ABI-result",lambda c:c["replacements"][0]["ABI"].update(results=["f64"]))
    mutate("duplicate-effects",lambda c:c["replacements"][0]["ABI"]["effects"].append("read"))
    mutate("missing-addition",lambda c:c["additions"].pop())
    mutate("duplicate-addition",lambda c:c["additions"].__setitem__(1,c["additions"][0]))
    mutate("unexpected-addition-home",lambda c:c["additions"][0]["placement"].update(
        unit="main_callforward_3908_v1_54"))
    mutate("native-qualification-inherited",lambda c:c["qualification"].update(actual_native=True))
    mutate("unbound-sum-lane-profile",lambda c:c["profile"].update(effective_sum_lanes=8))
    mutate("move-not-performed",lambda c:c["moves"][0].update(to_unit=c["moves"][0]["from_unit"]))
    mutate("moved-body-changed",lambda c:c["moves"][0].update(
        complete_body=c["moves"][0]["complete_body"] + "\n"))
    mutate("wrong-parent-source",lambda c:c["parent_source"].update(sha256="0"*64))
    refuse("changed-whole-physical-component", lambda:layer.describe_component(
        component, candidate_raw + b"\n", builder))
    binding = dict(schema=layer.BINDING_SCHEMA, component=layer.COMPONENT,
        candidate=layer.CANDIDATE, parent_contract=layer.PARENT_CONTRACT,
        parent_checker=layer.PARENT_CHECKER, parent_interface=layer.PARENT_INTERFACE,
        parent_source=layer.PARENT_SOURCE, current_source=None,
        current_interface=None, current_plan=None, current_units=[])
    refuse("pending-image-binding-is-not-admitted",lambda:layer.validate_binding(binding))
    old_body = component["replacements"][3]["complete_before"].encode("ascii")
    new_body = component["replacements"][3]["complete_after"].encode("ascii")
    stages = layer.exact_edits(old_body,new_body,component["replacements"][3]["edits"],"p0-mse")
    need(len(stages) == 3 and stages[0]["complete_before"] == layer.full_identity(old_body)
         and stages[-1]["complete_after"] == layer.full_identity(new_body),
         "postscan-two-edits-and-MSE-one-edit-remain-ordered")

    old = dict(identity=dict(bytes=3,sha256="a"*64),
               physical={k:i+1 for i,k in enumerate(layer.FIELDS)})
    new = copy.deepcopy(old)
    new["physical"] = {k:i+101 for i,k in enumerate(layer.FIELDS)}
    left, right = {"source.py":old},{"source.py":new}
    layer.compare_input_maps(left,right,"positive")
    need(True,"different-execution-physical-identities-same-complete-source")
    wrong = copy.deepcopy(right); wrong["source.py"]["identity"]["sha256"] = "b"*64
    refuse("cross-run-whole-source-change",lambda:layer.compare_input_maps(left,wrong,"wrong-pin"))
    absent = copy.deepcopy(right); del absent["source.py"]["physical"]["st_ino"]
    refuse("missing-physical-field",lambda:layer.compare_input_maps(left,absent,"missing-physical"))
    refuse("missing-input",lambda:layer.compare_input_maps(left,{},"missing-input"))
    extra = copy.deepcopy(right); extra["source.py"]["accepted_without_read"] = True
    refuse("unexpected-input-row-field",lambda:layer.compare_input_maps(left,extra,"extra-field"))
    inconsistent = dict(complete_inputs=right,complete_inputs_after=left)
    consistent = dict(complete_inputs=left,complete_inputs_after=left)
    refuse("within-run-physical-change",lambda:layer.compare_report_inputs(
        consistent,inconsistent,"within-run"))
    tree = ast.parse(parent_checker_raw, filename=layer.PARENT_CHECKER["path"])
    matches = [n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))
               and n.name == "run"]
    need(len(matches) == 1, "one-actual-original-run-definition")
    returns = []
    class OwnReturn(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            return
        def visit_AsyncFunctionDef(self, node):
            return
        def visit_Lambda(self, node):
            return
        def visit_Return(self, node):
            returns.append(node)
    visit = OwnReturn()
    for statement in matches[0].body:
        visit.visit(statement)
    need(not returns, "original-run-implicit-None-return-is-preserved")
    need(any(isinstance(n,ast.Try) and n.finalbody for n in matches[0].body),
         "original-run-retains-finally-saved-complete-report")
    return dict(schema="heptatorch.f64-mse.lineage-controls.v1",
        status="PASS_FINITE_CPYTHON_NON_NATIVE_CONTROLS",
        complete_controls=rows, controls=len(rows),
        exact_source_component=layer.COMPONENT,
        original_checker=layer.PARENT_CHECKER, actual_HIA=False,
        actual_native=False, actual_Torch=False,
        old_image_qualification_transferred=False)
