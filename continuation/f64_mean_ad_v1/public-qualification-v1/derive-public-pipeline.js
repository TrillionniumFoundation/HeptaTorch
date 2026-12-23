const HELPERS="function makeEditor(before,H,label){\n let current=before;const edits=[];\n function exact(old,next,role){if(old===next||!old||current.indexOf(old)<0||current.indexOf(old,current.indexOf(old)+1)>=0)throw Error(\"one exact \"+label+\" \"+role);\n const at=current.indexOf(old);edits.push({role,offset_bytes:at,before:old,after:next});current=current.slice(0,at)+next+current.slice(at+old.length);return current;}\n function all(old,next,expected,role){if(current.split(old).length-1!==expected)throw Error(\"count \"+role);let from=0;for(let i=0;i<expected;i++){const at=current.indexOf(old,from);edits.push({role:role+\"#\"+i,offset_bytes:at,before:old,after:next});current=current.slice(0,at)+next+current.slice(at+old.length);from=at+next.length;}return current;}\n function func(name,next){const re=new RegExp(\"^def \"+name+\"\\\\(\",\"m\"),m=re.exec(current);if(!m)throw Error(\"function \"+name);const after=current.slice(m.index+1),n=/^(?:def |class |if __name__)/m.exec(after);const end=n?m.index+1+n.index:current.length;const old=current.slice(m.index,end);return exact(old,next.replace(/\\n*$/,\"\\n\\n\"),\"complete function \"+name);}\n function result(){let inverse=current;for(const e of [...edits].reverse()){if(inverse.slice(e.offset_bytes,e.offset_bytes+e.after.length)!==e.after)throw Error(\"inverse \"+e.role);inverse=inverse.slice(0,e.offset_bytes)+e.before+inverse.slice(e.offset_bytes+e.after.length);}if(inverse!==before)throw Error(\"whole inverse \"+label);return{before:{...H.identity(before)},after:{...H.identity(current)},complete_before:before,complete_after:current,complete_inverse:inverse,edits};}\n return{exact,all,func,result,get:()=>current};\n}";
const PUBLIC_BLOCKS={"verify_component":"def verify_component(root, I):\n    verifier = module(root, I[\"programs\"][\"package_verifier\"], \"public_mean_package_source_verifier\")\n    return verifier.verify(I, lambda pin: fixed(root, pin)[1])\n","public_suite_modules":"def public_suite_modules(root, I):\n    original, unused, plan = mean_suite_modules(root, I)\n    suite = module(root, I[\"programs\"][\"public_suite\"], \"public_mean_actual_suite\")\n    extension = module(root, I[\"programs\"][\"public_api_extension\"], \"public_mean_actual_api_extension\")\n    binder = module(root, I[\"programs\"][\"bind_public_package\"], \"public_mean_complete_initializer_binder\")\n    public_plan = decode(fixed(root, I[\"public_plan\"])[1])\n    need(public_plan[\"schema\"] == \"heptatorch.f64.mean-ad.public-entry-plan.v1\"\n         and public_plan[\"original_AD_suite\"] == I[\"programs\"][\"suite\"]\n         and public_plan[\"original_AD_plan\"] == I[\"plan\"]\n         and public_plan[\"candidate_initializer\"] == I[\"programs\"][\"initializer\"]\n         and public_plan[\"programs\"][\"public_suite\"] == I[\"programs\"][\"public_suite\"]\n         and public_plan[\"programs\"][\"public_api_extension\"] == I[\"programs\"][\"public_api_extension\"]\n         and public_plan[\"programs\"][\"bind_public_package\"] == I[\"programs\"][\"bind_public_package\"]\n         and public_plan[\"call_forms\"] == [\"tensor\", \"functional\"]\n         and public_plan[\"invocation\"][\"total_paired\"] == 75\n         and public_plan[\"invocation\"][\"total_native_only\"] == 24\n         and len(public_plan[\"public_paired\"]) == 4\n         and len(public_plan[\"public_native_only\"]) == 10,\n         \"exact complete public entry plan and the unchanged original71/14 suite\")\n    need(suite.SCHEMA == \"heptatorch.f64.mean-ad.public-entry-suite.v1\"\n         and suite.LOCAL_PASS == \"PASS_PUBLIC_MEAN_ENTRY_LOCAL_CHECKS\"\n         and callable(suite.run_suite) and callable(suite.compare_paired)\n         and extension.CALL_FORMS == (\"tensor\", \"functional\")\n         and callable(binder.execute_public_initializer),\n         \"actual public suite, call forms and complete initializer binder interfaces\")\n    return suite, extension, public_plan, binder\n\n\ndef validate_suite(value, plan, native, I, public_plan, call_form):\n    need(type(value) is dict\n         and value[\"schema\"] == \"heptatorch.f64.mean-ad.public-entry-suite.v1\"\n         and value[\"status\"] == \"PASS_PUBLIC_MEAN_ENTRY_LOCAL_CHECKS\"\n         and value[\"backend\"] == (\"native\" if native else \"torch\")\n         and value[\"public_call_form\"] == call_form\n         and value[\"complete_public_plan\"] == public_plan\n         and value[\"complete_original_AD_plan\"] == plan\n         and value[\"actual_public_Tensor_or_package_calls\"] is True\n         and value[\"simulated_tensor_execution\"] is False\n         and value[\"original_71_case_suite_and_comparator_unchanged\"] is True\n         and value[\"cross_backend_comparison_performed\"] is False,\n         \"complete actual public package call report with both original fixed plans\")\n    validate_original_suite(value[\"complete_original_AD_suite_report\"], plan, native, I)\n    pairs, controls = value[\"public_paired\"], value[\"public_native_only\"]\n    need(len(pairs) == 4\n         and [row[\"name\"] for row in pairs] == [row[\"name\"] for row in public_plan[\"public_paired\"]]\n         and all(set(row) == {\"name\", \"status\", \"observed\"}\n                 and row[\"status\"] == \"PASS\" and type(row[\"observed\"]) is dict\n                 and row[\"observed\"] for row in pairs),\n         \"four complete actual F32 public routing rows\")\n    need(len(controls) == (10 if native else 0)\n         and (not native or [row[\"name\"] for row in controls] ==\n              [row[\"name\"] for row in public_plan[\"public_native_only\"]])\n         and all(set(row) == {\"name\", \"status\", \"observed\"} and row[\"status\"] == \"PASS\"\n                 for row in controls),\n         \"ten complete public API refusal controls stay separate from Torch comparisons\")\n    for row, case in zip(controls, public_plan[\"public_native_only\"]):\n        observed = row[\"observed\"]\n        before, after = observed[\"before_checkpoint\"][\"owner\"], observed[\"after_checkpoint\"][\"owner\"]\n        need(before == after and set(before) == {\"pointer\", \"length\", \"live\", \"identity\"}\n             and observed[\"complete_error\"][\"type\"] == case[\"error_type\"],\n             \"public refusal retains the complete four-field original Owner state and exact error\")\n    need(value[\"errors\"] == [] and value[\"progress_errors\"] == []\n         and all(row[\"status\"] == \"OBSERVED\" for row in value[\"observations\"])\n         and value[\"cleanup\"] and all(row[\"status\"] == \"RETURNED\"\n             and row[\"complete_return_repr\"] == \"None\" for row in value[\"cleanup\"])\n         and all(row[\"status\"] == \"OBSERVED\" for row in value[\"checkpoints\"]),\n         \"all public reads, cleanup, checkpoints and atomic progress completed\")\n","import_candidate_modules":"def import_candidate_modules(base, I, copied, original, after, registered):\n    need(type(registered) is dict and not registered,\n         \"fresh mutable cleanup map before any actual candidate module import\")\n    native_path = copied / \"heptatorch/tensors.py\"\n    values_path = original / \"heptatorch/values.py\"\n    values_raw, unused = base.whole(values_path)\n    need(identity(values_raw) == {key: I[\"values_source\"][key]\n                                 for key in (\"bytes\", \"sha256\", \"blob_sha\")}\n         and base.whole(copied / \"heptatorch/values.py\")[0] == values_raw\n         and base.whole(native_path)[0] == after,\n         \"whole real copied runtime and original canonical values dependency\")\n    prefix = \"heptatorch\"\n    need(not any(name in (prefix, \"heptatorch_optimizer\") or name.startswith(prefix + \".\") for name in sys.modules),\n         \"fresh entire candidate namespace before importing real package sources\")\n    try:\n        package_spec = importlib.util.spec_from_file_location(\n            prefix, copied / \"heptatorch/__init__.py\",\n            submodule_search_locations=[str(copied / \"heptatorch\")])\n        need(package_spec is not None and package_spec.loader is not None, \"actual installed package spec\")\n        package = importlib.util.module_from_spec(package_spec)\n        sys.modules[prefix] = package\n        values_spec = importlib.util.spec_from_file_location(prefix + \".values\", values_path)\n        need(values_spec is not None and values_spec.loader is not None, \"actual original values module spec\")\n        values = importlib.util.module_from_spec(values_spec)\n        sys.modules[values.__name__] = values\n        package.values = values\n        exec(compile(values_raw, str(values_path), \"exec\", dont_inherit=True, optimize=0), values.__dict__)\n        tensors_spec = importlib.util.spec_from_file_location(prefix + \".tensors\", native_path)\n        need(tensors_spec is not None and tensors_spec.loader is not None, \"actual copied tensors module spec\")\n        tensors = importlib.util.module_from_spec(tensors_spec)\n        sys.modules[tensors.__name__] = tensors\n        package.tensors = tensors\n        exec(compile(after, str(native_path), \"exec\", dont_inherit=True, optimize=0), tensors.__dict__)\n        need(tensors._values is values and Path(values.__file__) == values_path\n             and values._ROOT == original,\n             \"actual original qualified values path and runtime dependency namespace\")\n        return tensors\n    finally:\n        registered.update({name: value for name, value in tuple(sys.modules.items())\n                           if name in (prefix, \"heptatorch_optimizer\") or name.startswith(prefix + \".\")})\n\n\ndef remove_candidate_modules(registered):\n    need(type(registered) is dict, \"real mutable imported namespace map\")\n    if not registered:\n        return []\n    prefix = \"heptatorch\"\n    current = {name: value for name, value in tuple(sys.modules.items())\n               if name in (prefix, \"heptatorch_optimizer\") or name.startswith(prefix + \".\")}\n    mismatch = [name for name, value in registered.items() if current.get(name) is not value]\n    names = sorted(current, key=lambda name: (name.count(\".\"), name), reverse=True)\n    for name in names:\n        del sys.modules[name]\n    need(not any(name in (prefix, \"heptatorch_optimizer\") or name.startswith(prefix + \".\") for name in sys.modules),\n         \"complete actual candidate namespace removed including initializer relative imports\")\n    need(not mismatch, \"all imported candidate module objects remained unchanged until cleanup\")\n    return names\n","execute_public_package":"def execute_public_package(base, root, I, tensors, registered, binder, report):\n    copied = Path(tensors.__file__).parents[1]\n    before_path = list(sys.path)\n    primary = None\n    try:\n        need(tensors.__package__ == \"heptatorch\"\n             and \"heptatorch_optimizer\" not in sys.modules,\n             \"the real installed package namespace and a fresh actual optimizer bridge\")\n        sys.path.insert(0, str(copied))\n        package = binder.execute_public_initializer(\n            base, tensors, registered, I[\"programs\"][\"initializer\"], report)\n        P = decode(fixed(root, I[\"public_contract\"])[1])\n        complete = {}\n        for name, value in tuple(sys.modules.items()):\n            if name in (\"heptatorch\", \"heptatorch_optimizer\") or name.startswith(\"heptatorch.\"):\n                registered[name] = value\n                path = Path(value.__file__)\n                if name == \"heptatorch.values\":\n                    expected = I[\"values_source\"]\n                    need(value is tensors._values, \"the actual original qualified values module\")\n                else:\n                    relative = path.relative_to(copied).as_posix()\n                    expected = (I[\"programs\"][\"runtime_candidate\"] if relative == \"heptatorch/tensors.py\"\n                                else I[\"programs\"][\"initializer\"] if relative == \"heptatorch/__init__.py\"\n                                else P[\"installed_package\"][relative])\n                raw, fact = base.whole(path)\n                need(identity(raw) == {key: expected[key] for key in (\"bytes\", \"sha256\", \"blob_sha\")},\n                     \"whole original relative or absolute public import \" + name)\n                complete[name] = dict(path=str(path), source=expected, file=fact)\n        report[\"complete_public_imports\"] = complete\n        need(\"heptatorch_optimizer\" in complete\n             and \"heptatorch._optimizer\" in complete\n             and package.optim.SGD is sys.modules[\"heptatorch_optimizer\"].SGD\n             and sys.modules[\"heptatorch._optimizer.owned\"].Tensor is tensors.Tensor\n             and sys.modules[\"heptatorch._optimizer.runtime\"].Runtime is tensors.Runtime,\n             \"unchanged original absolute optimizer imports bind the actual candidate module objects\")\n        report[\"original_absolute_imports_executed\"] = True\n        return package\n    except BaseException as error:\n        primary = error\n        report.setdefault(\"outer_import_errors\", []).append(complete_error(error))\n        raise\n    finally:\n        sys.path[:] = before_path\n        registered.update({name: value for name, value in tuple(sys.modules.items())\n                           if name in (\"heptatorch\", \"heptatorch_optimizer\")\n                           or name.startswith(\"heptatorch.\")})\n        report[\"complete_import_namespace_names\"] = sorted(registered)\n        report[\"sys_path_restored\"] = sys.path == before_path\n\n"};
const AUTHORED={"verifier":"\"\"\"Verify the complete composed public package against both immutable predecessors.\"\"\"\nimport hashlib\nimport json\n\n\ndef need(ok, label):\n    if not ok:\n        raise ValueError(\"public mean complete package: \" + label)\n\n\ndef identity(raw):\n    return dict(blob_sha=hashlib.sha1(b\"blob \" + str(len(raw)).encode(\"ascii\") + b\"\\0\" + raw).hexdigest(),\n                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())\n\n\ndef wanted(pin):\n    return {key: pin[key] for key in (\"blob_sha\", \"bytes\", \"sha256\")}\n\n\ndef verify(I, read):\n    def fixed(pin):\n        raw = read(pin)\n        need(type(raw) is bytes and identity(raw) == wanted(pin), \"whole source \" + pin[\"path\"])\n        return raw\n\n    binding = I[\"public_binding\"]\n    component = json.loads(fixed(I[\"runtime_loading_component\"]))\n    direct = json.loads(fixed(binding[\"direct_component\"]))\n    donor = json.loads(fixed(binding[\"public_component\"]))\n    original = fixed(I[\"runtime_base\"])\n    direct_raw = fixed(binding[\"direct_runtime\"])\n    candidate = fixed(I[\"programs\"][\"runtime_candidate\"])\n    original_init = fixed(binding[\"initializer_before\"])\n    candidate_init = fixed(I[\"programs\"][\"initializer\"])\n    need(component[\"schema\"] == \"heptatorch.f64.mean-ad.complete-public-loading-component.v1\"\n         and component[\"qualifier\"] == I[\"programs\"][\"qualifier\"]\n         and component[\"direct_runtime\"] == binding[\"direct_runtime\"]\n         and component[\"direct_component\"] == binding[\"direct_component\"]\n         and component[\"public_component\"] == binding[\"public_component\"]\n         and len(component[\"outputs\"]) == 2,\n         \"closed actual 4012 composition endpoints\")\n    need(direct[\"schema\"] == \"heptatorch.f64.mean-ad.complete-runtime-loading-component.v1\"\n         and direct[\"before\"][\"source\"].encode(\"utf-8\") == original\n         and direct[\"after\"][\"source\"].encode(\"utf-8\") == direct_raw\n         and direct[\"changed_methods\"] == [\"Runtime._load\"],\n         \"whole unchanged direct 4012 loading predecessor\")\n    load = direct[\"edit\"]\n    at, old, new = load[\"offset\"], load[\"before\"].encode(\"utf-8\"), load[\"after\"].encode(\"utf-8\")\n    need(type(at) is int and original[at:at+len(old)] == old\n         and direct_raw[at:at+len(new)] == new\n         and original[:at] + new + original[at+len(old):] == direct_raw\n         and direct_raw[:at] + old + direct_raw[at+len(new):] == original,\n         \"one complete direct loader forward and inverse\")\n    need(donor[\"schema\"] == \"heptatorch.f64.mean-ad.complete-public-api-component.v1\"\n         and [row[\"installed_relative\"] for row in donor[\"outputs\"]] ==\n             [\"heptatorch/tensors.py\", \"heptatorch/__init__.py\"],\n         \"complete reviewed public Tensor and initializer donor\")\n    donor_before = fixed(donor[\"outputs\"][0][\"before\"])\n    donor_after = fixed(donor[\"outputs\"][0][\"after\"])\n    current = donor_before\n    for edit in donor[\"outputs\"][0][\"edits\"]:\n        offset = edit[\"offset_bytes\"]\n        left, right = edit[\"before\"].encode(\"utf-8\"), edit[\"after\"].encode(\"utf-8\")\n        need(current[offset:offset+len(left)] == left, \"whole original public donor before segment\")\n        current = current[:offset] + right + current[offset+len(left):]\n    need(current == donor_after, \"whole reviewed original public donor forward\")\n    for edit in reversed(donor[\"outputs\"][0][\"edits\"]):\n        offset = edit[\"offset_bytes\"]\n        left, right = edit[\"before\"].encode(\"utf-8\"), edit[\"after\"].encode(\"utf-8\")\n        need(current[offset:offset+len(right)] == right, \"whole original public donor inverse segment\")\n        current = current[:offset] + left + current[offset+len(right):]\n    need(current == donor_before, \"whole original public donor inverse\")\n    rows = component[\"outputs\"]\n    need([row[\"installed_relative\"] for row in rows] ==\n         [\"heptatorch/tensors.py\", \"heptatorch/__init__.py\"]\n         and rows[0][\"before\"] == I[\"runtime_base\"]\n         and rows[0][\"after\"] == I[\"programs\"][\"runtime_candidate\"]\n         and rows[1][\"before\"] == binding[\"initializer_before\"]\n         and rows[1][\"after\"] == I[\"programs\"][\"initializer\"],\n         \"both complete installed public files are admitted\")\n    for index, (row, before, after) in enumerate(zip(\n            rows, (original, original_init), (candidate, candidate_init))):\n        need(row[\"before_source\"].encode(\"utf-8\") == before\n             and row[\"after_source\"].encode(\"utf-8\") == after,\n             \"complete literal public source boundaries\")\n        current = before\n        for edit in row[\"edits\"]:\n            offset = edit[\"offset_bytes\"]\n            left, right = edit[\"before\"].encode(\"utf-8\"), edit[\"after\"].encode(\"utf-8\")\n            need(type(offset) is int and offset >= 0 and current[offset:offset+len(left)] == left,\n                 \"complete sequential public before segment\")\n            current = current[:offset] + right + current[offset+len(left):]\n        need(current == after, \"whole public forward\")\n        for edit in reversed(row[\"edits\"]):\n            offset = edit[\"offset_bytes\"]\n            left, right = edit[\"before\"].encode(\"utf-8\"), edit[\"after\"].encode(\"utf-8\")\n            need(current[offset:offset+len(right)] == right, \"complete public inverse segment\")\n            current = current[:offset] + left + current[offset+len(right):]\n        need(current == before, \"whole public inverse\")\n        expected = donor[\"outputs\"][index][\"edits\"]\n        surface = row[\"edits\"][1:-1] if index == 0 else row[\"edits\"]\n        fields = (\"role\", \"kind\", \"before\", \"after\", \"anchor\")\n        need([{key: e[key] for key in fields if key in e} for e in surface] ==\n             [{key: e[key] for key in fields if key in e} for e in expected],\n             \"all complete public donor edits retained in exact order\")\n    first, last = rows[0][\"edits\"][0], rows[0][\"edits\"][-1]\n    need(first[\"offset_bytes\"] == load[\"offset\"] and first[\"before\"] == load[\"before\"]\n         and first[\"after\"] == load[\"after\"] and last[\"before\"] == load[\"after\"],\n         \"actual public methods compose onto the complete direct 4012 loader\")\n    old_pin = direct[\"qualifier\"]\n    new_pin = I[\"programs\"][\"qualifier\"]\n    before_literal = json.dumps({key: old_pin[key] for key in (\"bytes\", \"sha256\")}, separators=(\",\", \":\"))\n    after_literal = json.dumps({key: new_pin[key] for key in (\"bytes\", \"sha256\")}, separators=(\",\", \":\"))\n    expected_load = load[\"after\"].replace(before_literal, after_literal)\n    expected_load = expected_load.replace(\n        'and self._proof[\"Tensor_operations_unchanged\"] is True',\n        'and self._proof[\"Tensor_operations_unchanged\"] is False\\n'\n        '              and self._proof[\"public_surface_exactly_composed\"] is True')\n    need(load[\"after\"].count(before_literal) == 1\n         and load[\"after\"].count('and self._proof[\"Tensor_operations_unchanged\"] is True') == 1\n         and last[\"after\"] == expected_load\n         and candidate.count(expected_load.encode(\"utf-8\")) == 1,\n         \"only qualifier binding and explicit public surface scope change inside the direct loader\")\n    need(len(rows[0][\"edits\"]) == 14 and len(rows[1][\"edits\"]) == 2\n         and identity(candidate_init) == wanted(donor[\"outputs\"][1][\"after\"])\n         and identity(original_init) == wanted(donor[\"outputs\"][1][\"before\"]),\n         \"exact fourteen runtime edits and two unchanged initializer edits\")\n    return component, original, candidate\n","interfaces":"\"\"\"Actual CPython tests of the complete copied public package import boundary.\n\nNo Runtime or native Tensor operation is executed. These controls use the same\nphysical package importer, unchanged initializer binder and cleanup functions as\nthe actual public native children.\n\"\"\"\nimport copy\nimport hashlib\nimport json\nfrom pathlib import Path\nimport sys\nimport traceback\nimport types\n\n\ndef identity(raw):\n    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),\n                blob_sha=hashlib.sha1(b\"blob \" + str(len(raw)).encode(\"ascii\") + b\"\\0\" + raw).hexdigest())\n\n\ndef error_record(error):\n    return dict(module=type(error).__module__, type=type(error).__qualname__,\n                message=str(error), traceback=\"\".join(traceback.format_exception(error)),\n                notes=list(getattr(error, \"__notes__\", ())))\n\n\ndef run(base, root, I, output, importer, remover, binder, extension, verifier, execute):\n    base.need(sys.implementation.name == \"cpython\" and sys.version_info[:2] == (3, 12)\n              and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode\n              and __debug__, \"actual isolated unoptimized CPython3.12 interface controls\")\n    output = output.absolute()\n    base.need(not output.exists() and output.resolve() == output, \"fresh actual interface control output\")\n    output.mkdir(parents=True)\n    def read(pin):\n        path = root / pin[\"path\"]\n        raw, fact = base.whole(path)\n        base.need(identity(raw) == {key: pin[key] for key in (\"bytes\", \"sha256\", \"blob_sha\")},\n                  \"whole actual interface source \" + pin[\"path\"])\n        sources[str(path)] = fact\n        return raw\n    sources = {}\n    report = dict(schema=\"heptatorch.f64.mean-ad.public-import-source-controls.v1\",\n                  status=\"ENTERED\", actual_CPython=True, actual_native=False, actual_Torch=False,\n                  actual_HIA_compiler=False, controlled_cases=[],\n                  complete_source_inputs=sources, complete_retention_errors=[],\n                  copied_original_nn_and_optimizer_sources_unchanged=True,\n                  manual_package_export_alias_assigned=False, numerical_qualification_claimed=False)\n    primary = None\n    try:\n        report[\"complete_compiled_programs\"] = []\n        for role, pin in I[\"programs\"].items():\n            raw = read(pin)\n            base.need(pin[\"path\"].endswith(\".py\"), \"every generated program is an explicit Python source\")\n            compile(raw, str(root / pin[\"path\"]), \"exec\", dont_inherit=True, optimize=0)\n            report[\"complete_compiled_programs\"].append(dict(role=role, source=pin))\n        base.need(len(report[\"complete_compiled_programs\"]) == len(I[\"programs\"]),\n                  \"every complete fixed program compiled before actual package imports\")\n        component, original, runtime = verifier(root, I)\n        report[\"complete_public_component\"] = I[\"runtime_loading_component\"]\n        P = json.loads(read(I[\"public_contract\"]))\n        originals = {relative: read(pin) for relative, pin in P[\"installed_package\"].items()}\n        values = read(I[\"values_source\"])\n        initializer = read(I[\"programs\"][\"initializer\"])\n        adapter_raw = read(I[\"programs\"][\"native_adapter\"])\n        adapter = types.ModuleType(\"source_controls_original_native_adapter\")\n        adapter.__file__ = str(root / I[\"programs\"][\"native_adapter\"][\"path\"])\n        exec(compile(adapter_raw, adapter.__file__, \"exec\", dont_inherit=True, optimize=0), adapter.__dict__)\n        for label in (\"complete-public-import-a\", \"complete-public-import-b\",\n                      \"wrong-complete-initializer-identity\", \"missing-original-optimizer-bridge\",\n                      \"occupied-real-package-namespace\"):\n            directory = output / label\n            directory.mkdir()\n            copied, original_values = directory / \"candidate\", directory / \"original-values\"\n            copied.mkdir()\n            original_values.mkdir()\n            for relative, raw in originals.items():\n                if label == \"missing-original-optimizer-bridge\" and relative == \"heptatorch_optimizer.py\":\n                    continue\n                body = (runtime if relative == \"heptatorch/tensors.py\"\n                        else initializer if relative == \"heptatorch/__init__.py\" else raw)\n                base.write_bytes(copied / relative, body)\n            base.write_bytes(copied / \"heptatorch/values.py\", values)\n            base.write_bytes(original_values / \"heptatorch/values.py\", values)\n            registered, binding = {}, {}\n            row = dict(name=label, status=\"ENTERED\", binding=binding,\n                       complete_before_sys_path=list(sys.path))\n            report[\"controlled_cases\"].append(row)\n            failure = None\n            try:\n                tensors = importer(base, I, copied, original_values, runtime, registered)\n                if label == \"occupied-real-package-namespace\":\n                    try:\n                        importer(base, I, copied, original_values, runtime, {})\n                    except ValueError as error:\n                        row[\"expected_error\"] = error_record(error)\n                    else:\n                        raise AssertionError(\"a second actual import must refuse an occupied real namespace\")\n                else:\n                    selected = copy.deepcopy(I)\n                    if label == \"wrong-complete-initializer-identity\":\n                        selected[\"programs\"][\"initializer\"][\"sha256\"] = \"0\" * 64\n                    if label in (\"wrong-complete-initializer-identity\", \"missing-original-optimizer-bridge\"):\n                        try:\n                            execute(base, root, selected, tensors, registered, binder, binding)\n                        except BaseException as error:\n                            wanted = ValueError if label == \"wrong-complete-initializer-identity\" else ModuleNotFoundError\n                            base.need(type(error) is wanted, \"the exact actual import-boundary rejection\")\n                            row[\"expected_error\"] = error_record(error)\n                        else:\n                            raise AssertionError(\"the controlled invalid actual package import must fail\")\n                        base.need(binding[\"complete_initializer_executed\"] is False,\n                                  \"failed initializer is never reported as fully executed\")\n                    else:\n                        package = execute(base, root, I, tensors, registered, binder, binding)\n                        base.need(package.__name__ == package.__package__ == \"heptatorch\"\n                                  and package.__spec__.name == \"heptatorch\"\n                                  and package.mean is tensors.mean and package.Tensor is tensors.Tensor\n                                  and package.nn.Tensor is tensors.Tensor\n                                  and package.optim.SGD is sys.modules[\"heptatorch_optimizer\"].SGD\n                                  and binding[\"complete_initializer_executed\"] is True\n                                  and binding[\"manual_export_alias_assigned\"] is False\n                                  and binding[\"original_absolute_imports_executed\"] is True,\n                                  \"real complete public initializer imports original nn and absolute optimizers\")\n                        row[\"actual_public_exports\"] = list(package.__all__)\n                        row[\"actual_call_form_interfaces\"] = []\n                        for form in (\"tensor\", \"functional\"):\n                            actual_class = extension.native_api_class(adapter.NativeAPI, package, call_form=form)\n                            base.need(actual_class.__bases__ == (adapter.NativeAPI,)\n                                      and actual_class.public_mean_package is package\n                                      and actual_class.public_mean_call_form == form,\n                                      \"both real public extension factories bind the original NativeAPI and real package\")\n                            row[\"actual_call_form_interfaces\"].append(form)\n                        try:\n                            package.mean([1.0, 3.0])\n                        except TypeError as error:\n                            row[\"actual_functional_input_type_error\"] = error_record(error)\n                        else:\n                            raise AssertionError(\"actual public package mean must reject a non-Tensor input\")\n                row[\"status\"] = \"PASS\"\n            except BaseException as error:\n                failure = error\n                row[\"status\"] = \"FAIL\"\n                row[\"complete_error\"] = error_record(error)\n                raise\n            finally:\n                try:\n                    row[\"complete_removed_candidate_modules\"] = remover(registered)\n                    row[\"complete_after_sys_path\"] = list(sys.path)\n                    base.need(row[\"complete_after_sys_path\"] == row[\"complete_before_sys_path\"],\n                              \"all original interpreter paths restored after actual import\")\n                    base.need(not any(name in (\"heptatorch\", \"heptatorch_optimizer\")\n                                      or name.startswith(\"heptatorch.\") for name in sys.modules),\n                              \"every real candidate and absolute bridge namespace removed\")\n                    row[\"all_actual_candidate_namespaces_removed\"] = True\n                except BaseException as cleanup:\n                    row[\"cleanup_error\"] = error_record(cleanup)\n                    if failure is not None:\n                        failure.add_note(\"actual source import cleanup also failed: \" + repr(cleanup))\n                    else:\n                        raise\n        base.need(len(report[\"controlled_cases\"]) == 5\n                  and all(row[\"status\"] == \"PASS\" for row in report[\"controlled_cases\"]),\n                  \"five actual full-import, identity-refusal and exception-cleanup controls\")\n        for path, fact in sources.items():\n            base.need(base.whole(path, fact[\"identity\"])[1] == fact,\n                      \"every complete actual original source remains unchanged\")\n        report[\"status\"] = \"PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES\"\n    except BaseException as error:\n        primary = error\n        report[\"status\"] = \"FAIL_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES\"\n        report[\"complete_error\"] = error_record(error)\n        raise\n    finally:\n        report[\"primary_present\"] = primary is not None\n        try:\n            fact = base.write(output / \"source-interface-report.json\", report)\n            raw, saved = base.whole(output / \"source-interface-report.json\")\n            base.need(saved == fact and json.loads(raw) == report, \"complete actual source interface return\")\n        except BaseException as retention:\n            report[\"complete_retention_errors\"].append(error_record(retention))\n            if primary is not None:\n                primary.add_note(\"interface report retention also failed: \" + repr(retention))\n            else:\n                raise\n    return report\n\n\ndef main():\n    import argparse\n    parser = argparse.ArgumentParser()\n    parser.add_argument(\"--repository\", type=Path, required=True)\n    parser.add_argument(\"--fixture\", type=Path, required=True)\n    parser.add_argument(\"--fixture-sha256\", required=True)\n    parser.add_argument(\"--output\", type=Path, required=True)\n    args = parser.parse_args()\n    root = args.repository.absolute()\n    raw = args.fixture.read_bytes()\n    if hashlib.sha256(raw).hexdigest() != args.fixture_sha256:\n        raise ValueError(\"whole fixed public fixture\")\n    I = json.loads(raw)\n    driver_pin = I[\"programs\"][\"driver\"]\n    driver_path = root / driver_pin[\"path\"]\n    body = driver_path.read_bytes()\n    if identity(body) != {key: driver_pin[key] for key in (\"bytes\", \"sha256\", \"blob_sha\")}:\n        raise ValueError(\"whole actual public driver\")\n    driver = types.ModuleType(\"public_mean_actual_source_interface_driver\")\n    driver.__file__ = str(driver_path)\n    exec(compile(body, str(driver_path), \"exec\", dont_inherit=True, optimize=0), driver.__dict__)\n    driver.fixed(root, I[\"programs\"][\"source_interfaces\"])\n    base = driver.module(root, I[\"original_roles\"][\"physical_common\"], \"public_source_actual_physical_common\")\n    unused, extension, plan, binder = driver.public_suite_modules(root, I)\n    report = run(base, root, I, args.output, driver.import_candidate_modules,\n                 driver.remove_candidate_modules, binder, extension,\n                 driver.verify_component, driver.execute_public_package)\n    driver.emit_complete_json(\"public-mean-actual-source-interface-report\",\n                              (json.dumps(report, sort_keys=True, indent=2) + \"\\n\").encode(\"utf-8\"))\n\n\nif __name__ == \"__main__\":\n    main()\n","join":"\"\"\"Re-read both independently bounded actual public call forms and join strict rows.\"\"\"\nimport argparse\nimport hashlib\nimport json\nfrom pathlib import Path\nimport sys\nimport traceback\nimport types\n\n\ndef need(ok, message):\n    if not ok:\n        raise ValueError(\"public mean actual join: \" + message)\n\n\ndef identity(raw):\n    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),\n                blob_sha=hashlib.sha1(b\"blob \" + str(len(raw)).encode(\"ascii\") + b\"\\0\" + raw).hexdigest())\n\n\ndef error_record(error):\n    return dict(module=type(error).__module__, type=type(error).__qualname__,\n                message=str(error), traceback=\"\".join(traceback.format_exception(error)),\n                notes=list(getattr(error, \"__notes__\", ())))\n\n\ndef verify_collection(base, driver, root, F, fixture, form, path):\n    raw, fact = base.whole(path)\n    report = driver.decode(raw)\n    need(report[\"schema\"] == \"heptatorch.f64.mean-ad.actual-public-collection.v1\"\n         and report[\"status\"] == \"PASS_ISOLATED_PUBLIC_MEAN_COMPLETE75X2_STRICT_COMPARISON\"\n         and report[\"fixture\"] == fixture and report[\"public_call_form\"] == form\n         and report[\"public_plan\"] == F[\"public_plan\"]\n         and report[\"public_suite\"] == F[\"programs\"][\"public_suite\"]\n         and report[\"common_build_fixture\"] == F[\"common_build_fixture\"]\n         and report[\"candidate\"] == F[\"candidate\"] and report[\"component\"] == F[\"component\"]\n         and report[\"complete_driver_identity\"] ==\n             {key: F[\"programs\"][\"driver\"][key] for key in (\"bytes\", \"sha256\", \"blob_sha\")},\n         \"whole exact actual public collector and fixed input identities\")\n    need(report[\"actual_Torch_reference_processes\"] == 1\n         and report[\"actual_native_Runtime_processes\"] == 2\n         and report[\"actual_native_paired_cases\"] == 150\n         and report[\"actual_native_only_controls\"] == 48\n         and report[\"complete_original_empty_Owner_proofs\"] == 2\n         and report[\"actual_cold_paired_observations_equal\"] is True\n         and report[\"complete_retention_errors\"] == [] and report[\"primary_present\"] is False\n         and report[\"actual_CPython\"] is True and report[\"actual_Torch_in_collector\"] is False\n         and report[\"canonical_installation_modified\"] is False\n         and report[\"candidate_installation_admitted\"] is False\n         and report[\"Runtime_loading_layer_derived\"] is True\n         and report[\"Tensor_operations_unchanged\"] is False\n         and report[\"complete_package_before_and_after_rechecked\"] is True\n         and report[\"original_private_eleven_checks_unchanged\"] is True\n         and report[\"old_image_qualification_transferred\"] is False\n         and report[\"mean_application_qualified\"] is False\n         and report[\"full_PyTorch_qualification\"] is False\n         and report[\"Tensor_methods_simulated\"] is False,\n         \"actual two-cold75/24/1 finite public scope and all original terminal flags\")\n    processes = report[\"complete_processes\"]\n    need(len(processes) == 3 and [row[\"name\"] for row in processes] ==\n         [\"torch\", \"native-a\", \"native-b\"],\n         \"exact one original Torch and two original native child processes\")\n    children = {}\n    for row in processes:\n        need(row[\"status\"] == \"PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK\"\n             and row[\"complete_original_supervisor\"][\"timeout_seconds\"] == 600\n             and row[\"argv\"].count(\"--call-form\") == 1\n             and row[\"argv\"][row[\"argv\"].index(\"--call-form\") + 1] == form,\n             \"one actual explicit public form under each unchanged600-second child deadline\")\n        child_fact = row[\"complete_child_report\"]\n        child_path = Path(child_fact[\"path\"])\n        child_path.relative_to(path.parent / \"children\")\n        child_raw, child_again = base.whole(child_path, child_fact[\"identity\"])\n        need(child_again == child_fact, \"whole original physical child record unchanged\")\n        child = driver.decode(child_raw)\n        need(child[\"status\"] == \"PASS_ACTUAL_FINITE_CANDIDATE_CHILD\"\n             and child[\"public_call_form\"] == form\n             and child[\"actual_CPython\"] is True and child[\"primary_present\"] is False\n             and child[\"complete_retention_errors\"] == [],\n             \"complete public child terminal\")\n        suite_fact = child[\"complete_suite_report\"][\"fact\"]\n        suite_raw, suite_again = base.whole(suite_fact[\"path\"], suite_fact[\"identity\"])\n        suite = driver.decode(suite_raw)\n        need(suite_again == suite_fact and suite == child[\"complete_suite_report\"][\"value\"],\n             \"complete independently re-read actual public suite\")\n        children[row[\"name\"]] = suite\n        if row[\"backend\"] == \"native\":\n            bound = child[\"complete_public_binding\"]\n            need(bound[\"complete_initializer_executed\"] is True\n                 and bound[\"manual_export_alias_assigned\"] is False\n                 and bound[\"original_absolute_imports_executed\"] is True\n                 and bound[\"sys_path_restored\"] is True\n                 and child[\"isolated_candidate_modules_removed\"] is True\n                 and set(child[\"complete_removed_candidate_modules\"]) ==\n                     set(bound[\"complete_import_namespace_names\"]),\n                 \"both public files actually loaded and every original import namespace removed\")\n    comparisons = report[\"complete_comparison_reports\"]\n    need(len(comparisons) == 2 and [row[\"side\"] for row in comparisons] == [\"a\", \"b\"],\n         \"both independent cold comparison files\")\n    flattened = []\n    for row in comparisons:\n        comparison_path = Path(row[\"fact\"][\"path\"])\n        comparison_path.relative_to(path.parent)\n        raw, actual = base.whole(comparison_path, row[\"fact\"][\"identity\"])\n        compared = driver.decode(raw)\n        need(actual == row[\"fact\"] and compared == row[\"value\"],\n             \"whole comparison file and collector return agree\")\n        need(compared[\"schema\"] == \"heptatorch.f64.mean-ad.public-entry-comparison.v1\"\n             and compared[\"status\"] == \"PASS_COMPLETE_EXACT_PUBLIC_MEAN_CASES\"\n             and compared[\"public_call_form\"] == form\n             and compared[\"original_71_case_comparator_unchanged\"] is True\n             and compared[\"tolerance_used\"] is False\n             and compared[\"source_predictions_used_as_oracle\"] is False\n             and compared[\"NaN_class_only_original_payloads_retained\"] is True\n             and compared[\"full_F64_mean_equivalence_claimed\"] is False,\n             \"strict actual public comparison with all original bits and payload custody\")\n        original = compared[\"complete_original_AD_comparison\"]\n        need(original[\"schema\"] == \"heptatorch.f64.mean-ad.strict-paired-comparison.v1\"\n             and original[\"status\"] == \"PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES\"\n             and original[\"finite_infinity_signed_zero_original_bits_compared\"] is True\n             and original[\"NaN_class_only_in_comparison_original_payloads_retained_in_reports\"] is True\n             and original[\"tolerance_used\"] is False\n             and original[\"source_predictions_used_as_oracle\"] is False\n             and len(original[\"complete_comparisons\"]) == 71,\n             \"the unchanged original complete71 comparator result is retained\")\n        rows = compared[\"complete_comparisons\"]\n        need(len(rows) == 75 and [item[\"ordinal\"] for item in rows] == list(range(75))\n             and all(item[\"equal\"] is True for item in rows),\n             \"all75 complete strict comparisons for this cold execution\")\n        native = children[\"native-\" + row[\"side\"]]\n        torch = children[\"torch\"]\n        left = native[\"public_paired\"] + native[\"complete_original_AD_suite_report\"][\"paired\"]\n        right = torch[\"public_paired\"] + torch[\"complete_original_AD_suite_report\"][\"paired\"]\n        need(len(left) == len(right) == 75, \"both complete original populations\")\n        for index, item in enumerate(rows):\n            need(item[\"complete_native\"] == left[index]\n                 and item[\"complete_Torch\"] == right[index] and left[index] == right[index],\n                 \"exact complete actual rows independent of declared equal flags\")\n            flattened.append(dict(side=row[\"side\"], **item))\n    need(flattened == report[\"complete_comparisons\"] and len(flattened) == 150,\n         \"all complete two-cold comparison rows equal the physical collector\")\n    need(base.whole(path, fact[\"identity\"])[1] == fact,\n         \"whole collection remains unchanged after independent join\")\n    return dict(form=form, collection_file=fact, actual_source=report[\"actual_native_source\"],\n                actual_image=report[\"actual_native_image\"],\n                common_build_fixture=report[\"common_build_fixture\"],\n                complete_comparisons=flattened,\n                complete_original_empty_Owner_proofs=2, actual_native_only_controls=48,\n                actual_native_Runtime_processes=2, actual_Torch_reference_processes=1)\n\n\ndef main():\n    parser = argparse.ArgumentParser()\n    parser.add_argument(\"mode\", choices=(\"validate\", \"join\"))\n    parser.add_argument(\"--repository\", type=Path, required=True)\n    parser.add_argument(\"--fixture\", type=Path, required=True)\n    parser.add_argument(\"--fixture-sha256\", required=True)\n    parser.add_argument(\"--scope\", type=Path, required=True)\n    parser.add_argument(\"--call-form\", choices=(\"tensor\", \"functional\"))\n    parser.add_argument(\"--output\", type=Path, required=True)\n    args = parser.parse_args()\n    need(sys.implementation.name == \"cpython\" and sys.version_info[:2] == (3, 12)\n         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode\n         and __debug__, \"actual isolated unoptimized CPython3.12 complete join\")\n    root, scope = args.repository.absolute(), args.scope.absolute()\n    need(root.resolve(strict=True) == root and scope.resolve(strict=True) == scope,\n         \"canonical same-execution source and output scope\")\n    raw = args.fixture.read_bytes()\n    need(hashlib.sha256(raw).hexdigest() == args.fixture_sha256, \"fixed complete public fixture\")\n    fixture = dict(path=args.fixture.absolute().relative_to(root).as_posix(), **identity(raw))\n    F = json.loads(raw)\n    pin = F[\"programs\"][\"driver\"]\n    script = root / pin[\"path\"]\n    body = script.read_bytes()\n    need(identity(body) == {key: pin[key] for key in (\"bytes\", \"sha256\", \"blob_sha\")},\n         \"complete actual public driver identity\")\n    driver = types.ModuleType(\"public_mean_actual_join_driver\")\n    driver.__file__ = str(script)\n    exec(compile(body, str(script), \"exec\", dont_inherit=True, optimize=0), driver.__dict__)\n    base = driver.module(root, F[\"original_roles\"][\"physical_common\"], \"public_mean_actual_join_physical\")\n    report = dict(schema=\"heptatorch.f64.mean-ad.actual-public-join.v1\", status=\"ENTERED\",\n                  fixture=fixture, collections=[], complete_comparisons=[], errors=[],\n                  actual_CPython=True, actual_native_in_join=False, actual_Torch_in_join=False,\n                  tolerance_used=False, source_predictions_used_as_oracle=False,\n                  full_PyTorch_qualification=False, mean_application_qualified=False)\n    primary = None\n    try:\n        need((args.mode == \"validate\") == (args.call_form is not None),\n             \"one explicit public form for validation and both for final join\")\n        forms = [args.call_form] if args.mode == \"validate\" else [\"tensor\", \"functional\"]\n        for form in forms:\n            path = scope / (\"qualification-\" + form) / \"collection-report.json\"\n            try:\n                collection = verify_collection(base, driver, root, F, fixture, form, path)\n                report[\"collections\"].append(collection)\n                report[\"complete_comparisons\"].extend(\n                    dict(public_call_form=form, **row) for row in collection[\"complete_comparisons\"])\n            except BaseException as error:\n                report[\"errors\"].append(dict(public_call_form=form, path=str(path),\n                                             complete_error=error_record(error)))\n        need(len(report[\"collections\"]) == len(forms) and not report[\"errors\"],\n             \"every requested actual public form fully re-read\")\n        if args.mode == \"join\":\n            a, b = report[\"collections\"]\n            need(a[\"actual_source\"] == b[\"actual_source\"] and a[\"actual_image\"] == b[\"actual_image\"]\n                 and a[\"common_build_fixture\"] == b[\"common_build_fixture\"] == F[\"common_build_fixture\"],\n                 \"both bounded public forms use the same complete4012 source and common two-cold HIA build\")\n            need(a[\"complete_comparisons\"] == b[\"complete_comparisons\"],\n                 \"Tensor.mean and executed package.mean retain identical complete actual paired observations\")\n        count = len(forms)\n        need(len(report[\"complete_comparisons\"]) == 150 * count,\n             \"all finite exact public comparison rows remain retained\")\n        report.update(actual_native_Runtime_processes=2 * count,\n                      actual_Torch_reference_processes=count,\n                      actual_native_paired_cases=150 * count,\n                      actual_native_only_controls=48 * count,\n                      complete_original_empty_Owner_proofs=2 * count,\n                      status=(\"PASS_FINITE_PUBLIC_MEAN_BOTH_CALL_FORMS_300_STRICT_COMPARISONS\"\n                              if args.mode == \"join\" else \"PASS_FINITE_PUBLIC_MEAN_ONE_FORM_150_STRICT_COMPARISONS\"))\n    except BaseException as error:\n        primary = error\n        report[\"status\"] = \"FAIL_COMPLETE_ACTUAL_PUBLIC_MEAN_JOIN\"\n        report[\"complete_primary\"] = error_record(error)\n        raise\n    finally:\n        report[\"primary_present\"] = primary is not None\n        fact = base.write(args.output.absolute(), report)\n        raw, actual = base.whole(args.output.absolute())\n        need(actual == fact and driver.decode(raw) == report, \"whole complete public join including failures\")\n        driver.emit_complete_json(\"public-mean-complete-actual-join\", raw)\n\n\nif __name__ == \"__main__\":\n    main()\n"};
function deriveQualifier(before,H,prefix){
 const e=Function(HELPERS+";return makeEditor")()(before,H,"public qualifier");
 e.exact('PREFIX = "continuation/f64_mean_ad_v1/native-qualification-v1/"','PREFIX = "'+prefix+'"',"independent actual public fixture");
 e.exact('"F64 noAD mean candidate admission: "','"F64 public mean candidate admission: "',"explicit error label");
 e.exact('I["schema"] == "heptatorch.f64.mean-ad.native-fixture-input.v1"','I["schema"] == "heptatorch.f64.mean-ad.public-fixture-input.v1"',"explicit public fixture schema");
 const start=e.get().indexOf('    runtime_raw = inputs.bind(package / "tensors.py"');
 const end=e.get().indexOf('    spec_raw = inputs.bind(',start);
 e.exact(e.get().slice(start,end),
'    verifier = module(I["programs"]["package_verifier"], "f64_public_mean_complete_package_verifier")\n'+
'    runtime_component, original_runtime, runtime_raw = verifier.verify(I, bind)\n'+
'    need(inputs.bind(package / "tensors.py", I["programs"]["runtime_candidate"]) == runtime_raw,\n'+
'         "complete composed actual 4012 public runtime")\n'+
'    initializer = bind(I["programs"]["initializer"])\n'+
'    need(inputs.bind(package / "__init__.py", I["programs"]["initializer"]) == initializer,\n'+
'         "complete copied public initializer independently admitted before native Owner")\n',
"complete public runtime and initializer admission");
 e.exact('                 "only loading body differs in the candidate package")\n        else:',
'                 "complete public Tensor and Runtime composition in the candidate package")\n'+
'        elif rel == "heptatorch/__init__.py":\n'+
'            need(inputs.bind(target, I["programs"]["initializer"]) == initializer,\n'+
'                 "complete installed public initializer differs by its two exact export edits")\n'+
'        else:',"admit both physically changed original files");
 e.exact('    spec, B, source_admission = builder.admit_candidate(\n        I, fixture_raw, source, base_source, active_native, inputs)\n',
'    build_fixture_raw = bind(I["common_build_fixture"])\n'+
'    build_I = C.decode(build_fixture_raw)\n'+
'    need(build_I["schema"] == "heptatorch.f64.mean-ad.native-fixture-input.v1"\n'+
'         and build_I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"\n'+
'         and all(build_I[key] == I[key] for key in\n'+
'                 ("base_source", "base_native", "candidate_component", "source_construction",\n'+
'                  "runtime_base", "source_spec", "public_contract", "native_tools", "dependencies"))\n'+
'         and all(build_I["programs"][role] == I["programs"][role] for role in ("prepare", "build", "gate")),\n'+
'         "one exact common 4012 SOURCE and two-cold HIA build for both public forms")\n'+
'    spec, B, source_admission = builder.admit_candidate(\n'+
'        build_I, build_fixture_raw, source, base_source, active_native, inputs)\n',
"reuse actual unchanged direct HIA build fixture and source admission");
 e.exact('and report["fixture_input"] == C.identity(fixture_raw)','and report["fixture_input"] == C.identity(build_fixture_raw)',"common actual build input");
 e.exact('        Tensor_operations_unchanged=True, Runtime_loading_layer_derived=True,',
'        Tensor_operations_unchanged=False, Runtime_loading_layer_derived=True,\n'+
'        public_surface_exactly_composed=True, complete_public_initializer_admitted=True,\n'+
'        common_build_fixture=I["common_build_fixture"],',"honest explicit public composition proof");
 return e.result();
}
function deriveRuntime(I,B,H,qualifier){
 const old=B[I.runtime_base.blob_sha],direct=B[I.direct_runtime.blob_sha],D=JSON.parse(B[I.direct_component.blob_sha]),P=JSON.parse(B[I.public_component.blob_sha]);
 const edits=[];let current=old;
 function apply(x){const needle=x.before||x.anchor,at=current.indexOf(needle);if(!needle||at<0||current.indexOf(needle,at+1)>=0)throw Error("exact runtime "+x.role);
 const row={role:x.role,kind:x.before?"replace":"insert",offset_bytes:at,before:x.before,after:x.after};if(x.anchor)row.anchor=x.anchor;
 current=current.slice(0,at)+x.after+current.slice(at+x.before.length);edits.push(row);}
 apply({role:"complete direct 4012 Runtime._load",before:D.edit.before,after:D.edit.after});
 if(current!==direct)throw Error("complete direct predecessor");
 for(const edit of P.outputs[0].edits)apply(edit);
 let loader=D.edit.after;
 const prior=JSON.stringify({bytes:D.qualifier.bytes,sha256:D.qualifier.sha256}),next=JSON.stringify({bytes:qualifier.bytes,sha256:qualifier.sha256});
 if(loader.split(prior).length!==2)throw Error("one qualifier pin");
 loader=loader.replace(prior,next);
 const scope='and self._proof["Tensor_operations_unchanged"] is True';
 if(loader.split(scope).length!==2)throw Error("one scope proof");
 loader=loader.replace(scope,'and self._proof["Tensor_operations_unchanged"] is False\n              and self._proof["public_surface_exactly_composed"] is True');
 apply({role:"complete public-qualified 4012 Runtime._load",before:D.edit.after,after:loader});
 let inverse=current;for(const x of [...edits].reverse()){if(inverse.slice(x.offset_bytes,x.offset_bytes+x.after.length)!==x.after)throw Error("runtime inverse "+x.role);inverse=inverse.slice(0,x.offset_bytes)+x.before+inverse.slice(x.offset_bytes+x.after.length);}
 if(inverse!==old)throw Error("whole canonical runtime inverse");
 const runtimePin={path:I.prefix+"candidate-tensors.py",...H.identity(current)};
 const initBefore=B[I.initializer_before.blob_sha],initAfter=B[I.initializer.blob_sha],initEdits=P.outputs[1].edits;let ini=initBefore;
 for(const x of initEdits){if(ini.slice(x.offset_bytes,x.offset_bytes+x.before.length)!==x.before)throw Error("init full before");ini=ini.slice(0,x.offset_bytes)+x.after+ini.slice(x.offset_bytes+x.before.length);}
 if(ini!==initAfter)throw Error("whole initializer forward");
 for(const x of [...initEdits].reverse()){if(ini.slice(x.offset_bytes,x.offset_bytes+x.after.length)!==x.after)throw Error("init full after");ini=ini.slice(0,x.offset_bytes)+x.before+ini.slice(x.offset_bytes+x.after.length);}
 if(ini!==initBefore)throw Error("whole initializer inverse");
 const component={schema:"heptatorch.f64.mean-ad.complete-public-loading-component.v1",status:"SOURCE_ONLY_PENDING_ACTUAL_PUBLIC_PACKAGE_EXECUTION",qualifier,direct_runtime:I.direct_runtime,direct_component:I.direct_component,public_component:I.public_component,
 outputs:[{installed_relative:"heptatorch/tensors.py",before:I.runtime_base,after:runtimePin,edits,before_source:old,after_source:current},
 {installed_relative:"heptatorch/__init__.py",before:I.initializer_before,after:I.initializer,edits:initEdits,before_source:initBefore,after_source:initAfter}],
 exact_direct_loader_inverse:{before:D.edit.after,after:loader},original_Session_and_EventJournal_bodies_unchanged:true,
 public_source_constructor_unchanged:true,actual_CPython:false,actual_native:false,actual_Torch:false};
 return{runtime:current,runtime_pin:runtimePin,component:JSON.stringify(component,null,2)+"\n",whole_runtime_inverse:inverse,whole_initializer_inverse:ini,edits};
}
function deriveDriver(before,H,I,blocks){
 const e=Function(HELPERS+";return makeEditor")()(before,H,"public driver");
 e.exact("import hashlib\n","import hashlib\nimport importlib.util\n","actual file-location module import specs");
 e.exact('"""Actual F64 no-AD mean on the complete current candidate and fixed original reference boundary."""','"""Execute both real public mean call forms on the complete 4012 candidate and fixed original reference."""',"honest public driver purpose");
 e.exact('PREFIX="continuation/f64_mean_ad_v1/native-qualification-v1/"','PREFIX="'+I.prefix+'"',"independent public fixture root");
 e.exact('I["schema"]=="heptatorch.f64.mean-ad.native-fixture-input.v1"','I["schema"]=="heptatorch.f64.mean-ad.public-fixture-input.v1"',"public fixture schema");
 e.exact('type(I["paired_cases"]) is int and I["paired_cases"]==71','type(I["paired_cases"]) is int and I["paired_cases"]==75',"actual public paired population");
 e.exact('type(I["native_only_controls"]) is int and I["native_only_controls"]==14','type(I["native_only_controls"]) is int and I["native_only_controls"]==24',"actual public controls");
 e.exact('I["full_comparisons_planned"]==142','I["full_comparisons_planned"]==150',"one callform two cold comparisons");
 e.exact('"fixed71 paired,14 native controls,142 exact comparisons and one original empty Owner per cold"','"fixed75 paired,24 native controls,150 exact comparisons and one original empty Owner per cold"',"explicit bounded one callform population");
 e.exact('    for role in ("suite","api_extension","native_adapter"):\n',
'    need(I["call_forms"]==["tensor","functional"] and I["complete_public_comparisons_planned"]==300\n'+
'         and I["complete_public_native_controls_planned"]==96\n'+
'         and I["complete_public_empty_Owner_proofs_planned"]==4,\n'+
'         "two independently bounded public forms share one complete4012 build")\n'+
'    for role in ("suite","api_extension","native_adapter","public_suite","public_api_extension",\n'+
'                 "bind_public_package","initializer","package_verifier","source_interfaces"):\n',
"all actual public source roles explicitly joined");
 e.func("verify_component",blocks.verify_component);
 e.exact('        planned[relative]=(raw,fact,pin)\n',
'        elif relative=="heptatorch/__init__.py":\n'+
'            need(identity(raw)=={k:I["public_binding"]["initializer_before"][k]\n'+
'                                  for k in ("bytes","sha256","blob_sha")},\n'+
'                 "complete original initializer is the exact public export predecessor")\n'+
'            raw=fixed(root,I["programs"]["initializer"])[1]\n'+
'        planned[relative]=(raw,fact,pin)\n',"stage actual initializer alongside composed tensors");
 e.exact('        need(changed==(relative=="heptatorch/tensors.py"),\n             "only complete Runtime loading differs among staged original files")',
'        need(changed==(relative in ("heptatorch/tensors.py","heptatorch/__init__.py")),\n'+
'             "exactly the complete runtime and initializer public composition changes")',
"two explicit modified original physical files");
 e.exact('    fixture_raw=(root/PREFIX/"fixture-input.json").read_bytes()\n    fixture_pin=dict(path=PREFIX+"fixture-input.json",**identity(fixture_raw))\n    fixed(root,fixture_pin)\n    need(decode(fixture_raw)==I\n',
'    fixture_raw=(root/PREFIX/"fixture-input.json").read_bytes()\n'+
'    fixture_pin=dict(path=PREFIX+"fixture-input.json",**identity(fixture_raw))\n'+
'    fixed(root,fixture_pin)\n'+
'    build_fixture_raw=fixed(root,I["common_build_fixture"])[1]\n'+
'    build_fixture_pin={k:I["common_build_fixture"][k] for k in ("bytes","sha256")}\n'+
'    need(decode(fixture_raw)==I\n',"bind one immutable actual common build fixture");
 e.exact('and built["fixture_input"]=={k:fixture_pin[k] for k in ("bytes","sha256")}','and built["fixture_input"]==build_fixture_pin',"public copy admits same-execution common HIA build");
 e.exact('    need(len(rows)==26 and sum(r["changed"] for r in rows)==1,\n         "whole isolated package census and one changed original loading body")',
'    need(len(rows)==26 and sum(r["changed"] for r in rows)==2,\n'+
'         "whole isolated package census and exactly two changed original public files")',"exact two public file census");
 e.exact('        canonical_installation_modified=False,original_Tensor_operations_changed=False,\n        candidate_Runtime_methods_changed=["_load"],candidate_Tensor_methods_changed=[],',
'        canonical_installation_modified=False,original_Tensor_operations_changed=True,\n'+
'        candidate_Runtime_methods_changed=["_load","_sum","_mean","_mean_dimensions","_mean_f64_global_locked"],\n'+
'        candidate_Tensor_methods_changed=["sum","mean"],\n'+
'        candidate_initializer=I["programs"]["initializer"],\n'+
'        common_build_fixture=I["common_build_fixture"],',"explicit complete public operation scope");
 e.exact('def load_candidate(base,env,root,I,manifest_path,wanted_sha256):',
'def load_candidate(base,env,root,I,manifest_path,wanted_sha256,registered):',"retain cleanup namespace even on import failure");
 e.exact('         and M["original_Tensor_operations_changed"] is False\n         and M["candidate_Runtime_methods_changed"]==["_load"]\n         and M["candidate_Tensor_methods_changed"]==[]',
'         and M["original_Tensor_operations_changed"] is True\n'+
'         and M["candidate_Runtime_methods_changed"]==["_load","_sum","_mean","_mean_dimensions","_mean_f64_global_locked"]\n'+
'         and M["candidate_Tensor_methods_changed"]==["sum","mean"]\n'+
'         and M["candidate_initializer"]==I["programs"]["initializer"]\n'+
'         and M["common_build_fixture"]==I["common_build_fixture"]',"verify honest public method and init scope");
 e.exact('         and sum(r["changed"] for r in M["complete_files"])==1,\n         "complete unique26-file inventory and single loading-body change")',
'         and sum(r["changed"] for r in M["complete_files"])==2,\n'+
'         "complete unique26-file inventory and both public file changes")',"verify both modified file inventory");
 e.exact('and (not row["changed"] or row["relative"]=="heptatorch/tensors.py"),',
'and row["changed"]==(row["relative"] in ("heptatorch/tensors.py","heptatorch/__init__.py")),',"no hidden public staging changes");
 const start=e.get().indexOf('    values_path=original/"heptatorch/values.py"\n',e.get().indexOf('def load_candidate('));
 const end=e.get().indexOf('\nclass ProgressAPI:',start);
 e.exact(e.get().slice(start,end),
'    need(base.whole(copied/"heptatorch/__init__.py")[0]==fixed(root,I["programs"]["initializer"])[1]\n'+
'         and M["actual_values_module_path"]==str(original/"heptatorch/values.py"),\n'+
'         "whole actual public initializer and original values path")\n'+
'    tensors=import_candidate_modules(base,I,copied,original,after,registered)\n'+
'    return tensors,registered,M,fact\n\n'+blocks.import_candidate_modules+'\n'+blocks.execute_public_package+'\n',
"complete actual package import with exception-safe cleanup ownership");
 e.exact('def validate_suite(value,plan,native,I):','def validate_original_suite(value,plan,native,I):',"preserve complete original71/14 validator as distinct function");
 e.exact('def initialize_observer(root,I):',blocks.public_suite_modules+'\n\ndef initialize_observer(root,I):',"actual public modules and complete public validation");
 e.all('heptatorch.f64.mean-ad.actual-source-preflight.v1','heptatorch.f64.mean-ad.actual-public-source-preflight.v1',2,"explicit public SOURCE reports");
 e.all('PASS_COMPLETE_F64_MEAN_AD_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY','PASS_COMPLETE_PUBLIC_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY',2,"explicit public source-only terminal");
 e.exact('        report["complete_original_inputs_after"]=env["inputs"].finish()\n        report["status"]="PASS_COMPLETE_PUBLIC_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"',
'        public_suite,public_extension,public_plan,binder=public_suite_modules(root,I)\n'+
'        interfaces=module(root,I["programs"]["source_interfaces"],"public_mean_source_interfaces")\n'+
'        report["complete_public_source_interfaces"]=interfaces.run(\n'+
'            base,root,I,out/"public-source-interfaces",import_candidate_modules,\n'+
'            remove_candidate_modules,binder,public_extension,verify_component,execute_public_package)\n'+
'        need(report["complete_public_source_interfaces"]["status"]=="PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES",\n'+
'             "actual full copied public initializer and import cleanup controls")\n'+
'        report["complete_original_inputs_after"]=env["inputs"].finish()\n'+
'        report["status"]="PASS_COMPLETE_PUBLIC_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"',
"meaningful actual CPython initializer and import interface execution");
 e.all('heptatorch.f64.mean-ad.actual-child.v1','heptatorch.f64.mean-ad.actual-public-child.v1',2,"explicit public child schema");
 e.all('Tensor_operations_unchanged=True','Tensor_operations_unchanged=False',2,"explicit public operation derivation flags");
 e.exact('and value["Tensor_operations_unchanged"] is True','and value["Tensor_operations_unchanged"] is False',"actual public child flag validation");
 e.exact('        fixture=pin,backend=args.backend,side=None if reference else args.side,',
'        fixture=pin,backend=args.backend,side=None if reference else args.side,\n'+
'        public_call_form=args.call_form,public_plan=I["public_plan"],\n'+
'        public_suite=I["programs"]["public_suite"],',"complete public child identity binding");
 e.exact('        suite,extension,plan=mean_suite_modules(root,I)\n        if reference:',
'        suite,extension,plan=mean_suite_modules(root,I)\n'+
'        public_suite,public_extension,public_plan,binder=public_suite_modules(root,I)\n'+
'        if reference:',"child loads both unchanged AD and explicit public interfaces");
 e.exact('            api=extension.torch_api_class(TorchAPI)(base,out,torch)',
'            api=public_extension.torch_api_class(TorchAPI,call_form=args.call_form)(base,out,torch)',"actual Tensor.mean or torch.mean reference call form");
 e.exact('            tensors,registered,copied,copy_fact=load_candidate(base,env,root,I,\n                args.candidate_manifest.absolute(),args.candidate_sha256)',
'            registered={}\n'+
'            tensors,registered,copied,copy_fact=load_candidate(base,env,root,I,\n'+
'                args.candidate_manifest.absolute(),args.candidate_sha256,registered)\n'+
'            public_binding={}\n'+
'            report["complete_public_binding"]=public_binding\n'+
'            package=execute_public_package(base,root,I,tensors,registered,binder,public_binding)',
"execute full admitted initializer before constructing actual Runtime");
 e.exact('                api=extension.native_api_class(native_adapter.NativeAPI)(\n                    base,out/"native-adapter",runtime,observer)',
'                api=public_extension.native_api_class(native_adapter.NativeAPI,package,\n'+
'                    call_form=args.call_form)(base,out/"native-adapter",runtime,observer)',"real public Tensor or executed package functional native call form");
 e.all('returned=suite.run_suite(api,plan)','returned=public_suite.run_suite(api,public_plan,suite,plan)',2,"complete actual public and original suite execution");
 e.exact('        validate_suite(returned,plan,not reference,I)',
'        validate_suite(returned,plan,not reference,I,public_plan,args.call_form)',"complete public child report validation");
 const cleanup='            def remove_isolated_modules():\n                need(all(sys.modules.get(name) is obj for name,obj in registered.items()),\n                     "isolated candidate module objects remain unchanged")\n                for name in reversed(tuple(registered)):\n                    del sys.modules[name]\n                report["isolated_candidate_modules_removed"]=True\n';
 e.exact(cleanup,
'            def remove_isolated_modules():\n'+
'                report["complete_removed_candidate_modules"]=remove_candidate_modules(registered)\n'+
'                report["isolated_candidate_modules_removed"]=True\n',"remove every actual initializer submodule including failure imports");
 e.exact('        actual_Torch=reference,actual_native=not reference,paired_cases=71,\n        native_only_controls=0 if reference else 14,',
'        actual_Torch=reference,actual_native=not reference,paired_cases=75,\n'+
'        native_only_controls=0 if reference else 24,public_call_form=args.call_form,',"accurate public child summary");
 e.exact('schema="heptatorch.f64.mean-ad.actual-collection.v1"','schema="heptatorch.f64.mean-ad.actual-public-collection.v1"',"independent public collection schema");
 e.exact('        fixture=pin,candidate=I["candidate"],component=I["component"],',
'        fixture=pin,candidate=I["candidate"],component=I["component"],\n'+
'        public_call_form=args.call_form,public_plan=I["public_plan"],\n'+
'        public_suite=I["programs"]["public_suite"],common_build_fixture=I["common_build_fixture"],',"actual public collector source and build identity");
 e.exact('        suite,extension,plan=mean_suite_modules(root,I)\n        J=adapter.module',
'        suite,extension,plan=mean_suite_modules(root,I)\n'+
'        public_suite,public_extension,public_plan,binder=public_suite_modules(root,I)\n'+
'        J=adapter.module',"collect both exact suite modules and fixed plans");
 e.exact('                  "--fixture-sha256",args.fixture_sha256,"--backend",backend,"--output",str(child_out)]',
'                  "--fixture-sha256",args.fixture_sha256,"--backend",backend,\n'+
'                  "--call-form",args.call_form,"--output",str(child_out)]',"one explicit public form in each original600-second child argv");
 e.exact('and value["fixture"]==pin and value["backend"]==backend and value["side"]==side',
'and value["fixture"]==pin and value["backend"]==backend and value["side"]==side\n'+
'                     and value["public_call_form"]==args.call_form\n'+
'                     and value["public_plan"]==I["public_plan"]\n'+
'                     and value["public_suite"]==I["programs"]["public_suite"]',"whole same-form public child binding");
 e.exact('                validate_suite(suite_value,plan,backend=="native",I)',
'                validate_suite(suite_value,plan,backend=="native",I,public_plan,args.call_form)\n'+
'                original_suite_value=suite_value["complete_original_AD_suite_report"]',"independently validate actual public and unchanged original reports");
 e.exact('report["complete_actual_reference_environment"]=suite_value["runtime_environment"]',
'report["complete_actual_reference_environment"]=original_suite_value["runtime_environment"]',"actual reference environment from complete original report");
 e.exact('                    readback=value["complete_original_native_readback"]',
'                    public_binding=value["complete_public_binding"]\n'+
'                    need(public_binding["status"]=="PASS_COMPLETE_PUBLIC_PACKAGE_INITIALIZER"\n'+
'                         and public_binding["complete_initializer_executed"] is True\n'+
'                         and public_binding["Runtime_load_replaced"] is False\n'+
'                         and public_binding["manual_export_alias_assigned"] is False\n'+
'                         and public_binding["caller_cleanup_namespace_extended"] is True\n'+
'                         and public_binding["errors"]==[] and public_binding["namespace_cleanup_errors"]==[]\n'+
'                         and public_binding["complete_initializer"]["identity"]==\n'+
'                             {k:I["programs"]["initializer"][k] for k in ("bytes","sha256","blob_sha")}\n'+
'                         and set(value["complete_removed_candidate_modules"])==\n'+
'                             set(public_binding["complete_import_namespace_names"])\n'+
'                         and public_binding["original_absolute_imports_executed"] is True\n'+
'                         and public_binding["sys_path_restored"] is True,\n'+
'                         "complete actual initializer execution and all imported module cleanup")\n'+
'                    readback=value["complete_original_native_readback"]',"whole actual public initializer binding and cleanup receipts");
 e.all('suite_value["empty_after_all_cases"]','original_suite_value["empty_after_all_cases"]',3,"original empty Owner proof retained under original report");
 e.exact('                    checkpoints += [item["complete_original_checkpoint"] for item in suite_value["checkpoints"]]',
'                    checkpoints += [item["complete_original_checkpoint"] for item in suite_value["checkpoints"]]\n'+
'                    checkpoints += [item["complete_original_checkpoint"] for item in original_suite_value["checkpoints"]]',"public checkpoints precede unchanged original suite checkpoints");
 e.exact('compared=suite.compare_paired(actual_returns["native-"+side],actual_returns["torch"],plan)',
'compared=public_suite.compare_paired(actual_returns["native-"+side],actual_returns["torch"],public_plan,plan,suite)',"both actual public reports through unchanged71 comparator plus four actual F32 rows");
 e.exact('compared["schema"]=="heptatorch.f64.mean-ad.strict-paired-comparison.v1"',
'compared["schema"]=="heptatorch.f64.mean-ad.public-entry-comparison.v1"\n'+
'                     and compared["public_call_form"]==args.call_form\n'+
'                     and compared["original_71_case_comparator_unchanged"] is True',"public exact comparator and explicit form");
 e.all('PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES','PASS_COMPLETE_EXACT_PUBLIC_MEAN_CASES',2,"actual public strict comparison PASS");
 e.exact('FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES','FAIL_COMPLETE_EXACT_PUBLIC_MEAN_CASES',"actual public strict comparison FAIL retained");
 e.exact('and compared["finite_infinity_signed_zero_original_bits_compared"] is True\n                     and compared["NaN_class_only_in_comparison_original_payloads_retained_in_reports"] is True',
'and compared["complete_original_AD_comparison"]["finite_infinity_signed_zero_original_bits_compared"] is True\n'+
'                     and compared["complete_original_AD_comparison"]["NaN_class_only_in_comparison_original_payloads_retained_in_reports"] is True\n'+
'                     and compared["NaN_class_only_original_payloads_retained"] is True',"unchanged original strict bits and original NaN payload predicates");
 e.exact('need(len(rows)==71 and [r["name"] for r in rows]==plan["expected_case_names"]\n                     and [r["ordinal"] for r in rows]==list(range(71))',
'need(len(rows)==75 and [r["name"] for r in rows]==\n'+
'                         [r["name"] for r in public_plan["public_paired"]]+plan["expected_case_names"]\n'+
'                     and [r["ordinal"] for r in rows]==list(range(75))',"all75 actual rows in exact public then original order");
 e.exact('"all71 original full comparisons in exact fixed order"','"all75 complete public and original comparisons in exact fixed order"',"public strict census label");
 e.exact('                for index,compared_row in enumerate(rows):\n                    need(compared_row["complete_native"]==actual_returns["native-"+side]["paired"][index]\n                         and compared_row["complete_Torch"]==actual_returns["torch"]["paired"][index]',
'                native_report=actual_returns["native-"+side]\n'+
'                torch_report=actual_returns["torch"]\n'+
'                native_rows=native_report["public_paired"]+native_report["complete_original_AD_suite_report"]["paired"]\n'+
'                torch_rows=torch_report["public_paired"]+torch_report["complete_original_AD_suite_report"]["paired"]\n'+
'                for index,compared_row in enumerate(rows):\n'+
'                    need(compared_row["complete_native"]==native_rows[index]\n'+
'                         and compared_row["complete_Torch"]==torch_rows[index]',"each comparison binds actual complete original or public row");
 e.exact('report["actual_native_paired_cases"]=142','report["actual_native_paired_cases"]=150',"per-form actual paired count");
 e.exact('report["actual_native_only_controls"]=28','report["actual_native_only_controls"]=48',"per-form actual native refusal count");
 e.exact('            actual_returns["native-a"]["paired"]==actual_returns["native-b"]["paired"])',
'            actual_returns["native-a"]["public_paired"]==actual_returns["native-b"]["public_paired"]\n'+
'            and actual_returns["native-a"]["complete_original_AD_suite_report"]["paired"]==\n'+
'                actual_returns["native-b"]["complete_original_AD_suite_report"]["paired"])',"both complete public and original cold paired populations agree");
 e.exact('and len(report["complete_comparisons"])==142','and len(report["complete_comparisons"])==150',"all two-cold public comparisons retained");
 e.exact('"both complete current fixed71 comparisons were persisted"','"both complete current fixed75 public comparisons were persisted"',"accurate complete public persistence label");
 e.exact('PASS_ISOLATED_F64_MEAN_AD_COMPLETE71X2_STRICT_COMPARISON','PASS_ISOLATED_PUBLIC_MEAN_COMPLETE75X2_STRICT_COMPARISON',"finite public actual terminal");
 e.exact('FAIL_ISOLATED_F64_MEAN_AD_ACTUAL_QUALIFICATION','FAIL_ISOLATED_PUBLIC_MEAN_ACTUAL_QUALIFICATION',"explicit public failure terminal");
 e.exact('        actual_native_only_controls=28,','        actual_native_only_controls=48,public_call_form=args.call_form,',"accurate per-form summary controls");
 e.exact('        command.add_argument("--output",type=Path,required=True)\n',
'        command.add_argument("--output",type=Path,required=True)\n'+
'        if mode in ("child","collect"):\n'+
'            command.add_argument("--call-form",choices=("tensor","functional"),required=True)\n',"one explicit public call form per bounded collector");
 return e.result();
}
function deriveFixture(I,B,H,programs){
 const before=B[I.before.fixture.blob_sha],F=JSON.parse(before),edits=[];
 const clone=x=>JSON.parse(JSON.stringify(x));
 function set(path,value){const fs=path.split("."),key=fs.pop();let o=F;for(const f of fs)o=o[f];const exists=Object.prototype.hasOwnProperty.call(o,key);
 edits.push({path,before_exists:exists,before:exists?clone(o[key]):null,after:clone(value)});o[key]=clone(value);}
 set("schema","heptatorch.f64.mean-ad.public-fixture-input.v1");
 set("programs.driver",programs.driver);set("programs.qualifier",programs.qualifier);set("programs.runtime_candidate",programs.runtime);
 set("programs.package_verifier",programs.verifier);set("programs.source_interfaces",programs.interfaces);
 set("programs.initializer",I.public.initializer);set("programs.bind_public_package",I.public.binder);set("programs.public_api_extension",I.public.extension);set("programs.public_suite",I.public.suite);
 set("candidate",programs.runtime);set("component",programs.component);set("runtime_loading_component",programs.component);
 set("public_plan",I.public.plan);set("common_build_fixture",I.before.fixture);
 set("public_binding",{direct_runtime:I.before.runtime,direct_component:I.before.component,public_component:I.public.component,initializer_before:I.public.initializer_before});
 set("call_forms",["tensor","functional"]);set("paired_cases",75);set("native_only_controls",24);set("full_comparisons_planned",150);set("actual_native_only_controls_planned",48);
 set("complete_public_comparisons_planned",300);set("complete_public_native_controls_planned",96);set("complete_public_empty_Owner_proofs_planned",4);
 set("candidate_Tensor_methods_changed",["sum","mean"]);set("candidate_Runtime_methods_changed",["_load","_sum","_mean","_mean_dimensions","_mean_f64_global_locked"]);
 set("candidate_original_Tensor_operation_bodies_unchanged",false);
 set("scope.original71_AD_suite_and_comparator_unchanged",true);set("scope.original_nn_and_optimizer_source_files_unchanged",true);
 set("scope.complete_public_initializer_executed_by_actual_children",true);set("scope.actual_public_import_namespace","heptatorch");
 set("scope.original_absolute_optimizer_bridge_import","heptatorch_optimizer");set("scope.two_independent_bounded_collectors",true);
 set("scope.one_common4012_HIA_source_and_build",true);
 const files=new Map(F.files.map(p=>[p.path,p]));
 const additions=[programs.verifier,programs.qualifier,programs.runtime,programs.component,programs.driver,programs.interfaces,
   F.common_build_fixture,F.public_plan,F.public_binding.public_component,...Object.values(F.programs),I.public.runtime];
 for(const p of additions){const prior=files.get(p.path);if(prior&&JSON.stringify(prior)!==JSON.stringify(p))throw Error("fixture source path identity conflict "+p.path);files.set(p.path,p);}
 set("files",[...files.values()].sort((a,b)=>a.path.localeCompare(b.path)));
 const restored=clone(F);for(const x of [...edits].reverse()){let o=restored;const p=x.path.split("."),k=p.pop();for(const s of p)o=o[s];
 if(JSON.stringify(o[k])!==JSON.stringify(x.after))throw Error("fixture exact field inverse");if(x.before_exists)o[k]=clone(x.before);else delete o[k];}
 if(JSON.stringify(restored,null,2)+"\n"!==before)throw Error("whole fixture inverse");
 const raw=JSON.stringify(F,null,2)+"\n",pin={path:I.prefix+"fixture-input.json",...H.identity(raw)};
 const priorOuter=B[I.before.outer.blob_sha],outer=JSON.parse(priorOuter);
 outer.collectors=[{key:"f64_public_mean",driver:F.programs.driver,fixture:pin,fixture_argument:"--fixture-sha256",fixture_path_argument:null}];
 outer.claim_boundary.scope="Each invocation supervises one actual public call form and its original three child deadlines; the workflow invokes tensor and functional collectors independently.";
 const outerRaw=JSON.stringify(outer,null,2)+"\n",outerPin={path:I.prefix+"collector-supervision-input.json",...H.identity(outerRaw)};
 return{fixture:F,fixture_pin:pin,fixture_raw:raw,supervision:outer,supervision_pin:outerPin,supervision_raw:outerRaw,
 derivation:{before:I.before.fixture,complete_before:before,complete_after:raw,complete_inverse:before,edits},
 supervision_derivation:{before:I.before.outer,after:outerPin,complete_before:priorOuter,complete_after:outerRaw,
 complete_inverse:priorOuter,edits:[
 {path:"collectors",before:JSON.parse(priorOuter).collectors,after:outer.collectors},
 {path:"claim_boundary.scope",before:JSON.parse(priorOuter).claim_boundary.scope,after:outer.claim_boundary.scope}]}};
}
function deriveWorkflow(I,before,H){
 const e=Function(HELPERS+";return makeEditor")()(before,H,"public workflow");
 const steps=s=>{const a=[...s.matchAll(/^      - name: ([^\n]+)\n/gm)];return a.map((m,i)=>({name:m[1],text:s.slice(m.index,i+1<a.length?a[i+1].index:s.length),at:m.index}));};
 const originalSteps=steps(before);if(originalSteps.length!==49)throw Error("original49steps");
 function step(index,next,role){const s=steps(e.get())[index];e.exact(s.text,next(s.text),role);}
 function one(s,a,b,label){if(a===b||s.split(a).length!==2)throw Error("one workflow step "+label);return s.replace(a,b);}
 const oldPaths=[...before.slice(before.indexOf("    paths:\n"),before.indexOf("\npermissions:")).matchAll(/^      - ([^\n]+)$/gm)].map(m=>m[1]);
 const oldRuntime=new Set(I.old_fixture_body.files.map(p=>p.path));
 const extras=oldPaths.filter(p=>p!==I.before.path&&p!==I.old_fixture.path&&!oldRuntime.has(p));
 const paths=[...new Set([I.after_path,...I.fixture_body.files.map(p=>p.path),I.fixture.path,I.outer_program.path,I.outer_input.path,I.join.path,...extras])];
 paths.sort((a,b)=>a===I.after_path?-1:b===I.after_path?1:a.localeCompare(b));
 const oldTrigger=before.slice(before.indexOf("    paths:\n"),before.indexOf("\npermissions:"));
 e.exact(oldTrigger,"    paths:\n"+paths.map(p=>"      - "+p+"\n").join(""),"complete public actual input trigger population");
 e.exact("name: F64 global mean gradient native\n","name: Public Tensor and package F64 mean gradient native\n","actual public workflow title");
 const nameCount=e.get().split("hia-f64-mean-ad-").length-1;
 e.all("hia-f64-mean-ad-","hia-f64-public-mean-ad-",nameCount,"independent public scope concurrency and complete archives");
 step(6,s=>{
   s=one(s,I.old_driver.sha256,I.driver.sha256,"source driver pin");
   s=s.split(I.old_driver.path).join(I.driver.path);
   s=s.split(I.old_fixture.sha256).join(I.fixture.sha256);
   s=s.split(I.old_fixture.path).join(I.fixture.path);
   const oldTuple={...I.old_fixture,path:I.fixture.path,sha256:I.fixture.sha256};
   s=one(s,JSON.stringify(oldTuple),JSON.stringify(I.fixture),"whole source fixture identity");
   const oldOuter=[I.outer_program,I.old_outer_input];
   s=one(s,JSON.stringify(oldOuter),JSON.stringify([I.outer_program,I.outer_input,I.join]),"actual complete supervisor and join sources");
   s=one(s,'==161\n','=='+(I.fixture_body.files.length+4)+'\n',"whole actual source population");
   s=one(s,"Compile all candidate inputs and execute13 original Prepared controls plus32 original boundary controls",
       "Compile all public inputs and execute complete initializer controls plus13 original Prepared and32 boundary controls","public source title");
   return s;
 },"complete same-execution public source preflight");
 const sourceStep=steps(e.get())[6];
 if(!sourceStep.text.includes(I.fixture.blob_sha)||!sourceStep.text.includes(I.driver.sha256))throw Error("complete source joins");
 const base=steps(e.get())[45].text;
 function collector(form){
   const oldTitle="Execute all71 F64 mean AD cases and14 controls per cold and require all142 strict comparisons";
   let s=one(base,oldTitle,"Execute public "+form+" mean with75 paired cases and24 controls per cold",form+" title");
   s=one(s,"id: f64_mean_actual","id: f64_public_mean_"+form,form+" id");
   s=s.split(I.old_driver.path).join(I.driver.path).split(I.old_driver.sha256).join(I.driver.sha256);
   s=s.split(I.old_fixture.path).join(I.fixture.path).split(I.old_fixture.sha256).join(I.fixture.sha256);
   s=s.split(I.old_outer_input.path).join(I.outer_input.path).split(I.old_outer_input.sha256).join(I.outer_input.sha256);
   s=s.split('$F64_MEAN_SCOPE/collector-supervision').join('$F64_MEAN_SCOPE/supervision-'+form);
   s=s.split('$F64_MEAN_SCOPE/qualification').join('$F64_MEAN_SCOPE/qualification-'+form);
   s=one(s,'/driver.py collect \\\n','/driver.py collect --call-form '+form+' \\\n',form+" actual callform");
   s=one(s,"          PINS\n","          "+I.join.sha256+"  "+I.join.path+"\n          PINS\n",form+" complete postvalidator pin");
   const at=s.indexOf("          timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B - \\\n");
   const end=s.indexOf("          collector_post_exit=$?\n",at);
   if(at<0||end<at)throw Error("whole original postvalidation block");
   const replacement="          timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B "+I.join.path+" validate \\\n"+
     "            --repository \"$GITHUB_WORKSPACE/.frontend\" \\\n"+
     "            --fixture \"$GITHUB_WORKSPACE/.frontend/"+I.fixture.path+"\" \\\n"+
     "            --fixture-sha256 "+I.fixture.sha256+" \\\n"+
     "            --scope \"$F64_MEAN_SCOPE\" --call-form "+form+" \\\n"+
     "            --output \"$F64_MEAN_SCOPE/supervision-"+form+"/complete-public-post-validation.json\" \\\n"+
     "            >\"$F64_MEAN_SCOPE/supervision-"+form+"/post-validation.stdout\" \\\n"+
     "            2>\"$F64_MEAN_SCOPE/supervision-"+form+"/post-validation.stderr\"\n";
   s=one(s,s.slice(at,end),replacement,form+" full actual public postvalidation");
   s=one(s,'"original_validation_body_unchanged":true','"original71_comparator_unchanged":true,"public_actual_population":75',form+" honest postvalidation scope");
   return s;
 }
 const tensor=collector("tensor"),functional=collector("functional");
 const join="      - name: Independently re-read both actual public forms and all300 strict comparisons\n"+
"        id: f64_public_mean_join\n"+
"        timeout-minutes: 10\n"+
"        if: $"+ "{{ always() && !cancelled() && steps.f64_mean_source.outcome == 'success' && steps.f64_mean_build.outcome == 'success' && steps.dtype_qualification.outcome == 'success' }}\n"+
"        working-directory: .frontend\n"+
"        shell: bash\n"+
"        run: |\n"+
"          set -euo pipefail\n"+
"          sha256sum --check <<'PINS'\n"+
"          "+I.join.sha256+"  "+I.join.path+"\n"+
"          "+I.fixture.sha256+"  "+I.fixture.path+"\n"+
"          "+I.driver.sha256+"  "+I.driver.path+"\n"+
"          PINS\n"+
"          timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B "+I.join.path+" join \\\n"+
"            --repository \"$GITHUB_WORKSPACE/.frontend\" \\\n"+
"            --fixture \"$GITHUB_WORKSPACE/.frontend/"+I.fixture.path+"\" \\\n"+
"            --fixture-sha256 "+I.fixture.sha256+" \\\n"+
"            --scope \"$F64_MEAN_SCOPE\" \\\n"+
"            --output \"$F64_MEAN_SCOPE/complete-public-mean-join.json\" \\\n"+
"            2>&1 | tee \"$F64_MEAN_SCOPE/complete-public-mean-join.console\"\n\n";
 e.exact(base,tensor+"\n"+functional+"\n"+join,"two independent bounded three-child collectors and complete same-build join");
 step(48,s=>{
   s=s.split(I.old_fixture.path).join(I.fixture.path).split(I.old_fixture.sha256).join(I.fixture.sha256);
   s=one(s,'assert len(interface_fixture_raw) == '+I.old_fixture.bytes+' and','assert len(interface_fixture_raw) == '+I.fixture.bytes+' and',"actual archive fixture length");
   s=s.split(I.old_outer_input.path).join(I.outer_input.path);
   const anchor='dict(path="'+I.outer_input.path+'")]';
   s=one(s,anchor,'dict(path="'+I.outer_input.path+'"),dict(path="'+I.join.path+'")]',"complete final join source in archive");
   s=one(s,"all142 comparisons,28 controls,two empty Owner proofs","all300 public comparisons,96 controls,four empty Owner proofs,both independent bounded collectors","actual complete public evidence scope");
   return s;
 },"whole original PAX machinery with complete actual public sources and outputs");
 step(50,s=>one(s,"name: f64-mean-noad-actual-","name: f64-public-mean-ad-actual-","explicit public artifact name"),"explicit actual public artifact label");
 const after=e.get(),finalSteps=steps(after);if(finalSteps.length!==51)throw Error("51 finalsteps");
 for(const at of [45,46]){
   const s=finalSteps[at].text;
   if(!s.includes("timeout-minutes: 75")||(s.match(/\/driver\.py collect /g)||[]).length!==1||!s.includes("--call-form "+(at===45?"tensor":"functional")))throw Error("exact independent bounded collector "+at);
 }
 for(const index of [...Array(45).keys()].filter(n=>n!==6))if(finalSteps[index].text!==originalSteps[index].text)throw Error("unchanged original preparation step "+index);
 if(finalSteps[49].text!==originalSteps[47].text)throw Error("original failure upload47 unchanged");
 const result=e.result();
 return{...result,step_count:51,source_file_count:I.fixture_body.files.length+4,
   unchanged_original_preparation_steps:44,independent_collectors:2,per_collector_child_deadlines:[600,600,600],
   per_collector_outer_limits:{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60},
   per_collector_step_minutes:75,join_step_minutes:10,
   original_direct71_workflow_modified:false,actual_CPython:false,actual_native:false,actual_Torch:false};
}
async function derivePublicMeanPipeline(I,read,H){
 const checks=[],need=(ok,label)=>{checks.push({label,status:ok?"PASS":"FAIL"});if(!ok)throw Error(label);},
  ident=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),
  same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),B={},pins=[];
 need(I.schema==="heptatorch.f64.mean-ad.public-pipeline-construction-input.v1","fixed public construction schema");
 for(const p of [...Object.values(I.before),...Object.values(I.public),I.outer_program]){
  const raw=await read(p);need(typeof raw==="string"&&same(H.identity(raw),ident(p)),"whole three-identity source "+p.path);
  need(H.utf8(raw).length===raw.length,"literal ASCII source offsets "+p.path);B[p.blob_sha]=raw;pins.push(p);
 }
 const F0=JSON.parse(B[I.before.fixture.blob_sha]),P=JSON.parse(B[I.public.plan.blob_sha]);
 need(F0.files.length===158&&F0.paired_cases===71&&F0.native_only_controls===14,"complete direct71/14 predecessor");
 need(P.programs.public_suite.blob_sha===I.public.suite.blob_sha&&B[I.public.suite.blob_sha].includes("S.need(left == right,"),"complete four-field public Owner refusal source");
 need(same(P.call_forms,["tensor","functional"])&&P.invocation.total_paired===75&&P.invocation.total_native_only===24,"both fixed public forms and finite75/24 scope");
 const qualifier=deriveQualifier(B[I.before.qualifier.blob_sha],H,I.prefix);
 const qualifierPin={path:I.prefix+"candidate_admission.py",...qualifier.after};
 const runtimeInput={prefix:I.prefix,runtime_base:I.before.runtime_base,direct_runtime:I.before.runtime,direct_component:I.before.component,
  public_component:I.public.component,initializer_before:I.public.initializer_before,initializer:I.public.initializer};
 const runtime=deriveRuntime(runtimeInput,B,H,qualifierPin);
 const driver=deriveDriver(B[I.before.driver.blob_sha],H,runtimeInput,PUBLIC_BLOCKS);
 const programs={verifier:{path:I.prefix+"package_verifier.py",...H.identity(AUTHORED.verifier)},qualifier:qualifierPin,runtime:runtime.runtime_pin,
 component:{path:I.prefix+"runtime-loading-component.json",...H.identity(runtime.component)},
 driver:{path:I.prefix+"driver.py",...driver.after},interfaces:{path:I.prefix+"run_source_interfaces.py",...H.identity(AUTHORED.interfaces)},
 join:{path:I.prefix+"join_public_results.py",...H.identity(AUTHORED.join)}};
 function definition(s,name,kind="def"){
  const re=new RegExp("^"+kind+" "+name+"\\b","m"),m=re.exec(s);need(!!m,"complete "+kind+" boundary "+name);
  const tail=s.slice(m.index+1),next=/^(?:def |class |if __name__)/m.exec(tail);
  return s.slice(m.index,next?m.index+1+next.index:s.length).replace(/\n+$/,"\n");
 }
 for(const name of ["need","identity","emit_complete_json","fixed","module","complete_error","fresh","boundary_environment","decode",
  "dtype_inputs","original_prepared","mean_suite_modules","initialize_observer","preserve_child_outputs","verify_process"])
  need(definition(driver.complete_after,name)===definition(driver.complete_before,name),"complete original driver function unchanged "+name);
 for(const name of ["ProgressAPI","TorchAPI"])need(definition(driver.complete_after,name,"class")===definition(driver.complete_before,name,"class"),"complete original adapter class unchanged "+name);
 need(definition(driver.complete_after,"validate_original_suite").replace("def validate_original_suite(","def validate_suite(")===
      definition(driver.complete_before,"validate_suite"),"whole original71/14 full predicate body retained");
 const begin='    expected = C.decode(bind(FIXED["source_construction"]))',end='    source_pair = ';
 const from=qualifier.complete_before.slice(qualifier.complete_before.indexOf(begin),qualifier.complete_before.indexOf(end));
 const observed=qualifier.complete_after.slice(qualifier.complete_after.indexOf(begin),qualifier.complete_after.indexOf(end));
 need(observed.replace('and report["fixture_input"] == C.identity(build_fixture_raw)','and report["fixture_input"] == C.identity(fixture_raw)')===from,
 "entire original4012 graph ELF stack native process and Owner-probe block recovered by exact build-fixture binding inverse");
 need(driver.complete_after.includes('runtime=tensors.Runtime(')&&driver.complete_after.includes('state=helper.begin(env,out,script)'),
  "actual native Runtime and original real Torch boundary executed by original processes");
 need(driver.complete_after.includes('public_suite.run_suite(api,public_plan,suite,plan)')&&
  driver.complete_after.includes('public_suite.compare_paired(actual_returns["native-"+side],actual_returns["torch"],public_plan,plan,suite)'),
  "actual public suite and complete original comparator wired to collector");
 need(driver.complete_after.includes('package=execute_public_package(base,root,I,tensors,registered,binder,public_binding)')&&
  driver.complete_after.includes('package = binder.execute_public_initializer(')&&
  driver.complete_after.includes('importlib.util.module_from_spec(package_spec)'),
  "actual copied package spec and full unchanged initializer binder");
 need(!/package\.mean\s*=/.test(driver.complete_after)&&!driver.complete_after.includes('sys.modules["heptatorch"] = tensors'),
  "no manual public export or tensors-as-package alias");
 need(driver.complete_after.includes('set(public_binding["complete_import_namespace_names"])')&&
  driver.complete_after.includes('"heptatorch_optimizer"')&&driver.complete_after.includes('sys.path[:] = before_path'),
  "complete original absolute imports with restored path and namespace cleanup");
 const common=B[I.before.component.blob_sha],D=JSON.parse(common),C=JSON.parse(runtime.component);
 need(C.outputs[0].edits.length===14&&C.outputs[1].edits.length===2,"complete exact runtime and initializer edit censuses");
 need(C.outputs[0].edits[0].before===D.edit.before&&C.outputs[0].edits[0].after===D.edit.after&&
 C.outputs[0].edits.at(-1).before===D.edit.after,"both complete loader function inverse boundaries literal");
 need(runtime.whole_runtime_inverse===B[I.before.runtime_base.blob_sha]&&runtime.whole_initializer_inverse===B[I.public.initializer_before.blob_sha],
 "entire original canonical runtime and initializer inverse");
 const fixture=deriveFixture(I,B,H,programs);
 need(fixture.fixture.files.length===172,"complete172 actual public input roster");
 for(const p of F0.files)need(same(fixture.fixture.files.find(x=>x.path===p.path),p),"unchanged whole original fixture dependency "+p.path);
 for(const role of ["prepare","build","gate"])need(same(fixture.fixture.programs[role],F0.programs[role]),"one unchanged common actual HIA producer "+role);
 need(same(fixture.fixture.dependencies,F0.dependencies)&&same(fixture.fixture.native_tools,F0.native_tools),"all original native tools and dependency identities preserved");
 need(same(fixture.supervision.limits,{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60}),"independent3600/30/60 outer budgets");
 const workflowInput={prefix:I.prefix,before:I.before.workflow,after_path:I.after_workflow,old_driver:I.before.driver,old_fixture:I.before.fixture,
 old_fixture_body:F0,old_outer_input:I.before.outer,driver:programs.driver,fixture:fixture.fixture_pin,fixture_body:fixture.fixture,
 outer_program:I.outer_program,outer_input:fixture.supervision_pin,join:programs.join};
 const workflow=deriveWorkflow(workflowInput,B[I.before.workflow.blob_sha],H);
 need(workflow.independent_collectors===2&&workflow.per_collector_step_minutes===75&&workflow.step_count===51,"two independent bounded three-child collectors and separate full join");
 const outputs=[
 {role:"verifier",pin:programs.verifier,before:null,source:AUTHORED.verifier},
 {role:"qualifier",pin:programs.qualifier,before:I.before.qualifier,source:qualifier.complete_after},
 {role:"runtime",pin:programs.runtime,before:I.before.runtime_base,source:runtime.runtime},
 {role:"component",pin:programs.component,before:null,source:runtime.component},
 {role:"driver",pin:programs.driver,before:I.before.driver,source:driver.complete_after},
 {role:"source_interfaces",pin:programs.interfaces,before:null,source:AUTHORED.interfaces},
 {role:"join",pin:programs.join,before:null,source:AUTHORED.join},
 {role:"fixture",pin:fixture.fixture_pin,before:I.before.fixture,source:fixture.fixture_raw},
 {role:"supervision",pin:fixture.supervision_pin,before:I.before.outer,source:fixture.supervision_raw},
 {role:"workflow",pin:{path:I.after_workflow,...workflow.after},before:I.before.workflow,source:workflow.complete_after}];
 for(const output of outputs)need(same(H.identity(output.source),ident(output.pin)),"complete produced source "+output.role);
 return{schema:"heptatorch.f64.mean-ad.public-pipeline-complete-derivation.v1",status:"PASS_SOURCE_CONSTRUCTION_AND_WHOLE_INVERSES_ONLY",
 input:I,inputs_read:pins,outputs,qualifier_derivation:qualifier,runtime_derivation:runtime,driver_derivation:driver,
 fixture_derivation:fixture.derivation,supervision_derivation:fixture.supervision_derivation,workflow_derivation:workflow,
 checks,check_count:checks.length,actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,
 full_PyTorch_qualification:false,original_direct71_workflow_modified:false,branch_ref_updated:false};
}
