import ast, copy, hashlib, json, os, pathlib, stat, sys, traceback, types

RAW = sys.stdin.buffer.read()
Q = json.loads(RAW)
assert Q["host"] == "desktop"
O = pathlib.Path(Q["output"])
assert O.is_absolute() and str(O).startswith("/home/qian-qi/HeptaTorch-work/r46-requires-grad-property-numeric-v1/")
assert not O.exists()
O.mkdir(parents=True, exist_ok=False)
ROOT = str(O.resolve())

def audit(event, args):
    if event in ("subprocess.Popen", "os.system", "os.fork", "os.posix_spawn", "ctypes.dlopen") or event.startswith("socket."):
        raise RuntimeError("static preparation forbids process/network/native execution: " + event)
    if event == "open":
        target, mode = args[0], args[1] or ""
        flags = args[2] if len(args) > 2 else 0
        writing = any(c in mode for c in "wax+") or bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
        if writing:
            assert not isinstance(target, int)
            assert os.path.abspath(os.fspath(target)).startswith(ROOT + os.sep), ("write outside isolated proposal", target)
    if event in ("os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.replace"):
        for target in args[:2] if event in ("os.rename", "os.replace") else args[:1]:
            if isinstance(target, (str, bytes, os.PathLike)):
                path = os.path.abspath(os.fsdecode(target))
                assert path == ROOT or path.startswith(ROOT + os.sep), ("mutation outside isolated proposal", event, path)
sys.addaudithook(audit)

def enc(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()

def ident(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def verify_raw(data, pin):
    assert ident(data) == {"bytes": pin["bytes"], "sha256": pin["sha256"]}
    return data

def read(pin):
    path = pathlib.Path(pin["path"])
    st = path.lstat()
    assert stat.S_ISREG(st.st_mode) and st.st_nlink == 1
    return verify_raw(path.read_bytes(), pin)

def put(rel, data):
    if isinstance(data, str):
        data = data.encode()
    path = O / rel
    assert str(path.absolute()).startswith(ROOT + os.sep)
    path.parent.mkdir(parents=True, exist_ok=True)
    assert not path.exists()
    path.write_bytes(data)
    assert path.read_bytes() == data
    return dict(path=str(path), **ident(data))

def putj(rel, obj):
    return put(rel, enc(obj))

def pyslice(text, node):
    lines = text.splitlines(True)
    first = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", ())])
    return "".join(lines[first - 1:node.end_lineno])

def cpp_function(text, declaration):
    start = text.index(declaration)
    opening = text.index("{", start)
    level, quoted, escaped = 0, None, False
    for position in range(opening, len(text)):
        c = text[position]
        if quoted:
            if escaped:
                escaped = False
            elif c == "\\":
                escaped = True
            elif c == quoted:
                quoted = None
            continue
        if c in ("'", '"'):
            quoted = c
        elif c == "{":
            level += 1
        elif c == "}":
            level -= 1
            if level == 0:
                end = position + 1
                if text[end:end+1] == "\n":
                    end += 1
                return text[start:end]
    raise AssertionError("unterminated C++ function")

def whole_inverse(before, after, stem, T):
    at = before.index(T.ANCHOR) + len(T.ANCHOR)
    assert before[:at] + T.ADDITION + before[at:] == after
    assert after[:at] + after[at+len(T.ADDITION):] == before
    assert T.inverse(after) == before and T.transform(before) == after
    byte_at = len(before[:at].encode())
    return {
        "whole_before": put(stem + "/before.py", before),
        "whole_after": put(stem + "/after.py", after),
        "before_identity": ident(before.encode()), "after_identity": ident(after.encode()),
        "exact_edits": [{"before_offset": byte_at, "after_offset": byte_at, "before": "", "after": T.ADDITION}],
        "whole_forward_and_reverse_checked": True,
        "all_bytes_outside_one_insertion_equal": True,
    }

def run():
    controller = put("CONTROLLER.py", Q["controller"])
    request = put("REQUEST.json", RAW)
    transform = put("TRANSFORM.py", Q["transform"])
    verifier = put("INDEPENDENT_VERIFIER.py", Q["verifier"])
    regression = put("regression_real_native.py", Q["regression"])
    for name, source in (("CONTROLLER.py", Q["controller"]), ("TRANSFORM.py", Q["transform"]),
                         ("INDEPENDENT_VERIFIER.py", Q["verifier"]), ("regression_real_native.py", Q["regression"])):
        compile(source, str(O / name), "exec")
    T, V = types.ModuleType("requires_grad_transform"), types.ModuleType("requires_grad_independent_verifier")
    exec(compile(Q["transform"], str(O / "TRANSFORM.py"), "exec"), T.__dict__)
    exec(compile(Q["verifier"], str(O / "INDEPENDENT_VERIFIER.py"), "exec"), V.__dict__)

    raw_index = verify_raw(Q["frozen_index"]["whole"].encode(), Q["frozen_index"]["pin"])
    raw_report = verify_raw(Q["frozen_report"]["whole"].encode(), Q["frozen_report"]["pin"])
    I, R = json.loads(raw_index), json.loads(raw_report)
    assert I["functions"] == 4410 and I["external_calls"] == 24231 and I["unit_count"] == 64
    assert I["source_files"] == 82 and len(I["source82"]) == 82
    assert I["client_files"] == 14 and len(I["client14"]) == 14
    assert R["all14_original_limits"] == Q["limits"] and len(Q["limits"]) == 14
    cached_index = put("inputs/FROZEN_4410_SOURCE_INDEX.json", raw_index)
    cached_report = put("inputs/FROZEN_4410_STATIC_REPORT.json", raw_report)
    target = "heptatorch/_tensor.py"
    before_raw = verify_raw(Q["frozen_client"]["whole"].encode(), Q["frozen_client"]["pin"])
    assert {k: I["client14"][target][k] for k in ("bytes", "sha256")} == ident(before_raw)
    before = before_raw.decode()
    main_before = Q["current_main"]["whole"]
    assert git_blob(main_before.encode()) == Q["current_main"]["git_blob"]

    upstream = {}
    for key, rec in Q["upstream_downloads"].items():
        raw = rec["whole"].encode()
        assert git_blob(raw) == rec["git_blob"]
        upstream[key] = {"original_git_blob": rec["git_blob"], "url": rec["url"],
                         "local": put("upstream/" + key, raw)}
    cpp = Q["upstream_downloads"]["python_variable.cpp"]["whole"]
    errors = Q["upstream_downloads"]["error_messages.h"]["whole"]
    setter = cpp_function(cpp, "static int THPVariable_set_requires_grad(")
    setter_pin = put("upstream/THPVariable_set_requires_grad.cpp", setter)
    variable = Q["upstream_variable"]["whole"]
    verify_raw(variable.encode(), Q["upstream_variable"]["pin"])
    assert git_blob(variable.encode()) == Q["upstream_variable"]["git_blob"]
    variable_pin = put("upstream/variable.cpp", variable)
    method = cpp_function(variable, "void VariableHooks::requires_grad_(")
    assert "self.is_leaf() || _requires_grad" in method
    assert "self.set_requires_grad(_requires_grad)" in method
    method_pin = put("upstream/VariableHooks_requires_grad_.cpp", method)

    test_raw = read(Q["upstream_test_desktop"])
    assert git_blob(test_raw) == Q["upstream_test_desktop"]["git_blob"]
    test_text = test_raw.decode()
    wanted = {
        "test_requires_grad_", "test_no_requires_grad_inplace",
        "test_attribute_deletion", "test_set_requires_grad_only_for_floats",
    }
    methods = {}
    for cls in ast.parse(test_text).body:
        if not isinstance(cls, ast.ClassDef):
            continue
        for node in cls.body:
            if isinstance(node, ast.FunctionDef) and node.name in wanted:
                name = cls.name + "." + node.name
                assert name not in methods
                methods[name] = {
                    "complete_body_with_decorators": put("upstream/methods/" + name + ".py", pyslice(test_text, node)),
                    "name": node.name, "class": cls.name,
                    "original_file": Q["upstream_test_desktop"], "executed": False,
                }
    assert len(methods) == 4 and {x["name"] for x in methods.values()} == wanted

    after, main_after = T.transform(before), T.transform(main_before)
    frozen_result = V.verify(before, after, T.ADDITION, setter, errors)
    main_result = V.verify(main_before, main_after, T.ADDITION, setter, errors)
    frozen_delta = whole_inverse(before, after, "frozen4410-client", T)
    main_delta = whole_inverse(main_before, main_after, "main-client", T)
    main_delta.update({k: v for k, v in Q["current_main"].items() if k != "whole"})
    main_delta["note"] = "A separate one-insertion projection; not replacement of main by frozen4410."
    fragment = put("client-fragment/" + target, after)
    candidate = copy.deepcopy(I["client14"])
    candidate[target] = fragment
    restored = copy.deepcopy(candidate)
    restored[target] = copy.deepcopy(I["client14"][target])
    assert restored == I["client14"]
    assert all(candidate[r] == I["client14"][r] for r in candidate if r != target)
    source_before, source_after = copy.deepcopy(I["source82"]), copy.deepcopy(I["source82"])
    assert source_before == source_after
    client_manifest = putj("CLIENT14_MANIFEST.json", {
        rel: {k: rec[k] for k in ("bytes", "sha256")} for rel, rec in candidate.items()})
    both_inverse = putj("MAIN_AND_FROZEN4410_EXACT_CLIENT_FORWARD_INVERSES.json", {
        "current_main": main_delta, "frozen4410": frozen_delta,
        "same_exact_addition": T.ADDITION, "same_transform": transform,
        "all_original_module_AST_and_unchanged_function_bytes": True,
    })
    identity = putj("SOURCE82_CLIENT14_UNCHANGED_MEMBERSHIP_AND_CLIENT_INVERSE.json", {
        "source82_before": source_before, "source82_after": source_after,
        "client14_before": I["client14"], "client14_after": candidate,
        "changed_client_whole_inverse": frozen_delta,
        "all82_source_identity_records_unchanged": True,
        "all13_other_client_identity_records_unchanged": True,
        "all96_original_files_reread_on_desktop": False,
        "original_source_host": "ai395",
        "desktop_materializes_only_changed_client_and_cached_contracts": True,
        "full_client14_directory_materialized": False,
        "source82_embedded_client_stays_original": True,
        "actual_source": None, "actual_cold": None, "actual_native_regression": None,
    })

    native_contracts = {}
    for name, rec in Q["cached_native_function_reads"].items():
        whole = rec["whole"]
        assert whole.startswith("fn " + name + "(") and whole.endswith("\nend\n")
        assert whole.count("\nend\n") == 1
        native_contracts[name] = {
            "whole": put("unchanged-native-contracts/" + name + ".hepta", whole),
            "source_owner": I["source82"]["tools/current_runtime/source/units/scan3920v1_25.hepta"],
            "origin": "complete function from the earlier successful H read; no current ai395 reread",
            "modified": False,
        }
    btree = ast.parse(before)
    tc = next(n for n in btree.body if isinstance(n, ast.ClassDef) and n.name == "Tensor")
    client_methods = {}
    for name in ("metadata", "_metadata_native", "is_leaf", "requires_grad_"):
        nodes = [n for n in tc.body if isinstance(n, ast.FunctionDef) and n.name == name]
        assert len(nodes) == 1
        client_methods[name] = put("unchanged-client-contracts/" + name + ".py", pyslice(before, nodes[0]))
    native_contract = putj("COMMAND90_AND_PUBLIC_GETTER_REUSE.json", {
        "method_command": 90, "native_owner": I["source82"]["tools/current_runtime/source/units/scan3920v1_25.hepta"],
        "unchanged_native_functions_read": native_contracts, "unchanged_client_functions": client_methods,
        "new_client_calls_in_order": ["metadata()", "is_leaf", "requires_grad_(value)"],
        "all_checks_and_command_under_existing_session_gate": True,
        "original_public_is_leaf_autograd_refresh_retained": True,
        "native_source_changes": 0, "new_HIA_definitions_or_imports_or_exports": 0,
        "source_module_counts_and_limits_unchanged_by_identity": True,
        "no_Python_requires_flag_cache_or_numeric_fallback": True,
        "legacy_named_delegate_copy_does_not_enable_F64_or_highrank": True,
        "native_execution": False,
    })
    contract = putj("CONTRACT_AND_FINITE_SOURCE_REVIEW.json", {
        "status": "FINITE_SOURCE_CONTRACT_REVIEW_ONLY_NATIVE_REGRESSION_NOT_EXECUTED",
        "fixed_upstream_commit": Q["upstream_commit"], "upstream_files": upstream,
        "variable_cpp": variable_pin, "attribute_setter": setter_pin, "method_cpp": method_pin,
        "original_complete_test_methods": methods,
        "properties": {
            "strict_bool_and_deletion": {"exception": "RuntimeError", "message": V.BOOL_ERROR},
            "nonleaf_attribute_true": {"exception": "RuntimeError", "message": V.LEAF_TRUE_ERROR},
            "nonleaf_attribute_false": {"exception": "RuntimeError", "message": V.LEAF_FALSE_ERROR},
            "nondifferentiable_true": {"exception": "RuntimeError", "message": V.DTYPE_ERROR},
            "method_nonleaf_true": "original native no-op, with original Tensor returned",
            "leaf_assignment": "original command90 updates native state; no client cache",
        },
        "admitted_positive_scope": "ordinary F32, rank0..4, existing real is_leaf guard",
        "negative_dtype_scope": "existing bool/int64/uint8: enable rejected; False delegates existing native route",
        "excluded": ["F64", "complex", "highrank", "regression72", "VM", "Saved24", "manual memory witness", "custom Tensor/torch_function"],
        "static_results": {"current_main": main_result, "frozen4410": frozen_result},
        "original_upstream_methods_executed": False,
    })

    required_cases = [
        "leaf_true_false_true_native_state_and_data", "nonleaf_attribute_",
        "unchanged_method_nonleaf_true_noop", "unchanged_method_nonleaf_false",
        "non_bool_", "attribute_deletion", "non_differentiable_dtype_enable",
        "non_differentiable_dtype_false_original_native_noop",
    ]
    for case in required_cases:
        assert case in Q["regression"]
    unbound = putj("REAL_NATIVE_REGRESSION_UNBOUND.json", {
        "status": "PREPARED_NOT_EXECUTED",
        "actual_source": None, "actual_cold": None, "actual_native_image": None,
        "actual_native_image_sha256": None, "actual_complete_client14_root": None,
        "actual_native_regression": None, "script": regression, "client_manifest": client_manifest,
        "declared_cli": ["/usr/bin/python3", "-I", "-B", "-S", str(O / "regression_real_native.py"),
                         "--client-root", None, "--binary", None, "--binary-sha256", None,
                         "--output", str(O.parent / "native-regression-v1")],
        "required_complete_actual14_and_image_before_native_start": True,
        "finite_case_count_when_actually_run": 13,
        "no_original_upstream_score_or_source_cold_graph_GC_claim": True,
        "compiler_source_cold_Torch_execution": False,
    })
    readme = put("README.md", Q["readme"])
    assert read(Q["upstream_test_desktop"]) == test_raw
    assert T.inverse(after) == before and T.inverse(main_after) == main_before
    report = {
        "status": "PASS_CLIENT_REQUIRES_GRAD_ATTRIBUTE_STATIC_ONLY",
        "execution_host": "desktop", "source_origin_host": "ai395",
        "controller": controller, "request": request, "transform": transform, "verifier": verifier,
        "cached_source_index": cached_index, "cached_static_report": cached_report,
        "source82_files": 82, "external_client_files": 14, "source82_identity_map_unchanged": True,
        "only_changed_client": target, "changed_client_fragment": fragment,
        "full_client14_directory_materialized": False,
        "all96_source_client_bytes_reread_on_desktop": False,
        "cached_changed_client_and_fixed_upstream_bytes_rehashed": True,
        "current_main": {k: v for k, v in Q["current_main"].items() if k != "whole"},
        "functions": I["functions"], "external_calls": I["external_calls"], "units": I["unit_count"],
        "all14_original_limits": Q["limits"], "changed_HIA_functions": [], "changed_HIA_owners": [],
        "frozen_client_before": ident(before.encode()), "frozen_client_after": ident(after.encode()),
        "main_client_before": ident(main_before.encode()), "main_client_after": ident(main_after.encode()),
        "exact_added_bytes_each": len(T.ADDITION.encode()),
        "whole_client_forward_inverse": both_inverse, "all82_14_identity_and_inverse": identity,
        "command90_reuse": native_contract, "contract": contract,
        "finite_static_results": {"current_main": main_result, "frozen4410": frozen_result},
        "real_native_regression": unbound, "readme": readme,
        "source_admission_executed": False, "compiler_executed": False, "cold_executed": False,
        "native_executed": False, "Torch_executed": False, "upstream_method_executed": False,
        "new_qualified_count": 0, "old_ai395_status_reused_as_desktop_status": False,
        "original_frozen_tree_and_running_jobs_modified": False,
    }
    report_pin = putj("REPORT.json", report)
    members = {str(p.relative_to(O)): dict(path=str(p), **ident(p.read_bytes()))
               for p in sorted(O.rglob("*")) if p.is_file()}
    manifest = putj("FILES.json", {"members": members, "count": len(members), "bytes": sum(v["bytes"] for v in members.values())})
    handoff = putj("HANDOFF.json", {
        "status": report["status"], "execution_host": "desktop",
        "scope": "ordinary F32 requires_grad attribute client-only candidate",
        "report": report_pin, "files_manifest": manifest, "controller": controller, "request": request,
        "transform": transform, "verifier": verifier, "client_fragment": fragment,
        "main_candidate": main_delta["whole_after"], "complete_client_inverse": both_inverse,
        "all82_14_identity": identity, "command90_reuse": native_contract, "contract": contract,
        "regression_script": regression, "actual_regression_unbound": unbound,
        "actual_native_regression": None, "actual_source": None, "actual_cold": None,
        "original14_limits_preserved": True, "no_HIA_or_Git_or_running_job_change": True,
    })
    print(json.dumps({"status": report["status"], "host": "desktop", "handoff": handoff,
                      "report": report_pin, "added_bytes_each_context": len(T.ADDITION.encode()),
                      "actual_native_regression": None}, sort_keys=True))

try:
    run()
except BaseException as error:
    failure = {"status": "FAIL_STATIC_PROPOSAL_PREPARATION", "host": "desktop",
               "exception": type(error).__name__, "message": str(error),
               "traceback": traceback.format_exc(), "request_identity": ident(RAW)}
    path = O / "FAILURE.json"
    if not path.exists():
        path.write_bytes(enc(failure))
    raise
