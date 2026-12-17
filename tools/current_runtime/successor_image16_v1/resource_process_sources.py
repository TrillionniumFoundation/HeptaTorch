"""Bind every original resource process to its complete original case transport.

The original Session and all numerical/Owner methods remain unchanged. Source
adapters add an independently recorded live child identity after each original
load_inputs and require complete readback in both independent parent readers.
This source adapter does not grant family-observation or numerical PASS.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat

ADAPTER = "tests/current_runtime_resources/adapter.py"
QUALIFIER = "tests/current_runtime_resources/qualify.py"
COORDINATOR = "tests/qualify_current_runtime.py"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("original7 independent process join: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def source_paths():
    return [Path(__file__).resolve(), Path(__file__).resolve().with_name("resource_process_identity.py")]


def join_original_cases(identity, actual, actual_root, native_transports, bind):
    """Join all recorded children, all real ledgers and every original case."""
    for path in source_paths():
        bind(path)
    need(identity["status"] == "PASS_COMPLETE_INDEPENDENT_ORIGINAL_PROCESS_IDENTITIES"
         and identity["identity_from_original_live_client"] is True
         and identity["identity_from_hardware_trace"] is False
         and identity["wire_multiplicity_preserved"] is True
         and identity["request_and_response_bytes_complete"] is True,
         "the complete independent live-child and original-wire readback")
    root = Path(actual_root).absolute()
    need(root.resolve(strict=True) == root and root.is_dir() and not root.is_symlink(),
         "one real original execution root")
    cases = actual["cases"]
    need(actual["status"] == "PASS" and actual["native_executed"] is True
         and len(cases) == actual["case_count"] == actual["passed"]
         and len(cases) == len(native_transports) > 0,
         "all original numerical/resource case rows and transports")
    names = [row["name"] for row in cases]
    need(len(set(names)) == len(names) and [row["case"] for row in native_transports] == names,
         "the exact original case order and complete population")
    ledger_paths = set()
    for path in root.rglob("*"):
        need(not path.is_symlink(), "no indirect original execution member")
        if path.is_file() and path.name == "transport.json":
            need(stat.S_ISREG(path.stat().st_mode) and path.stat().st_nlink == 1,
                 "one regular original ledger")
            ledger_paths.add(str(path))
    sessions = identity["sessions"]
    need(len(sessions) == len(identity["expected_native_processes"])
         == identity["complete_native_processes"] == len(cases) == len(native_transports) > 0,
         "exactly one independent original constructor/terminal per original case")
    by_path, expected = {}, []
    for session in sessions:
        path = Path(session["files"]["transport"]["path"])
        need(path.is_absolute() and path.resolve(strict=True) == path and path.is_relative_to(root)
             and str(path) not in by_path,
             "each actual original ledger maps to exactly one independently recorded child")
        raw = bind(path, session["files"]["transport"]["sha256"])
        need(len(raw) == session["files"]["transport"]["bytes"]
             and json.loads(raw) == session["transport"], "entire original ledger equality")
        need(Path(session["launch"]["transport_directory"]) == path.parent,
             "the own live client and complete original case transport directory agree")
        image = session["expected_native_process"]
        need(session["identity"]["pid"] == session["transport"]["pid"] == image["pid"]
             and session["identity"]["start_ticks"] == image["start_ticks"]
             and session["transport"]["executable_sha256"] == image["image_sha256"]
             and session["transport"]["exit_code"] == image["exit_code"] == 0,
             "original own child, birth, image and successful terminal form one identity")
        by_path[str(path)] = session
        expected.append(image)
    need(set(by_path) == ledger_paths and expected == identity["expected_native_processes"],
         "all actual ledger files and all observed native processes match, with none omitted")
    joined, consumed = [], set()
    for case, transport in zip(cases, native_transports, strict=True):
        name = case["name"]
        need(Path(name).name == name and name not in ("", ".", ".."), "ordinary original case name")
        path = root / name / "transport/transport.json"
        need(str(path) in by_path, "every original case has its independently observed original process")
        need(str(path) not in consumed, "one complete case consumes each original process exactly once")
        consumed.add(str(path))
        session = by_path[str(path)]
        ledger = session["transport"]
        need(case["status"] == "PASS" and case["EOF_exit_code"] == transport["exit_code"] == 0
             and ledger["pid"] == transport["pid"]
             and ledger["frames"] == case["frames_before_EOF"] == transport["frames"]
             == session["expected_native_process"]["minimum_entry_calls"]
             and session["files"]["requests"]["sha256"] == transport["requests_sha256"]
             and session["files"]["responses"]["sha256"] == transport["responses_sha256"]
             and transport["response_frames"] == ledger["frames"]
             and transport["response_rows_exact"] is True,
             "the complete original case and independently decoded transport refer to the same process and bytes")
        joined.append(dict(case=name, whole_original_case_sha256=sha(encoded(case)),
            whole_original_transport_row_sha256=sha(encoded(transport)),
            original_transport_path=str(path), original_transport_sha256=session["files"]["transport"]["sha256"],
            expected_native_process=session["expected_native_process"],
            complete_request_frames=session["complete_request_frames"],
            complete_response_frames=session["complete_response_frames"]))
    need(consumed == ledger_paths, "all actual native processes are exactly the unchanged original case population")
    return dict(schema="heptatorch.original7.complete-case-process-join.v1",
        status="PASS_ALL_ORIGINAL_CASES_AND_COMPLETE_NATIVE_PROCESS_CENSUS",
        original_case_names=names, original_cases=len(cases), case_processes=joined,
        all_actual_transport_paths=sorted(ledger_paths), complete_native_processes=len(sessions),
        expected_native_processes=expected,
        native_process_identity_from_hardware_trace=False,
        whole_original_case_predicates_replaced=False,
        family_observation_qualified=False, full_original35_qualified=False)


def edit(raw, changes, rewrite):
    result = raw
    rows = []
    for label, before, after in changes:
        need(result.count(before.encode()) == 1 and after.encode() not in result,
             "one complete source anchor: " + label)
        result = result.replace(before.encode(), after.encode(), 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    old, new = rewrite.definitions(raw), rewrite.definitions(result)
    need(old.keys() == new.keys(), "the complete original definition inventory is retained")
    changed = sorted(name for name in old if old[name] != new[name])
    emitted, proof = rewrite.derive(raw, rows, changed)
    need(emitted == result and proof["whole_file_inverse_exact"], "complete source forward and inverse")
    return result, proof


def method(raw, name):
    tree = ast.parse(raw)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Adapter")
    nodes = [node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one complete original Adapter method")
    node = nodes[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno]).decode()


def adapter(raw, rewrite):
    before = method(raw, "r4_driver")
    after = before.replace("        return self.derive(path, 'resource7_r4_driver', edits, ('load_inputs',),\n",
        "        edits.append(('independent original child birth and complete wire capture',\n"
        "            '    return wire, binary, build, row, evidence\\n',\n"
        "            '    wire = resource7_process_identity(wire)\\n    return wire, binary, build, row, evidence\\n', 1))\n"
        "        return self.derive(path, 'resource7_r4_driver', edits, ('load_inputs',),\n", 1)
    after = after.replace("dict(resource7_admit=self.admit, resource7_r4_obligation=self.r4_obligation), existing)",
        "dict(resource7_admit=self.admit, resource7_r4_obligation=self.r4_obligation,\n"
        "                resource7_process_identity=lambda wire: self.process_identity.bind_session(\n"
        "                    wire, capture_directory=self.out / 'actual-process-identities',\n"
        "                    expected_image_sha256=IMAGE, bind=self.bind)), existing)", 1)
    need(after != before and after.count("resource7_process_identity=lambda wire") == 1,
         "one original R4/backward protocol binding")
    r3_before = method(raw, "r3_driver")
    r3_after = r3_before.replace("        mod = self.derive(path, 'resource7_r3_driver', edits,\n",
        "        edits.append(('independent original child birth and complete wire capture',\n"
        "            '    return wire,image,info,ref,functions\\n',\n"
        "            '    wire=resource7_process_identity(wire)\\n    return wire,image,info,ref,functions\\n', 1))\n"
        "        mod = self.derive(path, 'resource7_r3_driver', edits,\n", 1)
    r3_after = r3_after.replace("resource7_budget_proof=self.r3_budget_proof))",
        "resource7_budget_proof=self.r3_budget_proof,\n"
        "                resource7_process_identity=lambda wire: self.process_identity.bind_session(\n"
        "                    wire, capture_directory=self.out / 'actual-process-identities',\n"
        "                    expected_image_sha256=IMAGE, bind=self.bind)))", 1)
    need(r3_after != r3_before and r3_after.count("resource7_process_identity=lambda wire") == 1,
         "one original R3 protocol binding")
    return edit(raw, [
        ("load the independent live-child producer as an explicit complete source input",
         "        self.owner_domain_capture = None\n",
         "        self.owner_domain_capture = None\n"
         "        self.process_identity = self.plain(\n"
         "            self.repo / 'tools/current_runtime/successor_image16_v1/resource_process_identity.py',\n"
         "            'resource7_independent_original_child_identity')\n"),
        ("wrap original R4 and backward Session only after complete original load_inputs", before, after),
        ("wrap original R3 Session only after complete original load_inputs", r3_before, r3_after),
        ("independently read all complete original process records after unchanged execution",
         "    def finish(self):\n        owner_domain_readback =",
         "    def finish(self):\n"
         "        process_directory = self.out / 'actual-process-identities'\n"
         "        process_identity_readback = (self.process_identity.readback(process_directory, self.bind)\n"
         "                                     if process_directory.exists() else None)\n"
         "        owner_domain_readback ="),
        ("retain complete independent identities beside complete original Owner evidence",
         "            actual_owner_domain_readback=owner_domain_readback,\n",
         "            actual_owner_domain_readback=owner_domain_readback,\n"
         "            actual_process_identities=process_identity_readback,\n"),
    ], rewrite)


def qualifier(raw, rewrite):
    return edit(raw, [
        ("parent independently reads every original process before examining cases",
         "                    transports=[]\n",
         "                    identity_path=repo/'tools/current_runtime/successor_image16_v1/resource_process_identity.py'\n"
         "                    bind(identity_path)\n"
         "                    identity_reader=module(identity_path,'original7_independent_child_identity_reader')\n"
         "                    process_identity=identity_reader.readback(directory/'adaptation/actual-process-identities',bind)\n"
         "                    require(process_identity==proof['actual_process_identities'],\n"
         "                            'the complete original child identities and all wire occurrences independently replay')\n"
         "                    join_path=repo/'tools/current_runtime/successor_image16_v1/resource_process_sources.py'\n"
         "                    bind(join_path)\n"
         "                    process_join=module(join_path,'original7_complete_original_case_process_join')\n"
         "                    transports=[]\n"),
        ("all original case records and actual ledgers join the independent child population",
         "                    row.update(status='PASS',cases=actual['case_count'],checks=actual['checks'],\n",
         "                    identity_join=process_join.join_original_cases(\n"
         "                        process_identity,actual,directory/'actual',transports,bind)\n"
         "                    row['actual_process_identities']=process_identity\n"
         "                    row['actual_case_process_join']=identity_join\n"
         "                    row.update(status='PASS',cases=actual['case_count'],checks=actual['checks'],\n"),
    ], rewrite)


def coordinator(raw, rewrite):
    tree = ast.parse(raw)
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "qualify_resource7"]
    need(len(nodes) == 1, "one complete original final resource7 reader")
    before = ast.get_source_segment(raw.decode(), nodes[0])
    anchor = "        transports = row['native_transports']\n"
    replacement = """        identity_path = ROOT / 'tools/current_runtime/successor_image16_v1/resource_process_identity.py'
        inputs.bind(identity_path)
        identity_spec = importlib.util.spec_from_file_location('final_original7_independent_child_identity', identity_path)
        identity_reader = importlib.util.module_from_spec(identity_spec)
        identity_spec.loader.exec_module(identity_reader)
        process_identity = identity_reader.readback(folder / 'adaptation/actual-process-identities', inputs.bind)
        require(process_identity == proof['actual_process_identities']
                and process_identity == row['actual_process_identities'],
                'all original process records, live child births and complete wires independently replay')
        join_path = ROOT / 'tools/current_runtime/successor_image16_v1/resource_process_sources.py'
        inputs.bind(join_path)
        join_spec = importlib.util.spec_from_file_location('final_original7_complete_case_process_join', join_path)
        join_reader = importlib.util.module_from_spec(join_spec)
        join_spec.loader.exec_module(join_reader)
        process_join = join_reader.join_original_cases(process_identity, actual, folder / 'actual',
                                                       row['native_transports'], inputs.bind)
        require(process_join == row['actual_case_process_join'],
                'every original case and the entire actual ledger population bind the same own native children')
        transports = row['native_transports']
"""
    need(before.count(anchor) == 1, "one original final native transport join")
    after = before.replace(anchor, replacement, 1)
    return edit(raw, [("complete final original35 process/case rejoin is independently mandatory", before, after)], rewrite)


def apply(derived, records, rewrite):
    stages = {}
    for relative, function in ((ADAPTER, adapter), (QUALIFIER, qualifier), (COORDINATOR, coordinator)):
        before = derived[relative]
        need(records["files"][relative]["derived_sha256"] == sha(before), "complete preceding source derivation")
        after, proof = function(before, rewrite)
        records["files"][relative]["stages"].append(proof)
        records["files"][relative]["derived_sha256"] = sha(after)
        derived[relative] = after
        stages[relative] = proof
    return dict(schema="heptatorch.original7.independent-process-source-derivations.v1",
        stages=stages, complete_source_inverses_exact=True,
        original_numerical_Owner_resource_predicates_modified=False,
        original_transport_client_and_protocol_source_bytes_modified=False,
        source_only=True, native_execution_performed=False,
        full_family_trace_join_still_required=True, full_original35_qualified=False)
