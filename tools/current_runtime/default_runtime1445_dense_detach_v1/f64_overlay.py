"""F64 sqrt successor for the exact original87 request, with full raw-owner checks."""
import ast
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTROLS = "16daead20d5bf9934371a8283b18a94dc03a45d3390b346d7ef5d7019d8820d8"
ENTRY = "ba632c235c28f95fa7464673d4ca5b4f556d727712154f5d8a349e4cf7c7078b"
LEGACY = "d07fcfcc0429161ea876a28259f6acc02a8cf2a7c1b8f2113f16a240a39b7dc0"
STRICT_READER = "5619a1e99c7839d87704626e64e842ae30cdde667343ee8f5456d0583ce13bb8"
INVENTORY = "3e0aed1e794d733e701f3a2e3b63e65e0db832280962fab5ec47e43578b984c7"
LABEL = "unsupported-F64-sqrt"
LABELS = ("unsupported-F64-view-111", "same-packet-F64-public-alias-view")
WORDS = (0x3ff0000000000000, 0x8000000000000000)
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def require(value, message):
    if not value:
        raise ValueError("original87 sqrt successor: " + message)


def method(raw, class_name, name):
    lines = raw.splitlines(keepends=True)
    classes = [node for node in ast.parse(raw).body if isinstance(node, ast.ClassDef) and node.name == class_name]
    require(len(classes) == 1, "one complete owner class")
    found = [node for node in classes[0].body if isinstance(node, ast.FunctionDef) and node.name == name]
    require(len(found) == 1, "one complete method")
    node = found[0]
    return b"".join(lines[node.lineno - 1:node.end_lineno])


def overlay_inverse(inputs):
    actual = inputs.bind(Path(__file__).resolve())
    old = inputs.bind(ROOT / "tests/f64_view/legacy_successors.py", LEGACY)
    policy_raw = inputs.bind(HERE / "f64-overlay-contract.json")
    policy = json.loads(policy_raw)
    before = method(old, "EntryOverlay", "wrap_entry")
    after = method(actual, "SqrtOverlay", "wrap_entry")
    require(sha(before) == policy["original_method_sha256"] and
            sha(after) == policy["derived_method_sha256"], "complete predeclared overlay method bodies")
    restored = after
    for row in reversed(policy["replacements"]):
        previous, current = row["before"].encode(), row["after"].encode()
        require(restored.count(current) == 1, "one declared complete inverse fragment")
        restored = restored.replace(current, previous, 1)
    require(restored == before, "every original arithmetic, negation, view and refusal assertion restored")
    forward = before
    for row in policy["replacements"]:
        previous, current = row["before"].encode(), row["after"].encode()
        require(forward.count(previous) == 1, "one declared forward fragment")
        forward = forward.replace(previous, current, 1)
    require(forward == after, "full overlay source roundtrip")
    return dict(original_source_sha256=LEGACY, original_method_sha256=sha(before),
        derived_method_sha256=sha(after), contract_sha256=sha(policy_raw),
        whole_method_inverse_exact=True, all_unlisted_assertions_unchanged=True,
        declared_changes=policy["replacements"], original_entry_requests=87,
        original_old_refusal_not_credited=True)


class SqrtSuccessor:
    def __init__(self, repository, reader_directory, inputs):
        require(Path(repository).resolve(strict=True) == ROOT, "actual bound source repository")
        self.reader = Path(reader_directory).resolve(strict=True)
        raw = inputs.bind(self.reader / "controls736.py", CONTROLS)
        nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef) and node.name == "entry_controls"]
        require(len(nodes) == 1, "one unchanged complete original87 recipe")
        node = nodes[0]
        entry = b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
        require(sha(entry) == ENTRY and len(entry) == 6998, "all original87 request recipe bytes")
        inverse = overlay_inverse(inputs)
        saved_path = sys.path[:]
        try:
            sys.path.insert(0, str(ROOT / "tests"))
            reader = importlib.import_module("public_f64_sqrt_controls.reader")
            inventory = importlib.import_module("public_f64_sqrt_controls.native")
        finally:
            sys.path[:] = saved_path
        require(Path(reader.__file__).resolve() == ROOT / "tests/public_f64_sqrt_controls/reader.py"
                and Path(inventory.__file__).resolve() == ROOT / "tests/public_f64_sqrt_controls/native.py",
                "strict reference and complete inventory helpers from this candidate")
        inputs.bind(Path(reader.__file__), STRICT_READER)
        inputs.bind(Path(inventory.__file__), INVENTORY)
        inputs.bind(ROOT / "tests/half_logical/native.py")
        self.reference = reader.read_locator(ROOT, inputs)
        self.inventory, self.memory = inventory.inventory, inventory.Memory
        row = self.reference["report"]["rows"][0]
        require(row["index"] == 0 and row["spec"]["source_suite"] == "wide_neg"
                and row["spec"]["source_case_index"] == 404 and row["spec"]["native_dtype"] == 4
                and row["spec"]["operation"] == 11 and row["spec"]["torch_operation"] == "sqrt"
                and row["spec"]["input"] == dict(dtype=4, offset=0, shape=[2], storage_count=2,
                    strides=None, words=list(WORDS))
                and self.reference["blob"](row["input"]["logical"]) == struct.pack("<2Q", *WORDS),
                "same complete actual F64 request input and operation as the original87 position")
        require(self.reference["custody"]["original_eleven_checks_recomputed_from_raw_inputs"] is True,
                "unchanged full original strict Torch custody")
        self.row = row
        self.proof = dict(schema="heptatorch.original87.f64-sqrt-successor.v1", label=LABEL,
            original_controls_sha256=CONTROLS, original_entry_sha256=ENTRY, original_entry_bytes=6998,
            reference_sha256=self.reference["report_sha256"],
            reference_index=row["index"], reference_case_sha256=self.reference["case_sha256"],
            reference_locator_sha256=self.reference["locator_sha256"],
            reference_directory=self.reference["locator"]["reference_directory"],
            reference_execution=self.reference["locator"]["reference_execution"],
            source_inverse=inverse, original_request_count=87, retained_refusals=60,
            numeric_successors=25, view_successors=2, explicit_sqrt_successors=1,
            exact_unchanged_input_words=list(WORDS), actual_Torch_observation_used=True,
            host_expected_values_computed=False, old_sqrt_refusal_credited=False,
            original_entry_code_object_preserved=True, original_owner_methods_modified=False,
            all_eight_owner_tables_and_old_live_objects_checked=True,
            explicit_result_release_required=True, native_PASS_transferred=False)

    def observe(self, driver, token, expected, label):
        got = driver.n.tensor(token)
        for key in ("dtype", "shape", "strides", "numel", "element_size", "storage_bytes", "version",
                    "requires_grad", "is_leaf", "is_view", "retains_grad"):
            driver.check(label + "/" + key, got[key], expected[key])
        driver.check(label + "/device", got["device"], "cpu")
        driver.check(label + "/offset-elements", got["storage_offset_elements"], expected["storage_offset"])
        driver.check(label + "/offset-bytes", got["storage_offset_bytes"], expected["storage_offset"] * 8)
        driver.check(label + "/history-present", got["grad_fn"] is not None, expected["history_present"])
        driver.check(label + "/grad-is-none", got["grad_is_none"], True)
        driver.check(label + "/base-absent", got["base_tensor_identity"], None)
        driver.check(label + "/all-logical-bits", got["logical"], self.reference["blob"](expected["logical"]))
        driver.check(label + "/all-storage-bits", got["storage"], self.reference["blob"](expected["storage"]))
        return got

    def prepare_entry(self, original_entry):
        require(Path(original_entry.__code__.co_filename).resolve() == self.reader / "controls736.py"
                and original_entry.__name__ == "entry_controls", "complete original recipe code")
        prior = original_entry.__globals__["reject"]
        accepted = []

        def reject(driver, label, body, expected, **kwargs):
            if label != LABEL:
                return prior(driver, label, body, expected, **kwargs)
            require(expected == 7 and not kwargs and not accepted, "exact one original sqrt refusal position")
            source = driver.live["f64"]
            packet = b"HTORCH03" + struct.pack("<3Q", 1, 96, 0)
            packet += struct.pack("<8Q", 3, 11, source, 0, 0, 0, 0, 0)
            require(body == packet, "entire unchanged original unary request including reserved words")
            observed = self.observe(driver, source, self.row["input"], label + "/input")
            before, _, raw_before = driver.n.capture(label + "/complete-owner-before")
            inventory_before = self.inventory(self.memory(raw_before))
            status, records = driver.n.exchange(body, label)
            after, _, raw_after = driver.n.capture(label + "/complete-owner-after")
            driver.operations.append(dict(label=label, request_sha256=sha(body), actual_status=status,
                expected_status=0, record_count=len(records), predecessor_expected_status=7,
                successor_reference_index=self.row["index"], explicit_sqrt_successor=True))
            driver.check(label + "/actual-frame-status", status, 0)
            driver.check(label + "/one-unary-result", [row["opcode"] for row in records], [3])
            result = records[0]["value"]
            source_node = driver.owner.public_node(before, source)
            result_node = driver.owner.public_node(after, result)
            driver.owner._f64_source_unchanged(before, after, source_node)
            driver.owner.f64_role(after, result_node)
            driver.owner._f64_fresh_result(before, after, result_node, [source_node])
            node = after["nodes"][str(result_node)]
            inventory_after = self.inventory(self.memory(raw_after))
            added = {(1, result), (2, node[27]), (3, node[28])}
            driver.check(label + "/exact-fresh-T-S-V-in-eight-tables",
                         set(inventory_after) - set(inventory_before) == added, True)
            driver.check(label + "/no-old-owner-released", set(inventory_before) <= set(inventory_after), True)
            driver.check(label + "/all-old-rows-descriptors-and-storage-unchanged",
                         {key:inventory_after[key] for key in inventory_before} == inventory_before, True)
            role = "f64-sqrt-successor-result"
            require(role not in driver.live, "fresh temporary output role")
            driver.live[role] = result
            got = self.observe(driver, result, self.row["result"], label + "/result")
            for key in ("tensor_identity", "storage_identity", "native_version_identity"):
                driver.check(label + "/fresh-" + key, got[key] != observed[key], True)
            source_after = driver.n.tensor(source)
            require(set(source_after) == set(observed), "all original source observation fields")
            for key in observed:
                if key != "owner":
                    driver.check(label + "/input-unchanged/" + key, source_after[key], observed[key])
            driver.rng_unchanged(label + "/successful-sqrt")
            driver.check(label + "/live-owner-audit", driver.n.one(53)["value"], 1)
            driver.drop(role)
            _, _, released_raw = driver.n.capture(label + "/complete-owner-after-result-release")
            driver.check(label + "/release-preserves-exact-old-live-inventory",
                         self.inventory(self.memory(released_raw)) == inventory_before, True)
            driver.check(label + "/released-owner-audit", driver.n.one(53)["value"], 1)
            accepted.append(label)
            return status

        namespace = dict(original_entry.__globals__)
        namespace["reject"] = reject
        cloned = types.FunctionType(original_entry.__code__, namespace, original_entry.__name__,
                                    original_entry.__defaults__, original_entry.__closure__)
        cloned.__kwdefaults__ = original_entry.__kwdefaults__
        require(cloned.__code__ is original_entry.__code__, "all87 original recipe code bytes retained")
        return cloned, accepted


class SqrtOverlay:
    def __init__(self, previous, sqrt):
        self.previous, self.sqrt = previous, sqrt

    def __getattr__(self, name):
        return getattr(self.previous, name)

    def wrap_entry(self, original_entry):
        require(Path(original_entry.__code__.co_filename).resolve()==self.reader/'controls736.py'
            and original_entry.__name__=='entry_controls','complete unchanged original87 entry code')
        original_entry,accepted_sqrt=self.sqrt.prepare_entry(original_entry)
        original_entry,accepted_views=self.view.prepare_entry(original_entry,original_entry.__globals__['WIRE'])
        original_reject=original_entry.__globals__['reject'];accepted=[]
        arithmetic_globals=self.arithmetic.wrap_entry.__func__.__globals__
        arithmetic_labels=arithmetic_globals['LABELS'];fe=arithmetic_globals['FE'];retained_bool=arithmetic_globals['RETAINED_BOOL']
        def reject(driver,label,body,expected,**kwargs):
            if label not in self.rows:return original_reject(driver,label,body,expected,**kwargs)
            require(not kwargs and expected==7 and label==arithmetic_labels[len(accepted)],
                'only the23 exact ordered original arithmetic requests receive successors')
            status=(self.fe_success(driver,label,body,expected,original_entry.__globals__['WIRE'])
                if label==fe else self.single_success(driver,label,body,expected))
            accepted.append(label);return status
        namespace=dict(original_entry.__globals__);namespace['reject']=reject
        clone=types.FunctionType(original_entry.__code__,namespace,original_entry.__name__,
            original_entry.__defaults__,original_entry.__closure__);clone.__kwdefaults__=original_entry.__kwdefaults__
        cloned,accepted_neg=self.negation.prepare_entry(clone)
        require(cloned.__code__ is original_entry.__code__,'all original87 recipe code preserved through all three hooks')
        def execute(driver):
            require(not driver.operations and not accepted and not accepted_neg and not accepted_views and not accepted_sqrt,'fresh complete87 entry-only driver')
            details=cloned(driver)
            require(details['actual_refusals']==len(driver.operations)==87 and accepted==list(arithmetic_labels)
                and accepted_neg==['unsupported-F64-neg'] and accepted_views==list(LABELS) and accepted_sqrt==[LABEL],
                'every original request and each exact successor executed')
            successful=[row for row in driver.operations if row['expected_status']==0]
            retained=[row for row in driver.operations if row['expected_status']!=0]
            expected_labels=list(arithmetic_labels[:-1])+[LABEL,'unsupported-F64-neg',fe]
            require(len(retained)==60 and [row['label'] for row in successful if row['label'] not in LABELS]==expected_labels
                and [row['label'] for row in successful if row['label'] in LABELS]==list(LABELS)
                and len(successful)==27 and all(row['actual_status']==row['expected_status'] for row in driver.operations),
                'exact60 original refusals,25 explicit numeric successors and2 explicit view successors')
            bool_rows=[row for row in retained if row['label'] in retained_bool]
            require([row['label'] for row in bool_rows]==list(retained_bool)
                and all(row['actual_status']==7 and row['record_count']==0 for row in bool_rows),
                'both actual Bool subtraction refusals retain the exact original contract')
            return dict(details,actual_refusals=60,actual_successful_negations=1,
                actual_successful_mixed_arithmetic=23,actual_successful_FE_arithmetic=1,
                actual_successful_views=2,original_entry_requests=87,negation_successor=self.negation.proof,
                public_f64_arithmetic_successor=self.proof,public_f64_view_successor=self.view.proof,
                actual_successful_sqrts=1,explicit_f64_sqrt_successor=self.sqrt.proof)
        return execute


def adapter_type(original_type, repository, reader_directory):
    class Adapter(original_type):
        def bind_package(self, inputs):
            digest = super().bind_package(inputs)
            inputs.bind(Path(__file__).resolve())
            self.f64_sqrt_successor = SqrtSuccessor(repository, reader_directory, inputs)
            self.public_f64_arithmetic_successor = SqrtOverlay(
                self.public_f64_arithmetic_successor, self.f64_sqrt_successor)
            active = types.ModuleType("current_f64_explicit_sqrt_successor_controls")
            active.__dict__.update(self.current_controls.__dict__)
            active.entry_controls = self.public_f64_arithmetic_successor.wrap_entry(self.current_controls.entry_controls)
            sys.modules["controls"] = active
            return digest

        def candidate_admission(self, directory, inputs):
            result = super().candidate_admission(directory, inputs)
            result.update(explicit_f64_sqrt_successor=self.f64_sqrt_successor.proof,
                retained_refusals=60, actual_numeric_successors=25, actual_view_successors=2,
                actual_sqrt_successors=1, unchanged_other_refusal_expectations=58)
            return result
    return Adapter


class DenseF64Overlay:
    def __init__(self,previous,dense):
        self.previous,self.dense=previous,dense

    def __getattr__(self,name):
        return getattr(self.previous,name)

    def wrap_entry(self, original_entry):
        require(Path(original_entry.__code__.co_filename).resolve()==self.reader/'controls736.py'
            and original_entry.__name__=='entry_controls','complete unchanged original87 entry code')
        original_entry,accepted_detach=self.dense.prepare_entry(original_entry)
        original_entry,accepted_sqrt=self.sqrt.prepare_entry(original_entry)
        original_entry,accepted_views=self.view.prepare_entry(original_entry,original_entry.__globals__['WIRE'])
        original_reject=original_entry.__globals__['reject'];accepted=[]
        arithmetic_globals=self.arithmetic.wrap_entry.__func__.__globals__
        arithmetic_labels=arithmetic_globals['LABELS'];fe=arithmetic_globals['FE'];retained_bool=arithmetic_globals['RETAINED_BOOL']
        def reject(driver,label,body,expected,**kwargs):
            if label not in self.rows:return original_reject(driver,label,body,expected,**kwargs)
            require(not kwargs and expected==7 and label==arithmetic_labels[len(accepted)],
                'only the23 exact ordered original arithmetic requests receive successors')
            status=(self.fe_success(driver,label,body,expected,original_entry.__globals__['WIRE'])
                if label==fe else self.single_success(driver,label,body,expected))
            accepted.append(label);return status
        namespace=dict(original_entry.__globals__);namespace['reject']=reject
        clone=types.FunctionType(original_entry.__code__,namespace,original_entry.__name__,
            original_entry.__defaults__,original_entry.__closure__);clone.__kwdefaults__=original_entry.__kwdefaults__
        cloned,accepted_neg=self.negation.prepare_entry(clone)
        require(cloned.__code__ is original_entry.__code__,'all original87 recipe code preserved through all three hooks')
        def execute(driver):
            require(not driver.operations and not accepted and not accepted_neg and not accepted_views and not accepted_sqrt and not accepted_detach,'fresh complete87 entry-only driver')
            details=cloned(driver)
            require(details['actual_refusals']==len(driver.operations)==87 and accepted==list(arithmetic_labels)
                and accepted_neg==['unsupported-F64-neg'] and accepted_views==list(LABELS) and accepted_sqrt==[LABEL]
                and accepted_detach==self.dense.labels==['unsupported-F64-detach'],
                'every original request and each exact successor executed')
            successful=[row for row in driver.operations if row['expected_status']==0]
            retained=[row for row in driver.operations if row['expected_status']!=0]
            expected_labels=list(arithmetic_labels[:-1])+[LABEL,'unsupported-F64-neg','unsupported-F64-detach',fe]
            require(len(retained)==59 and [row['label'] for row in successful if row['label'] not in LABELS]==expected_labels
                and [row['label'] for row in successful if row['label'] in LABELS]==list(LABELS)
                and len(successful)==28 and all(row['actual_status']==row['expected_status'] for row in driver.operations),
                'exact59 original refusals,25 explicit numeric successors,2 explicit views and1 explicit detach')
            bool_rows=[row for row in retained if row['label'] in retained_bool]
            require([row['label'] for row in bool_rows]==list(retained_bool)
                and all(row['actual_status']==7 and row['record_count']==0 for row in bool_rows),
                'both actual Bool subtraction refusals retain the exact original contract')
            lifecycle=[self.dense.lifecycle(driver,self.dense.rows[label]) for label in self.dense.labels]
            require(len(lifecycle)==1 and len(driver.operations)==87,'one separate lifetime leaves original87 census unchanged')
            return dict(details,actual_refusals=59,actual_successful_negations=1,
                actual_successful_mixed_arithmetic=23,actual_successful_FE_arithmetic=1,
                actual_successful_views=2,original_entry_requests=87,negation_successor=self.negation.proof,
                public_f64_arithmetic_successor=self.proof,public_f64_view_successor=self.view.proof,
                actual_successful_sqrts=1,explicit_f64_sqrt_successor=self.sqrt.proof,
                actual_successful_detaches=1,explicit_dense_detach_successor=self.dense.proof,
                dense_detach_lifecycle=lifecycle,separate_dense_lifecycle_cases=1,original87_requests_unchanged=True)
        return execute
