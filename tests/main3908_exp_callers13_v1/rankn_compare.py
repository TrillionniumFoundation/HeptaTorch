"""Original rank-N16 full-field numerical/AD comparison on explicitly admitted current images."""
FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
          "storage_offset", "version", "requires_grad", "is_leaf", "is_view",
          "retains_grad", "logical_hex", "storage_hex")
def need(value, message):
    if not value:
        raise ValueError(message)
def compare_original16(plan,obs,reference,read_case):
    need(len(plan["cases"])==len(obs["rows"])==len(reference["rows"])==16,"all original16 cases")
    comparisons, differences, rows = [], [], []
    def compare(name, phase, native, target):
        if native is None or target is None:
            need(native is None and target is None, "same absent gradient " + name + " " + phase)
            comparisons.append(dict(name=name, phase=phase, tensor=False, fields=0, equal=True))
            return
        need(all(k in native and k in target for k in FIELDS), "all14 original tensor fields exist")
        wrong = [k for k in FIELDS if native[k] != target[k]]
        comparisons.append(dict(name=name, phase=phase, tensor=True, fields=len(FIELDS), equal=not wrong))
        for key in wrong:
            differences.append(dict(name=name, phase=phase, field=key, native=native[key], reference=target[key]))
    for index, (spec, native, target) in enumerate(zip(plan["cases"], obs["rows"], reference["rows"], strict=True)):
        need(native == read_case(index),
             "whole aggregate native row equals its original individual report")
        need(native["name"] == target["name"] == spec["name"] and native["spec"] == target["spec"] == spec
             and native["status"] == "PASS_COMPLETE_OBSERVATION_ONLY" and native["native_exit_code"] == 0,
             "complete original same-name and same-case native observation")
        name = spec["name"]
        for key in spec["inputs"]:
            compare(name, "input/" + key, native["inputs"][key], target["inputs"][key])
        compare(name, "seed", native["seed"], target["seed"])
        compare(name, "seed-after", native["seed_after"], target["seed_after"])
        need(len(native["operations"]) == len(target["operations"]) == len(spec["operations"]),
             "whole operation sequence preserved")
        for n, t, operation in zip(native["operations"], target["operations"], spec["operations"], strict=True):
            need(n["operation"] == t["operation"] == operation, "same original operation")
            if n["executed"] and n["status"] == 0:
                compare(name, "forward/" + operation["name"], n["tensor"], t["tensor"])
            elif n["executed"]:
                need(n["complete_Owner_rollback_verified"], "all refused native operations atomically rolled back")
        completed = bool(native["forward_chain_completed"] and native["backward"] and
                         native["backward"]["status"] == 0)
        if completed:
            operation_map = {op["name"]:op for op in spec["operations"]}
            reachable, leaves = set(), set()
            pending = [spec["operations"][-1]["name"]]
            while pending:
                node = pending.pop()
                if node in reachable:
                    continue
                reachable.add(node)
                if node in spec["inputs"]:
                    need(spec["inputs"][node]["requires"] == 1, "exact required literal leaf")
                    leaves.add(node)
                else:
                    op = operation_map[node]
                    pending.append(op["a"])
                    if op["kind"] == "matmul":
                        pending.append(op["b"])
            expected = [0, len(reachable), len(leaves), 0]
            need(native["literal_reachable_nodes"] == sorted(reachable) and
                 native["literal_required_leaves"] == sorted(leaves), "complete literal graph accounting")
            opcode = spec["backward_opcode"]
            need(opcode in (57, 58), "one exact frozen backward ABI")
            for phase in ("backward", "second_backward"):
                result = native[phase]
                need(result["opcode"] == opcode and result["status"] == 0,
                     "both actual backward cycles use their original protocol")
                if opcode == 58:
                    need(result["value"] == 0 and result["payload"] == expected,
                         "both partial58 rounds visit every distinct required node and leaf exactly once")
                else:
                    need(result["value"] == 1 and result["payload"] is None and
                         result["complete_payload_hex"] == "",
                         "both ordinary57 rounds keep their complete original success response")
            need(target["cycles"][0]["exception"] is None, "actual first reference backward succeeded")
            need(set(native["gradients"]) == set(target["cycles"][0]["gradients"]),
                 "complete leaf gradient population including unused leaves")
            for key in native["gradients"]:
                compare(name, "first-gradient/" + key, native["gradients"][key],
                        target["cycles"][0]["gradients"][key])
            need(native["second_backward"]["status"] == 0 and
                 len(target["cycles"]) == 2 and target["cycles"][1]["exception"] is None,
                 "both actual second backwards succeed")
            need(set(native["second_gradients"]) == set(target["cycles"][1]["gradients"]),
                 "whole second-cycle leaf gradient population")
            for key in native["second_gradients"]:
                compare(name, "second-gradient/" + key, native["second_gradients"][key],
                        target["cycles"][1]["gradients"][key])
            need(set(native["held"]) == set(target["held"]), "same complete held-first-gradient population")
            for key in native["held"]:
                compare(name, "held-first-gradient/" + key, native["held"][key], target["held"][key])
            last_operation = spec["operations"][-1]
            kind = 25 if last_operation["kind"] == "matmul" else last_operation["operation"]
            need(native["after_free"]["before"] == native["after_free"]["after"] and
                 native["after_free"]["complete_Owner_equal"] and
                 target["after_free_exception"]["type"] == "RuntimeError",
                 "actual freed graph and complete unchanged native Owner")
            if opcode == 58:
                need(native["after_free"]["status"] == 0 and native["after_free"]["value"] == 10 and
                     native["after_free"]["payload"] == [10, 0, 0, kind],
                     "freed partial58 keeps runtime10 and exact zero visit counts")
            else:
                need(native["after_free"]["status"] == 7 and native["after_free"]["value"] is None and
                     native["after_free"]["payload"] is None,
                     "freed ordinary57 keeps its atomic status7 ABI")
            need(native["transactional_after_free"]["status"] == 7 and
                 native["transactional_after_free"]["before"] == native["transactional_after_free"]["after"] and
                 native["transactional_after_free"]["complete_Owner_rollback_verified"],
                 "existing ordinary57 after-free ABI remains unchanged")
        rows.append(dict(name=name,forward_and_backward_completed=completed,
                         differing_fields=sum(d["name"] == name for d in differences)))
    complete = [r["name"] for r in rows if r["forward_and_backward_completed"]]
    incomplete = [r["name"] for r in rows if not r["forward_and_backward_completed"]]
    need(incomplete == obs["functionality_incomplete"], "all observed incomplete functions remain explicit")
    return dict(status="FAIL_STRICT_NUMERICS" if differences else "FAIL_REQUIRED_F32_CHAINS_UNSUPPORTED" if incomplete else "PASS_EXACT_F32_NONLEAF16",
        cases_observed=16,completed_cases=len(complete),numerically_qualified_cases=complete if not differences else [],
        functionality_incomplete=incomplete,comparison_fields=list(FIELDS),differences=differences,
        tensor_snapshots=sum(r["tensor"] for r in comparisons),field_comparisons=sum(r["fields"] for r in comparisons),
        absent_gradients=sum(not r["tensor"] for r in comparisons),rows=rows,comparisons=comparisons,
        old3348_image_qualification_transferred=False,all17site_qualification=False,
        native_executed_by_comparator=False,Torch_executed_by_comparator=False)
