"""Exact original F64/Half opcode55 successors on one separately admitted image.

Only the three fixed original refusal labels enter this successor. The original
entry_controls code object is retained, and every other request is delegated to
the existing observer chain. This module grants no whole-entry or Original35 PASS.
"""
import ast
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEPENDENCIES = {
    "support.py": "96d04134a5ab33763183d364fb8a5ebc28c94ace2dfbb41b530690b611ce0475",
    "collect.py": "fdb28b584a79815a5d31ff93871c737bc70c2ba4ea135a6bb052f697c1239633",
    "reference_binding.py": "bf73a3bb9f36a1563bf42c04c8e5d979aa401f5a79154c837ffed66ed9ad3e4c",
    "replay.py": "872ff07cab1170b5d625200265ce4a94fc63273a25dcd7f882c597ad64207c12",
    "qualify.py": "8f32da95925b3dc3d2922583091917f3f486958633997a13789a80bb7c9e99d3"
}
CONTROLS = {
    "f64": ("16daead20d5bf9934371a8283b18a94dc03a45d3390b346d7ef5d7019d8820d8",
            "ba632c235c28f95fa7464673d4ca5b4f556d727712154f5d8a349e4cf7c7078b"),
    "half": ("5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b",
             "7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a"),
}
SLOTS = {
    "unsupported-half5-data-alias": (5, "F16", "half", "003c0080"),
    "unsupported-half6-data-alias": (6, "BF16", "half", "803f0080"),
    "unsupported-F64-data-alias": (4, "f64", "f64", "000000000000f03f0000000000000080"),
}


def need(ok, message):
    if not ok:
        raise ValueError("original data-alias successor: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dependencies(repository=ROOT):
    """Load the unchanged fixed3 package without replacing another suite's imports."""
    directory = Path(repository) / "tests/current_data_alias_v1"
    saved_path = list(sys.path)
    names = ("support", "collect", "reference_binding", "replay")
    previous = {name: sys.modules.get(name) for name in names}
    loaded = {}
    try:
        for filename, expected in DEPENDENCIES.items():
            path = directory / filename
            raw = path.read_bytes()
            need(sha(raw) == expected, "complete unchanged fixed3 helper: " + filename)
            name = path.stem
            module = types.ModuleType("original35_alias_" + name)
            module.__file__ = str(path)
            if name in names:
                sys.modules[name] = module
            exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
            loaded[name] = module
    finally:
        sys.path[:] = saved_path
        for name, old in previous.items():
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old
    return types.SimpleNamespace(**loaded)


class Current:
    """Require the existing complete build, reference and fixed3 predicate readers."""
    def __init__(self, repository, build_report, binary, reference, admission, admission_sha):
        self.repository = Path(repository).resolve(strict=True)
        self.build_report = Path(build_report).resolve(strict=True)
        self.binary = Path(binary).resolve(strict=True)
        self.reference_directory = Path(reference).resolve(strict=True)
        self.admission = Path(admission).resolve(strict=True)
        self.admission_sha = admission_sha
        self.modules = dependencies(self.repository)
        self.support = self.modules.support
        self.bound, self.build, self.source = self.support.build_admission(
            self.repository, self.build_report, self.binary, self.admission, admission_sha)
        self.rows, self.reference = self.modules.reference_binding.verify(self.reference_directory)
        self.library = self.support.frozen_modules()
        self.recipe = self.library.case.DenseDataAlias(self.rows, self.reference, self.library.physical)
        self.owner, self.owner_derivation = self.support.bound_owner(
            self.bound["source_sha256"], self.bound["native_sha256"], self.bound["functions"])
        self.original_package = self.support.producer_inventory()
        self.inputs = {}
        self.read(Path(__file__).resolve())
        for group, (whole, _) in CONTROLS.items():
            self.read(self.repository / "tools/current_runtime/rankn_original35_common_v1/original"
                      / (group + "_controls.py"), whole)
        self.rows_by_label = {row["spec"]["original_label"]: row for row in self.rows}
        need(list(self.rows_by_label) == list(SLOTS), "exact three fixed original input rows")
        self.proof = dict(source_sha256=self.bound["source_sha256"],
            native_sha256=self.bound["native_sha256"], functions=self.bound["functions"],
            build=self.build, reference=self.reference,
            fixed3_owner_derivation=self.owner_derivation,
            qualified_data_alias_body_unchanged=True,
            original_control_sources={key: dict(whole_sha256=value[0], entry_sha256=value[1])
                                      for key, value in CONTROLS.items()})

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = self.support.read(path)
        pin = self.support.identity(path)
        need(expected is None or pin["sha256"] == expected, "whole original source pin: " + str(path))
        need(self.inputs.setdefault(str(path), pin) == pin, "one unchanged complete input")
        return raw

    def recheck(self):
        again = self.support.build_admission(self.repository, self.build_report, self.binary,
                                            self.admission, self.admission_sha)
        need(again == (self.bound, self.build, self.source), "same complete admitted source and cold artifacts")
        need(self.modules.reference_binding.verify(self.reference_directory) == (self.rows, self.reference),
             "same complete fresh reference and process records")
        need(self.support.producer_inventory() == self.original_package, "unchanged frozen fixed3 package")
        for path, pin in self.inputs.items():
            need(self.support.identity(path) == pin, "unchanged complete successor input: " + path)


class Successor:
    def __init__(self, current):
        self.current = current
        self.rows = current.rows_by_label
        self.proof = dict(schema="heptatorch.original35.data-alias-entry-successor.v1",
            current=current.proof, original_labels=list(SLOTS), original_opcode=55,
            predecessor_expected_status=7, successor_expected_status=0, completed=[],
            original_entry_code_changed=False, other_refusal_predicates_replaced=False,
            separate_original_fixed3_lifetimes_required=True,
            complete_original47_48_entrances_executed=False,
            original35_qualified=False, full_pytorch_rewrite_complete=False)

    def observe(self, driver, token, expected, label):
        _, before, before_raw = driver.n.capture(label + "/before-read")
        result = self.current.library.case.compare(driver, token, expected, label)
        _, after, after_raw = driver.n.capture(label + "/after-read")
        need(before_raw == after_raw, "successful metadata reads preserve every Owner byte")
        return result

    def frame(self, driver, wire, command, label, expected=0):
        before, bref, braw = driver.n.capture(label + "/before")
        body = wire.packet([command])
        status, results = driver.n.exchange(body, label)
        after, aref, araw = driver.n.capture(label + "/after")
        driver.check(label + "/status", status, expected)
        if expected:
            need(results == [] and braw == araw and bref["pointer"] == aref["pointer"],
                 "original stale-capability refusal preserves complete Owner bytes and address")
        else:
            need(len(results) == 1 and results[0]["opcode"] == command[0]
                 and results[0]["payload"] == b"", "one exact native result with empty payload")
        return results, (before, bref, braw), (after, aref, araw)

    def request(self, label, body, expected, driver, wire):
        need(label in SLOTS and expected == 7, "one exact retained historical refusal")
        dtype, role, _, literal = SLOTS[label]
        need(role in driver.live, "original public source role is live")
        source = driver.live[role]
        need(body == wire.packet([(55, source)])
             == self.current.library.case.packet(55, source),
             "complete original opcode55 packet and current original capability")
        row = self.rows[label]
        need(row["spec"]["dtype"] == dtype and row["spec"]["physical_hex"] == literal,
             "unchanged exact original dense2 input bytes")
        return source, dtype, row

    def success(self, driver, label, body, expected, wire):
        source, dtype, row = self.request(label, body, expected, driver, wire)
        need(driver.n.s.actual_image_sha256 == self.current.bound["native_sha256"],
             "actual current process image, separately admitted before native requests")
        prior = self.observe(driver, source, row["before"]["input"], label + "/original-input")
        records, before, after = self.frame(driver, wire, (55, source), label)
        alias = records[0]["value"]
        need(alias not in driver.live.values(), "new distinct public data-alias capability")
        physical = self.current.library.physical
        creation = physical.data_aliased(self.current.owner, before[0], before[2],
                                        after[0], after[2], source, alias, dtype)
        source_now = self.observe(driver, source, row["aliased"]["input"], label + "/source")
        alias_now = self.observe(driver, alias, row["aliased"]["output"], label + "/alias")
        for key in ("native_public_token", "native_node", "tensor_identity", "native_version_identity"):
            need(source_now[key] != alias_now[key], "distinct Tensor and Version identities: " + key)
        need(source_now["storage_identity"] == alias_now["storage_identity"],
             "actual data alias shares Storage and has its own Version")
        records, release_before, release_after = self.frame(
            driver, wire, (41, alias), label + "/release-temporary-alias")
        need(records[0]["value"] == 1, "actual temporary alias release acknowledgment")
        release = physical.released(self.current.owner, release_before[0], release_before[2],
                                    release_after[0], release_after[2], alias, dtype)
        restored = self.observe(driver, source, row["before"]["input"], label + "/restored-original")
        need(set(prior) == set(restored), "complete original public observation field set")
        for key in prior:
            if key != "owner":
                driver.check(label + "/original-preserved/" + key, restored[key], prior[key])
        old = physical.dense(self.current.owner, before[0], source, dtype)
        new = physical.dense(self.current.owner, release_after[0], source, dtype)
        need(old == new, "all original Tensor, Storage and Version descriptor/row words restored")
        for opcode in (13, 55):
            self.frame(driver, wire, (opcode, alias), label + "/stale-" + str(opcode), 1)
        driver.check(label + "/native-owner-audit", driver.n.one(53)["value"], 1)
        if hasattr(driver, "rng_unchanged"):
            driver.rng_unchanged(label + "/exact-data-alias-successor")
        proof = dict(label=label, source=source, result=alias, creation=creation, release=release,
            before=before[1], after=after[1], released=release_after[1],
            original_request_sha256=sha(body), original_input_hex=row["spec"]["physical_hex"],
            predecessor_expected_status=7, actual_status=0,
            all14_reference_fields=True, independent_Version=True,
            full_Owner_creation_and_release=True, stale_capability_rollbacks=2)
        self.proof["completed"].append(proof)
        driver.operations.append(dict(label=label, request_sha256=sha(body),
            expected_status=0, actual_status=0, record_count=1, predecessor_expected_status=7,
            successor_kind="typed-data-alias-independent-Version", successor_proof=proof))
        return 0

    def prepare_entry(self, original, wire):
        need(original.__name__ == "entry_controls", "the whole unchanged original entry function")
        path = Path(original.__code__.co_filename)
        raw = self.current.read(path)
        groups = [group for group, pins in CONTROLS.items() if sha(raw) == pins[0]]
        need(len(groups) == 1, "one exact complete original F64 or Half controls file")
        group = groups[0]
        nodes = [node for node in ast.parse(raw).body
                 if isinstance(node, ast.FunctionDef) and node.name == "entry_controls"]
        need(len(nodes) == 1, "one original entry definition")
        node = nodes[0]
        function_raw = b"".join(raw.splitlines(True)[node.lineno - 1:node.end_lineno])
        need(sha(function_raw) == CONTROLS[group][1], "whole original entry source")
        code = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        definitions = [item for item in code.co_consts
                       if isinstance(item, types.CodeType) and item.co_name == "entry_controls"]
        need(len(definitions) == 1 and definitions[0] == original.__code__,
             "actual callable equals the complete original entry bytecode")
        labels = [label for label, slot in SLOTS.items() if slot[2] == group]
        prior, accepted = original.__globals__["reject"], []

        def reject(driver, label, body, expected, **kwargs):
            if label not in labels:
                return prior(driver, label, body, expected, **kwargs)
            need(not kwargs and len(accepted) < len(labels) and label == labels[len(accepted)],
                 "each exact original alias label occurs once in original order")
            result = self.success(driver, label, body, expected, wire)
            accepted.append(label)
            return result

        namespace = dict(original.__globals__)
        namespace["reject"] = reject
        adapted = types.FunctionType(original.__code__, namespace, original.__name__,
                                     original.__defaults__, original.__closure__)
        adapted.__kwdefaults__ = original.__kwdefaults__
        need(adapted.__code__ is original.__code__, "original request recipe bytecode is untouched")
        return adapted, accepted
