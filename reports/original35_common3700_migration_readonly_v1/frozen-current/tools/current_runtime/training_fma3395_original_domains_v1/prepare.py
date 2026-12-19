"""Whole-file adapters for the four remaining original source consumers."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RELATIVE = "tools/current_runtime/training_fma3395_original_domains_v1"


def need(value, message):
    if not value:
        raise ValueError("complete original consumer derivation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def function(raw, name, class_name=None):
    tree = ast.parse(raw)
    rows = tree.body
    if class_name is not None:
        classes = [node for node in rows if isinstance(node, ast.ClassDef) and node.name == class_name]
        need(len(classes) == 1, "one original class")
        rows = classes[0].body
    nodes = [node for node in rows if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one entire original definition: " + name)
    return ast.get_source_segment(raw.decode(), nodes[0])


def derive(raw, edits, rewrite):
    rows = [dict(label=label, before=before, after=after, count=1) for label,before,after in edits]
    candidate = raw
    for row in rows:
        before, after = row["before"].encode(), row["after"].encode()
        need(before != after and candidate.count(before) == 1 and after not in candidate,
             "one complete explicit source edit: " + row["label"])
        candidate = candidate.replace(before, after, 1)
    previous, current = rewrite.definitions(raw), rewrite.definitions(candidate)
    need(previous.keys() == current.keys(), "no original consumer definition added or deleted")
    changed = sorted(name for name in previous if previous[name] != current[name])
    actual, proof = rewrite.derive(raw, rows, changed)
    need(actual == candidate, "whole original consumer derivation")
    return actual, proof


def source_files(inputs):
    raw = inputs.bind(HERE / "source-lock.json")
    lock = json.loads(raw)
    need(lock["schema"] == "heptatorch.complete-I64-original-consumer-source-lock.v1",
         "fixed whole helper source lock")
    result = {RELATIVE + "/source-lock.json":raw}
    for name, row in lock["files"].items():
        data = inputs.bind(HERE / name, row["sha256"])
        need(len(data) == row["bytes"], "whole source helper")
        result[RELATIVE + "/" + name] = data
    return lock, result


def adapt_routes(raw, rewrite, inputs):
    lock, unused = source_files(inputs)
    digest = lock["files"]["domains.py"]["sha256"]
    loader = (
        "    path=HERE.parent/'training_fma3395_original_domains_v1/domains.py'\n"
        "    raw=path.read_bytes()\n"
        "    need(sha(raw)==" + repr(digest) + ", 'whole complete original consumer proof')\n"
        "    if bind is not None:need(bind(path," + repr(digest) + ")==raw,'same bound proof bytes')\n"
        "    module=types.ModuleType('_I64_complete_original_consumer_domains')\n"
        "    module.__file__=str(path)\n"
        "    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)\n"
        "    need(path.read_bytes()==raw,'whole proof unchanged through import')\n"
    )
    route = "def prove_routes(source, canonical, group, bind=None):\n" + loader + (
        "    return module.prove_routes(source,canonical,group,bind)\n")
    original_route = function(raw, "original_command_route")
    need(original_route.count("prove_routes(source,canonical,group)") == 1,
         "one actual route proof caller")
    resource = "def resource_original_domain(bind):\n" + loader + (
        "    rt=runtime(bind)\n"
        "    historical=HERE.parent/'fusion_resource_transition.py'\n"
        "    return module.resource_original_domain(rt,bind,historical)\n")
    return derive(raw, [
        ("all13 complete current domains replace the obsolete byte-identity assumption",
         function(raw,"prove_routes"), route.rstrip("\n")),
        ("original route caller binds every full helper",
         original_route, original_route.replace("prove_routes(source,canonical,group)",
                                                "prove_routes(source,canonical,group,bind)")),
        ("whole historical resource proof plus actual13 and complete r151 audit",
         function(raw,"resource_original_domain"), resource.rstrip("\n")),
    ], rewrite)


def apply(derived, records, extra, rewrite, inputs):
    lock, files = source_files(inputs)
    for path, raw in files.items():
        need(path not in derived and path not in extra, "new helper does not replace an original input")
        extra[path] = raw
    hook = lock["files"]["owner_hook.py"]["sha256"]
    path = "tests/current_runtime_resources/adapter.py"
    before = derived[path]
    owners = function(before, "owners", "Adapter")
    anchor = ("        self.derive(root / 'owner_view05.py', 'owner_view05', edits,\n"
              "                    ('pin_profile', 'decode_owner'))")
    replacement = (
        "        hook_path = self.repo / '" + RELATIVE + "/owner_hook.py'\n"
        "        self.bind(hook_path, '" + hook + "')\n"
        "        hook = self.plain(hook_path, 'resource7_complete_owner_domain_hook')\n"
        "        require(not hasattr(self, '_resource_owner_domain'), 'one complete original Owner recorder')\n"
        "        self._resource_owner_domain = hook.Recorder(self.out, self.bind, SOURCE, IMAGE)\n"
        "        edits += hook.return_edits(raw)\n"
        "        self.derive(root / 'owner_view05.py', 'owner_view05', edits,\n"
        "                    ('pin_profile', 'decode_owner', 'verify_snapshot'),\n"
        "                    inject={'_resource7_source_domain': self._resource_owner_domain.check})")
    need(owners.count(anchor) == 1, "entire original verifier injection boundary")
    new_owners = owners.replace(anchor, replacement, 1)
    finish = function(before, "finish", "Adapter")
    need(finish.count("    def finish(self):") == 0 and finish.startswith("def finish(self):\n"),
         "whole original finish definition")
    new_finish = finish.replace("def finish(self):\n", (
        "def finish(self):\n"
        "        require(hasattr(self, '_resource_owner_domain'), 'complete original Owner observer was installed')\n"
        "        owner_domain = self._resource_owner_domain.finish()\n"), 1)
    anchor = "            resource_thresholds_modified=False, owner_equations_modified=False))"
    need(new_finish.count(anchor) == 1, "whole original completion fields retained")
    new_finish = new_finish.replace(anchor, (
        "            resource_thresholds_modified=False, owner_equations_modified=False,\n"
        "            complete_observed_owner_domain=owner_domain))"), 1)
    after, proof = derive(before, [
        ("every successful complete original Owner is certified before returning its unchanged result", owners,new_owners),
        ("complete additional observed-domain journal joins the unchanged original source report",finish,new_finish),
    ], rewrite)
    need(records["files"][path]["derived_sha256"] == sha(before), "all earlier resource adapters retained")
    records["files"][path]["derived_sha256"] = sha(after)
    records["files"][path]["stages"].append(proof)
    derived[path] = after
    adapter_proof = proof
    path = "tests/current_runtime_resources/qualify.py"
    before = derived[path]
    anchor = "                        and proof['owner_equations_modified'] is False,'exact adapter boundary')\n"
    need(before.decode().count(anchor) == 1, "entire original resource boundary")
    replacement = anchor + (
        "                owner_hook_path = repo/'" + RELATIVE + "/owner_hook.py'\n"
        "                bind(owner_hook_path,'" + hook + "')\n"
        "                owner_hook = module(owner_hook_path,'independent_resource7_complete_owner_domain')\n"
        "                row['complete_observed_owner_domain'] = owner_hook.validate_journal(\n"
        "                    proof['complete_observed_owner_domain'],bind,SOURCE,IMAGE,\n"
        "                    args.prepare_only,directory/'adaptation')\n")
    after, proof = derive(before, [
        ("independent whole observed-domain journal joins original numeric and raw transport checks",anchor,replacement),
    ], rewrite)
    need(records["files"][path]["derived_sha256"] == sha(before), "all earlier independent resource readers retained")
    records["files"][path]["derived_sha256"] = sha(after)
    records["files"][path]["stages"].append(proof)
    derived[path] = after
    return derived, records, extra, dict(
        schema="heptatorch.complete-I64-original-consumer-derivation.v1",
        adapter=adapter_proof, qualifier=proof, full_original_numeric_resource_and_transport_checks_retained=True,
        original_owner_equations_unchanged=True, both_original_successful_returns_certified=True,
        original_owner_domain_not_assumed=True, native_executed=False, numerical_qualification_transferred=False)
