"""Verify complete public11, corrected mean, and native-union source routes."""
import ast
import hashlib
import json

PARENTS = json.loads(r'''{"public11":{"runtime":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/candidate-tensors.py","blob_sha":"21ca08179396e0a2174fdbde206d47730a1606c3","bytes":126140,"sha256":"ba152853dc528804760abd287b4ece070a0e5ab201994f9034d5b91a52c79bc5"},"component":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/complete-combined-component.json","blob_sha":"fb51fc465d3d9aa68095e4c6d5bb6b640ef52f44","bytes":266793,"sha256":"037e4f52184f0a945352e3eb46d7b795992b3c32b6d2a0306f3b829f12bd3805"},"fixture":{"path":"continuation/tensor_public_interfaces_v1/progress-preservation-v1/fixture-input.json","blob_sha":"845a7799b7dc3f71be9077ed92e954ae85754f21","bytes":17430,"sha256":"c232fcf6d343becfa7820780601e3d84ebb35f0988975d22a30e8e8a8e411a3b"},"suite":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/suite.py","blob_sha":"8934f3568ec882558eeb421e92c3615e183021bd","bytes":14126,"sha256":"d1d97d78c631009223b1966286c365e63d24602c062d61f290020c0588b3c4fa"},"plan":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/cases.json","blob_sha":"a0bf98aeb83550f200993e0ec77015db7bbd3929","bytes":17905,"sha256":"69d64cf4321a560ae004b82cfb6526d74e42c2c95a8722c979a522ad39819725"}},"mean":{"runtime":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/candidate-tensors.py","blob_sha":"a86eb26199411210e74535c0147b818bb95ee429","bytes":139552,"sha256":"3545598a6f7a4d00b57976bb04a2689f3632056f24ecfb20e8fb29be5b986dfc"},"component":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/runtime-loading-component.json","blob_sha":"09b35b7be952ddf77c4995d9086cde77ffd2d7c3","bytes":346048,"sha256":"560b8d52670824e8e27ab5bdaa5604d082a0cdaf6bb9378afa989788b20b0c7a"},"fixture":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/fixture-input.json","blob_sha":"da98e6227f75d8f34151eb471c590d3ee918ceb4","bytes":75961,"sha256":"c8980bed9374906c0615f68b0b94649af8463a321308af4eb7366c3b9b3f6c34"},"qualifier":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/candidate_admission.py","blob_sha":"f9d0bca0f504d088750b15151d62268bae004da1","bytes":22218,"sha256":"958e02a86e469f37a54eae5be1a6b3a8f73e542daee6793c73eca8eda1ba1508"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"},"public_component":{"path":"continuation/f64_mean_ad_v1/public-api-v1/complete-component.json","blob_sha":"b912116cf37921b97a2887be59a7d356c2641ddc","bytes":106303,"sha256":"43abbd778c8287b016ba8531b708b81a0ac9ce66f51615f4ef479af6ebf8ed82"},"source_controls":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/run_source_interfaces.py","blob_sha":"840b9d7d3821a8e78a546831aff8db481acbcd41","bytes":12901,"sha256":"e7fb10f84f8cde986a677092aa9e0a0d80bedb5ce04edb50d2994b17c325c4ca"},"driver":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/driver.py","blob_sha":"4e80e6d6b46d37197bbe731c7eb98d917fbfb512","bytes":95758,"sha256":"0d733e6c605bcd63fdb7646df0ec707567ad65e875043f89357400879a99b05c"},"binder":{"path":"continuation/f64_mean_ad_v1/public-api-v1/bind_public_package.py","blob_sha":"72109bc24c59b1c262ef2527a7144fb6d25c7c43","bytes":5425,"sha256":"49dce3a3c9dafa831892fea7f801cdd4bf28635565983af00da9edcc56258b7d"},"public_suite":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public_suite.py","blob_sha":"9c058d0cbab01022a78bfe49ce3e295ab3172ca0","bytes":12332,"sha256":"a861d19054c2b408cb72073f25452531342d246b15a162793f074b0c2492bb47"},"public_plan":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public-entry-plan.json","blob_sha":"0239e9abc9f881c08c912750fd4184d11133e42f","bytes":7408,"sha256":"b1b40e78e879b83bba527cc5244fe477f41eee449a8a3e68877843396c5e5127"},"extension":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public_api_extension.py","blob_sha":"56d2c46d19b2668d4f110f25f1cf161fcbd5f80b","bytes":1828,"sha256":"fd7445a51b3e790e4702edbbc98b1935083dad158c729bc5d4852e208ce5859d"},"package_verifier":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/package_verifier.py","blob_sha":"8a91e0f81faae1a18ae827af1e9b52d1cc5b7bcc","bytes":7408,"sha256":"d53c0e2a43cd6318ee76614462f6354240cf5536360bb109e9b0067fb57b6b2b"}},"native_union":{"runtime":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"2cd4e6952f45d18e3568a136ce7c38b899f708dd","bytes":123009,"sha256":"c348febbeffae841b87d364e03c3ea169c590db3f9cd3a14afe36ca3a9909cf0"},"component":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/runtime-loading-component.json","blob_sha":"348dd57119e56bd7b73cab9df1f4652719f70aeb","bytes":274263,"sha256":"018b9088708e8be259a090e0bce4acf336de5a8125e31cb2e4ae219ffd4d9184"},"qualifier":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/candidate_admission.py","blob_sha":"ca2a951ddf5b6465d13d01e08f07c229f5054bb4","bytes":28317,"sha256":"22c4166d297421acbca7920ad815bac2b2f89c430ab0c7fae49efec57b514f2c"},"build_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/fixture-input.json","blob_sha":"807a2e17d9597a1a05dcf37f0d5b74f43a68fa75","bytes":97473,"sha256":"282eb8ff36632b3ea47dac4a66caa26e9c16201a728d24392ced7ba419e3166e"},"mean_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/mean-fixture-input.json","blob_sha":"8d78cd8680b4f13f137e63a88d95b6d599d27858","bytes":109037,"sha256":"f4553f0fbe0b87df953e23d5d5a2a928d7ee4ec2e0dd8db08dd98b0c0947d0de"},"typed_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/typed-fixture-input.json","blob_sha":"60bb3448e4ea95dd7c2713298285fe589390770c","bytes":106943,"sha256":"321ca32843c929650eb51d8ad00695070a549f0ec9aef49e0a7c10af1ce224ff"},"source_inputs":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/source-input.json","blob_sha":"b633308523fa71ee0b394da79cfc2a36a05b5f21","bytes":4817,"sha256":"1ddfb18cfd376a065d53c2fd1b8bca636e33ced42b43300c973191a09d411f24"},"hia_component":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/complete-component.json","blob_sha":"e5207ffe766aa087ae8cd138072044e3f84db116","bytes":361985,"sha256":"c26841136024b51d834d1e97a53269cfd2c255c9a4ff59248793472ddc62d0ff"},"construction":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/construction.json","blob_sha":"ef534450713d07c94f992529bfa833fa79584437","bytes":267518,"sha256":"4cf006ef6f109af2704ce59dc3a947bfeebca41740043780a613759de043bde5"},"actual_pipeline_source_report":{"path":"continuation/actual_collector_terminal_recovery_v1/union-pipeline-source/69991f959ba1f541baf70f0c3b25586eef7b3490/decoded-report.json","blob_sha":"17c28b5f97c18ef3b1b4373b897541fe810c9bab","bytes":34470,"sha256":"0969091efc15f6ec2987cb7cf028688e4cd1fb50481b6b2b288d1174405b7c39"}}}''')
BASE_RUNTIME = json.loads(r'''{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"}''')
BASE_INITIALIZER = json.loads(r'''{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/__init__.py","blob_sha":"62f4f3ed1b5866145f0c7e4919e3defb762df01d","bytes":448,"sha256":"86c22acf02938da80565cd3c8dec6e49c0f1b0c1bdc7a9d38fbc0bdde868e623"}''')
QUALIFIER_FILENAME = "_public_interfaces_mean_union_qualifier.py"
QUALIFIER_MODULE = "heptatorch_public_interfaces_mean_union_candidate_admission"
PROFILE_FILENAME = "profiles/typed-permute-mean-union-runtime.json"
PROFILE_SCHEMA = "heptatorch.typed-permute-f64-mean-ad-union.public-isolated-runtime-profile.v1"
PARENT_ROLES = ["public11", "public_mean", "native_union"]


def need(ok, message):
    if not ok:
        raise ValueError("public interfaces and mean union source: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def edit_fields(edit):
    return dict(role=edit.get("role", "complete Runtime._load"),
                offset_bytes=edit["offset_bytes"] if "offset_bytes" in edit else edit["offset"],
                before=edit["before"], after=edit["after"])


def replay(before, edits, after):
    current = before
    for edit in edits:
        at = edit["offset_bytes"]
        left, right = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(type(at) is int and 0 <= at <= len(current)
             and current[at:at + len(left)] == left, "complete forward span")
        current = current[:at] + right + current[at + len(left):]
    need(current == after, "complete forward endpoint")
    for edit in reversed(edits):
        at = edit["offset_bytes"]
        left, right = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(current[at:at + len(right)] == right, "complete inverse span")
        current = current[:at] + left + current[at + len(right):]
    need(current == before, "complete inverse endpoint")
    return after


def insert_public11(source, insertions):
    current, edits = source, []
    for insertion in insertions:
        needle, added = insertion["anchor"].encode("utf-8"), insertion["new"].encode("utf-8")
        need(insertion["old"] == "" and current.count(needle) == 1,
             "one complete immutable public11 insertion anchor")
        at = current.index(needle)
        edits.append(dict(role=insertion["role"], offset_bytes=at,
                          before="", after=insertion["new"]))
        current = current[:at] + added + current[at:]
    return current, edits


def load_body(source):
    lines = source.decode("utf-8").splitlines(keepends=True)
    trees = ast.parse(source)
    runtime = [node for node in trees.body if isinstance(node, ast.ClassDef) and node.name == "Runtime"]
    need(len(runtime) == 1, "one complete Runtime class")
    methods = [node for node in runtime[0].body if isinstance(node, ast.FunctionDef) and node.name == "_load"]
    need(len(methods) == 1, "one strict complete Runtime._load")
    node = methods[0]
    need(not node.decorator_list, "original undecorated loader")
    return "".join(lines[node.lineno - 1:node.end_lineno]).encode("utf-8")


def loader_edits(I):
    old_pin = PARENTS["native_union"]["qualifier"]
    new_pin = I["programs"]["qualifier"]
    compact = lambda pin: json.dumps({key: pin[key] for key in ("bytes", "sha256")}, separators=(",", ":"))
    return [
        dict(old=compact(old_pin), new=compact(new_pin)),
        dict(old="_typed_permute_mean_union_qualifier.py", new=QUALIFIER_FILENAME),
        dict(old="heptatorch_typed_permute_mean_union_candidate_admission", new=QUALIFIER_MODULE),
        dict(old='and self._proof["Tensor_operations_unchanged"] is True',
             new='and self._proof["Tensor_operations_unchanged"] is False\n'
                 '              and self._proof["public_surface_exactly_composed"] is True\n'
                 '              and self._proof["public_parent_routes_replayed"] == '
                 '["public11", "public_mean", "native_union"]'),
    ]


def derive_loader(I, source):
    current = source
    for edit in loader_edits(I):
        left, right = edit["old"].encode("utf-8"), edit["new"].encode("utf-8")
        need(current.count(left) == 1, "one exact permitted loader literal")
        current = current.replace(left, right, 1)
    inverse = current
    for edit in reversed(loader_edits(I)):
        left, right = edit["old"].encode("utf-8"), edit["new"].encode("utf-8")
        need(inverse.count(right) == 1, "one inverse permitted loader literal")
        inverse = inverse.replace(right, left, 1)
    need(inverse == source, "whole strict union loader inverse")
    return current


def declarations(source):
    lines = source.decode("utf-8").splitlines(keepends=True)
    result = {}
    def add(node, prefix):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            key = prefix + node.name
            if node.decorator_list:
                key += "|" + "|".join(ast.unparse(d) for d in node.decorator_list)
            need(key not in result, "unique whole method/decorator role")
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            result[key] = "".join(lines[start - 1:node.end_lineno]).encode("utf-8")
        elif isinstance(node, ast.ClassDef):
            for child in node.body:
                add(child, prefix + node.name + ".")
    for node in ast.parse(source).body:
        add(node, "")
    return result


def verify(I, read):
    need(I["parents"] == PARENTS and I["runtime_base"] == BASE_RUNTIME,
         "all complete immutable public and native parents")
    def fixed(pin):
        need(type(pin) is dict and type(pin.get("path")) is str and pin["path"],
             "explicit physical source path")
        raw = read(pin)
        need(type(raw) is bytes and identity(raw) == wanted(pin), "whole source " + pin["path"])
        return raw
    for family in PARENTS.values():
        for pin in family.values():
            fixed(pin)
    original = fixed(BASE_RUNTIME)
    original_init = fixed(BASE_INITIALIZER)
    mean = fixed(PARENTS["mean"]["runtime"])
    public11 = fixed(PARENTS["public11"]["runtime"])
    core = fixed(PARENTS["native_union"]["runtime"])
    candidate = fixed(I["programs"]["runtime_candidate"])
    initializer = fixed(I["programs"]["initializer"])
    qualifier = fixed(I["programs"]["qualifier"])
    need(identity(initializer) == wanted(PARENTS["mean"]["initializer"]),
         "complete corrected public mean initializer reused without change")
    parent_mean = json.loads(fixed(PARENTS["mean"]["component"]))
    parent11 = json.loads(fixed(PARENTS["public11"]["component"]))
    parent_core = json.loads(fixed(PARENTS["native_union"]["component"]))
    component = json.loads(fixed(I["runtime_loading_component"]))
    need(parent_mean["schema"] == "heptatorch.f64.mean-ad.complete-public-loading-component.v1"
         and parent_mean["qualifier"] == PARENTS["mean"]["qualifier"]
         and [row["installed_relative"] for row in parent_mean["outputs"]] ==
             ["heptatorch/tensors.py", "heptatorch/__init__.py"],
         "whole corrected public mean source component")
    for row, before, after in zip(parent_mean["outputs"], (original, original_init), (mean, initializer)):
        need(row["before_source"].encode("utf-8") == before
             and row["after_source"].encode("utf-8") == after
             and identity(before) == wanted(row["before"])
             and identity(after) == wanted(row["after"]),
             "whole corrected mean source endpoints")
        replay(before, [edit_fields(e) for e in row["edits"]], after)
    need(len(parent_mean["outputs"][0]["edits"]) == 14
         and len(parent_mean["outputs"][1]["edits"]) == 2,
         "all corrected mean operations and initializer edits")
    need(parent11["current_runtime"] == BASE_RUNTIME
         and parent11["before"] == identity(original) and parent11["after"] == identity(public11)
         and parent11["complete_before"].encode("utf-8") == original
         and parent11["complete_after"].encode("utf-8") == public11
         and [e["role"] for e in parent11["unique_pure_insertions"]] == ["metadata7", "transpose4"],
         "whole original public11 component and both complete pure insertions")
    rebuilt11, edits11 = insert_public11(original, parent11["unique_pure_insertions"])
    replay(original, edits11, public11)
    need(rebuilt11 == public11, "whole public11 endpoint")
    need(parent_core["schema"] ==
             "heptatorch.typed-permute-f64-mean-ad-union.complete-runtime-loading-component.v1"
         and parent_core["before"]["pin"] == BASE_RUNTIME
         and parent_core["after"]["pin"] == PARENTS["native_union"]["runtime"]
         and parent_core["before"]["source"].encode("utf-8") == original
         and parent_core["after"]["source"].encode("utf-8") == core
         and parent_core["qualifier"] == PARENTS["native_union"]["qualifier"]
         and parent_core["changed_methods"] == ["Runtime._load"],
         "whole exact native union parent loader and runtime")
    core_edits = [edit_fields(parent_core["edit"])]
    replay(original, core_edits, core)
    expected, surface_edits = insert_public11(mean, parent11["unique_pure_insertions"])
    old_load, core_load = load_body(mean), load_body(core)
    expected_load = derive_loader(I, core_load)
    need(expected.count(old_load) == 1, "one whole corrected mean loader")
    at = expected.index(old_load)
    surface_edits.append(dict(role="complete strict native union public Runtime._load",
        offset_bytes=at, before=old_load.decode("utf-8"), after=expected_load.decode("utf-8")))
    expected = expected[:at] + expected_load + expected[at + len(old_load):]
    need(expected == candidate and load_body(candidate) == expected_load,
         "entire corrected mean plus original11 and exact strict union loader")
    replay(mean, surface_edits, candidate)
    need(I["source_control_contract"]["loader_literal_edits"] == loader_edits(I),
         "all and only four explicit strict loader literal changes")

    core_qualifier = fixed(PARENTS["native_union"]["qualifier"])
    rebuilt_qualifier, qualifier_edits = derive_qualifier(I, core_qualifier)
    need(rebuilt_qualifier == qualifier, "entire native union qualifier has only the seven explicit public-source edits")
    q = component["qualifier_derivation"]
    need(q["before"]["pin"] == PARENTS["native_union"]["qualifier"]
         and q["before"]["source"].encode("utf-8") == core_qualifier
         and q["after"]["pin"] == I["programs"]["qualifier"]
         and q["after"]["source"].encode("utf-8") == qualifier
         and q["edits"] == qualifier_edits,
         "complete qualifier forward/inverse from the unchanged native union admission")
    need(component["schema"] == "heptatorch.public-interfaces-mean-union.complete-source-component.v1"
         and component["status"] == "SOURCE_CANDIDATE_PENDING_ACTUAL_CPYTHON_AND_NATIVE"
         and component["parents"] == PARENTS
         and component["qualifier"] == I["programs"]["qualifier"]
         and component["package_verifier"] == I["programs"]["package_verifier"]
         and component["initializer"] == I["programs"]["initializer"]
         and component["source_control_loader_literal_edits"] == loader_edits(I),
         "complete new public composition and strict loading identity")
    sources = {
        "base": (BASE_RUNTIME, original),
        "public11": (PARENTS["public11"]["runtime"], public11),
        "public_mean": (PARENTS["mean"]["runtime"], mean),
        "native_union": (PARENTS["native_union"]["runtime"], core),
        "candidate": (I["programs"]["runtime_candidate"], candidate),
        "initializer_base": (BASE_INITIALIZER, original_init),
        "initializer": (I["programs"]["initializer"], initializer),
    }
    need(set(component["sources"]) == set(sources), "all whole source roles")
    for role, (pin, body) in sources.items():
        row = component["sources"][role]
        need(row["pin"] == pin and row["source"].encode("utf-8") == body,
             "entire physical source under its explicit role " + role)
    steps = {
        "base_public11": dict(before="base", after="public11", edits=edits11),
        "base_public_mean": dict(before="base", after="public_mean",
            edits=[edit_fields(e) for e in parent_mean["outputs"][0]["edits"]]),
        "base_native_union": dict(before="base", after="native_union", edits=core_edits),
        "public_mean_candidate": dict(before="public_mean", after="candidate", edits=surface_edits),
        "base_initializer": dict(before="initializer_base", after="initializer",
            edits=[edit_fields(e) for e in parent_mean["outputs"][1]["edits"]]),
    }
    need(component["steps"] == steps, "every complete exact parent source difference")
    routes = [
        dict(role="public11", start="public11", finish="candidate",
             steps=[["base_public11", "inverse"], ["base_public_mean", "forward"],
                    ["public_mean_candidate", "forward"]]),
        dict(role="public_mean", start="public_mean", finish="candidate",
             steps=[["public_mean_candidate", "forward"]]),
        dict(role="native_union", start="native_union", finish="candidate",
             steps=[["base_native_union", "inverse"], ["base_public_mean", "forward"],
                    ["public_mean_candidate", "forward"]]),
        dict(role="initializer", start="initializer_base", finish="initializer",
             steps=[["base_initializer", "forward"]]),
    ]
    need(component["routes"] == routes, "whole forward and inverse routes to all parents")
    for step in steps.values():
        replay(sources[step["before"]][1], step["edits"], sources[step["after"]][1])
    for route in routes:
        current = sources[route["start"]][1]
        for key, direction in route["steps"]:
            step = steps[key]
            left, right = sources[step["before"]][1], sources[step["after"]][1]
            need(current == (left if direction == "forward" else right), "route whole intermediate")
            replay(left, step["edits"], right)
            current = right if direction == "forward" else left
        need(current == sources[route["finish"]][1], "route complete candidate endpoint")
        for key, direction in reversed(route["steps"]):
            step = steps[key]
            left, right = sources[step["before"]][1], sources[step["after"]][1]
            need(current == (right if direction == "forward" else left), "inverse route intermediate")
            replay(left, step["edits"], right)
            current = left if direction == "forward" else right
        need(current == sources[route["start"]][1], "route restores complete immutable parent")
    base_methods, mean_methods = declarations(original), declarations(mean)
    public_methods, core_methods = declarations(public11), declarations(core)
    candidate_methods = declarations(candidate)
    additions = set(public_methods) - set(base_methods)
    required = {"Tensor.dim", "Tensor.ndimension", "Tensor.ndim|property",
                "Tensor.element_size", "Tensor.itemsize|property", "Tensor.nbytes|property",
                "Tensor.storage_offset", "Tensor.transpose", "Tensor.swapaxes",
                "Tensor.swapdims", "Tensor.t"}
    need(additions == required and set(candidate_methods) == set(mean_methods) | required,
         "all original mean declarations and exactly the original11 additions")
    for name, body in mean_methods.items():
        if name != "Runtime._load":
            need(candidate_methods[name] == body, "whole corrected mean declaration retained " + name)
    for name in required:
        need(candidate_methods[name] == public_methods[name], "whole original11 declaration retained " + name)
    need(base_methods["Runtime._permute"] == mean_methods["Runtime._permute"]
         == public_methods["Runtime._permute"] == core_methods["Runtime._permute"]
         == candidate_methods["Runtime._permute"], "whole original native permute path unchanged")
    actual = json.loads(fixed(PARENTS["native_union"]["actual_pipeline_source_report"]))
    need(actual["status"] == "PASS_ACTUAL_COMPLETE_UNION_PIPELINE_SOURCE_ONLY"
         and actual["actual_CPython"] is True and actual["passed"] == 8
         and len(actual["compiled"]) == 7 and len(actual["imported"]) == 6
         and all(row["status"] == "PASS" for row in actual["checks"])
         and actual["native_executed"] is False and actual["Torch_executed"] is False
         and actual["HIA_compiler_executed"] is False
         and actual["full_PyTorch_qualification"] is False,
         "actual unchanged core pipeline source-only predecessor")
    need(component["full_parent_routes"] is True
         and component["all_other_mean_declarations_byte_equal"] is True
         and component["all_public11_added_declarations_byte_equal"] is True
         and component["original_Runtime_permute_byte_equal"] is True
         and component["old_image_qualification_transferred"] is False
         and component["actual_CPython"] is False and component["actual_native"] is False
         and component["actual_Torch"] is False,
         "source scope never transfers predecessor native or numerical qualification")
    return component, original, candidate

QUALIFIER_EDIT_LITERALS = json.loads(r'''[{"role":"closed union public profile schema","before":"and profile[\"schema\"] == \"heptatorch.typed-permute-f64-mean-ad-union.isolated-runtime-profile.v1\"","after":"and profile[\"schema\"] == PUBLIC[\"profile_schema\"]"},{"role":"complete explicit public parents and unchanged shared core fixture","before":"    need(profile[\"fixture\"][\"path\"] in (PREFIX + \"mean-fixture-input.json\", PREFIX + \"typed-fixture-input.json\"),\n         \"fixed original suite fixture roles for the common union image\")\n    fixture_raw = bind(profile[\"fixture\"])\n    I = C.decode(fixture_raw)\n    need(I[\"schema\"] == \"heptatorch.typed-permute-f64-mean-ad-union.native-suite-fixture-input.v1\"\n         and I[\"status\"] == \"PENDING_ACTUAL_SOURCE_AND_NATIVE\"\n         and I[\"base_SOURCE_snapshot\"] == FIXED[\"base_SOURCE_snapshot\"], \"fixed candidate fixture scope\")\n    suite_key = \"mean\" if profile[\"fixture\"][\"path\"].endswith(\"/mean-fixture-input.json\") else \"typed\"\n    parent = FIXED[\"parent_suites\"][suite_key]\n    need(I[\"suite_key\"] == suite_key and I[\"parent_suite_fixture\"] == FIXED[\"parent_fixtures\"][suite_key]\n         and I[\"plan\"] == parent[\"plan\"] and I[\"programs\"][\"suite\"] == parent[\"suite\"]\n         and I[\"programs\"][\"native_adapter\"] == parent[\"native_adapter\"]\n         and I[\"paired_cases\"] == parent[\"paired_cases\"]\n         and I[\"native_only_controls\"] == parent[\"native_only_controls\"]\n         and I[\"build_fixture\"] == FIXED[\"build_fixture\"]\n         and I[\"union_source_inputs\"] == FIXED[\"union_source_inputs\"],\n         \"both original whole suites and separate common build fixture\")\n    bind(FIXED[\"parent_fixtures\"][suite_key])\n    build_fixture_raw = bind(FIXED[\"build_fixture\"])\n    build_I = C.decode(build_fixture_raw)\n    need(build_I[\"schema\"] == \"heptatorch.typed-permute-f64-mean-ad-union.native-fixture-input.v1\"\n         and build_I[\"status\"] == \"PENDING_ACTUAL_SOURCE_AND_NATIVE\"\n         and build_I[\"candidate_component\"] == FIXED[\"candidate_component\"]\n         and build_I[\"source_construction\"] == FIXED[\"source_construction\"]\n         and build_I[\"union_source_inputs\"] == FIXED[\"union_source_inputs\"],\n         \"the common build is explicitly the union source, with both parent routes\")\n","after":"    need(profile[\"fixture\"][\"path\"] == PREFIX + \"fixture-input.json\",\n         \"one explicit source-owned public union fixture; no prior image profile\")\n    fixture_raw = bind(profile[\"fixture\"])\n    I = C.decode(fixture_raw)\n    need(I[\"schema\"] == \"heptatorch.typed-permute-f64-mean-ad-union.public-surface-fixture.v1\"\n         and I[\"status\"] == \"PENDING_ACTUAL_SOURCE_AND_NATIVE\"\n         and I[\"base_SOURCE_snapshot\"] == FIXED[\"base_SOURCE_snapshot\"]\n         and I[\"parents\"] == PUBLIC[\"parents\"]\n         and I[\"programs\"][\"package_verifier\"] == PUBLIC[\"package_verifier\"]\n         and I[\"programs\"][\"initializer\"] == PUBLIC[\"initializer\"]\n         and I[\"build_fixture\"] == FIXED[\"build_fixture\"]\n         and I[\"union_source_inputs\"] == FIXED[\"union_source_inputs\"],\n         \"both complete public parents and the exact shared union build\")\n    for family in PUBLIC[\"parents\"].values():\n        for pin in family.values():\n            bind(pin)\n    for suite_key in (\"mean\", \"typed\"):\n        bind(FIXED[\"parent_fixtures\"][suite_key])\n        for role in (\"plan\", \"suite\", \"native_adapter\"):\n            bind(FIXED[\"parent_suites\"][suite_key][role])\n    suite_key = \"public11-and-mean\"\n    build_fixture_raw = bind(FIXED[\"build_fixture\"])\n    build_I = C.decode(build_fixture_raw)\n    need(build_I[\"schema\"] == \"heptatorch.typed-permute-f64-mean-ad-union.native-fixture-input.v1\"\n         and build_I[\"status\"] == \"PENDING_ACTUAL_SOURCE_AND_NATIVE\"\n         and build_I[\"candidate_component\"] == FIXED[\"candidate_component\"]\n         and build_I[\"source_construction\"] == FIXED[\"source_construction\"]\n         and build_I[\"union_source_inputs\"] == FIXED[\"union_source_inputs\"],\n         \"the common build is explicitly the union source, with both parent routes\")\n"},{"role":"whole public11 mean and native-union source-route verifier","before":"    runtime_component = C.decode(bind(I[\"runtime_loading_component\"]))\n    original_runtime = bind(FIXED[\"runtime_base\"])\n    need(runtime_component[\"schema\"] == \"heptatorch.typed-permute-f64-mean-ad-union.complete-runtime-loading-component.v1\"\n         and runtime_component[\"before\"][\"source\"].encode(\"utf-8\") == original_runtime\n         and runtime_component[\"after\"][\"source\"].encode(\"utf-8\") == runtime_raw\n         and runtime_component[\"changed_methods\"] == [\"Runtime._load\"]\n         and runtime_component[\"qualifier\"] == I[\"programs\"][\"qualifier\"]\n         and whole(runtime_raw) == wanted(I[\"programs\"][\"runtime_candidate\"]),\n         \"whole isolated loading layer and all original Tensor operations\")\n    edit = runtime_component[\"edit\"]\n    offset = edit[\"offset\"]\n    old, new = edit[\"before\"].encode(\"utf-8\"), edit[\"after\"].encode(\"utf-8\")\n    need(type(offset) is int and original_runtime[offset:offset+len(old)] == old\n         and runtime_raw[offset:offset+len(new)] == new\n         and original_runtime[:offset] + new + original_runtime[offset+len(old):] == runtime_raw\n         and runtime_raw[:offset] + old + runtime_raw[offset+len(new):] == original_runtime,\n         \"one complete Runtime loading body forward and inverse\")\n","after":"    verifier = module(PUBLIC[\"package_verifier\"], \"public_interfaces_mean_union_source_verifier\")\n    runtime_component, original_runtime, verified_runtime = verifier.verify(I, bind)\n    need(verified_runtime == runtime_raw\n         and whole(runtime_raw) == wanted(I[\"programs\"][\"runtime_candidate\"])\n         and runtime_component[\"full_parent_routes\"] is True,\n         \"complete public11 and mean composition with the exact strict union loader\")\n    need(inputs.bind(package / \"_public_interfaces_mean_union_verifier.py\",\n                     PUBLIC[\"package_verifier\"]) == bind(PUBLIC[\"package_verifier\"])\n         and inputs.bind(package / \"_public_interfaces_mean_union_qualifier.py\",\n                         I[\"programs\"][\"qualifier\"]) == helper_raw,\n         \"whole installed verifier and qualifier are the fixed source-owned modules\")\n"},{"role":"complete two-file public package scope","before":"        if rel == \"heptatorch/tensors.py\":\n            need(inputs.bind(target, I[\"programs\"][\"runtime_candidate\"]) == runtime_raw,\n                 \"only loading body differs in the candidate package\")\n        else:\n            need(inputs.bind(target, pin) == original, \"all other original package bytes unchanged\")\n","after":"        if rel == \"heptatorch/tensors.py\":\n            need(inputs.bind(target, I[\"programs\"][\"runtime_candidate\"]) == runtime_raw,\n                 \"whole public runtime matches the reconstructed three-parent candidate\")\n        elif rel == \"heptatorch/__init__.py\":\n            need(inputs.bind(target, PUBLIC[\"initializer\"]) == bind(PUBLIC[\"initializer\"]),\n                 \"complete corrected mean initializer and actual public exports\")\n        else:\n            need(inputs.bind(target, pin) == original, \"all other original package bytes unchanged\")\n"},{"role":"explicit public suite provenance","before":"        suite_key=suite_key, parent_suite_fixture=FIXED[\"parent_fixtures\"][suite_key],","after":"        suite_key=suite_key, parent_public_fixtures={key: PUBLIC[\"parents\"][key][\"fixture\"]\n                                                    for key in (\"public11\", \"mean\")},\n        original_native_suite_fixtures=FIXED[\"parent_fixtures\"],"},{"role":"exact composed public source proof flags","before":"        Tensor_operations_unchanged=True, Runtime_loading_layer_derived=True,","after":"        Tensor_operations_unchanged=False, Runtime_loading_layer_derived=True,\n        public_surface_exactly_composed=True,\n        public_parent_routes_replayed=[\"public11\", \"public_mean\", \"native_union\"],\n        public_runtime_component=I[\"runtime_loading_component\"],"}]''')


def derive_qualifier(I, original):
    public = dict(parents=PARENTS, package_verifier=I["programs"]["package_verifier"],
                  initializer=PARENTS["mean"]["initializer"], profile_schema=PROFILE_SCHEMA)
    first = dict(role="explicit public-source bindings",
        before='PREFIX = "continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/"',
        after="PUBLIC = json.loads(r'''" + json.dumps(public, separators=(",", ":")) +
              "''')\nPREFIX = \"continuation/typed_permute_f64_mean_ad_union_v1/public-interfaces-mean-source-v1/\"")
    literals = [first] + QUALIFIER_EDIT_LITERALS
    current, edits = original, []
    for row in literals:
        left, right = row["before"].encode("utf-8"), row["after"].encode("utf-8")
        need(current.count(left) == 1, "one complete explicit qualifier span " + row["role"])
        at = current.index(left)
        edits.append(dict(role=row["role"], offset_bytes=at, before=row["before"], after=row["after"]))
        current = current[:at] + right + current[at + len(left):]
    replay(original, edits, current)
    return current, edits
