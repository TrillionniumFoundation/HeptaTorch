#!/usr/bin/env python3
"""Keep all original Half47 recipes; adapt only exact2662 source/build admission."""
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
IMAGE_PATH = Path("/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py")
IMAGE_SHA = "259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"
spec = importlib.util.spec_from_file_location("exact2662_half47_image", IMAGE_PATH)
image = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = image
spec.loader.exec_module(image)
base = image.base
base.read(IMAGE_PATH, IMAGE_SHA)
import reference_routes
import shared_reference
import verify_successor
import sqrt_controls
import alias_controls
import reference8
PINS = {
    "tests/current_runtime_f64_fixtures.py": "16fc0df715400049a09cd38a00122d1f0eeb40c2a0fa5b74467dc281100d61b9",
    "tests/current_runtime_half_fixtures.py": "4e8565e6aff2ce72ec3317b94317b078ced74a9f4952a1406c04e2032c852ac4",
    "tests/current_runtime_half_readback.py": "c5ce33f1f5a6a4673cf82db86579ec067224631917db3bc63b83fe39c889c80b",
    "tests/current_runtime_half_mul_successor.py": "47557e7730d00c374864d2e2948a511e86b47ae653034adaa0f776445fc556ad",
    "tests/current_runtime_half_neg_successor.py": "1d5a464ad7ff3ac56656cd361de2024ca77db3ead2e9da6687a043039a3a5b41",
    "tests/current_runtime_half_addsub_successor.py": "153badd8fba008f88fd87ebbf71388b90504fd5dedeb8a78c86f9a5e18298528",
    "tests/current_runtime_half_div_successor.py": "f31377a5aa6450e29bb7220c1af2e0bc1fa8a5405efe04b81c48e56cf7b3aeb8",
}
OLD_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
OLD_IMAGE = "083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"


def method(raw, name):
    factory = next(n for n in ast.parse(raw).body
                   if isinstance(n, ast.FunctionDef) and n.name == "current_adapter_type")
    cls = next(n for n in factory.body if isinstance(n, ast.ClassDef) and n.name == "CurrentAdapter")
    node = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def identity_edits(raw, label):
    return [
        (OLD_SOURCE.encode(), image.SOURCE.encode(), 1, label + " complete exact source"),
        (OLD_IMAGE.encode(), image.IMAGE.encode(), 1, label + " complete exact native image"),
    ]


def derive_helper(raw):
    base.need(base.sha(raw) == PINS["tests/current_runtime_f64_fixtures.py"], "whole original source/build helper")
    before_owner = method(raw, "make_owner")
    after_owner = before_owner.replace(b"functions == 800", b"functions == 2662")
    base.need(before_owner.count(b"functions == 800") == 2 and
              before_owner.count(b"owner.bind_profile(CURRENT_SOURCE, CURRENT_IMAGE, 800)") == 1,
              "only two owner identity guards and the exact profile call")
    after_owner = after_owner.replace(b"owner.bind_profile(CURRENT_SOURCE, CURRENT_IMAGE, 800)",
                                     b"owner.bind_profile(CURRENT_SOURCE, CURRENT_IMAGE, 2662)")
    base.need(after_owner.count(b"            return owner\n") == 1,
              "one complete predecessor Owner return")
    after_owner = after_owner.replace(b"            return owner\n",
        b"            return EXACT_ADAPTER.lowrank_owner(self, original_owner, owner, inputs)\n", 1)
    edits = identity_edits(raw, "Half47 helper") + [
        (method(raw, "candidate_admission"),
         b"        def candidate_admission(self, directory, inputs):\n"
         b"            return EXACT_ADAPTER.candidate(self, directory, inputs, repository, kind,\n"
         b"                                           bridge, original_type, extension_files)\n",
         1, "strict actual2662 plus every unchanged original800 source admission"),
        (method(raw, "cold_admission"),
         b"        def cold_admission(self, directory, image_sha, report_sha, *args):\n"
         b"            return EXACT_ADAPTER.cold(self, directory, image_sha, report_sha,\n"
         b"                                      args, repository, kind)\n",
         1, "complete same-run paired2662 build and every actual physical input"),
        (before_owner, after_owner, 1, "exact2662 Owner identity plus strict existing lowrank8 role; full original core retained"),
    ]
    body, proof = base.edited(raw, edits, allowed_functions={"current_adapter_type"})
    before, after = {}, {}
    for target, data in ((before, raw), (after, body)):
        factory = next(n for n in ast.parse(data).body if isinstance(n, ast.FunctionDef) and n.name == "current_adapter_type")
        cls = next(n for n in factory.body if isinstance(n, ast.ClassDef) and n.name == "CurrentAdapter")
        target.update({n.name: ast.dump(n, include_attributes=False) for n in cls.body if isinstance(n, ast.FunctionDef)})
    base.need(set(before) == set(after) and {n for n in before if before[n] != after[n]} ==
              {"candidate_admission", "cold_admission", "make_owner"}, "only three exact image admission methods")
    proof["unchanged_class_methods"] = sorted(n for n in before if before[n] == after[n])
    proof["original_800_source_admission_executed_unmodified"] = True
    proof["original_numerical_and_error_case_predicates_modified"] = False
    proof["original_complete_Owner_core_predicates_preserved"] = True
    proof["exact_new_lowrank_view_role_and_FE_boundary_added"] = True
    return body, proof


def derive_wrapper(raw):
    base.need(base.sha(raw) == PINS["tests/current_runtime_half_fixtures.py"], "whole original Half47 wrapper")
    edits = identity_edits(raw, "Half47 wrapper") + [
        (b"    exec(compile(helper_path.read_bytes(), str(helper_path), 'exec'), helper.__dict__)\n",
         b"    EXACT_ADAPTER.install_helper(helper, helper_path)\n", 1,
         "explicit whole inverse-checked2662 helper before original bridge execution"),
    ]
    for variable, label in (('neg', 'neg'), ('addsub', 'addsub'), ('div', 'div')):
        prefix = 'current_half47_' + dict(neg='neg2', addsub='addsub40', div='div22')[label] + '_successor'
        path = variable + '_path'
        # Preserve indentation and every argument in the original complete bridge.
        import re
        expression = re.compile(rb"(?m)^( +)" + variable.encode() + rb" = helper\.load_module\(" + path.encode() + rb"\.read_bytes\(\), " + path.encode() + rb",\s+['\"]" + prefix.encode() + rb"['\"]\)")
        matches = list(expression.finditer(raw))
        base.need(len(matches) == 1, 'one complete original arithmetic helper source route')
        found = matches[0]
        after = found[1] + variable.encode() + b" = EXACT_ADAPTER.load_successor(" + path.encode() + b", '" + prefix.encode() + b"')"
        edits.append((found[0], after, 1, 'actual derived helper file with whole original source inverse'))
    return base.edited(raw, edits, allowed_functions={"current_bridge"})


def derive_reader(raw):
    base.need(base.sha(raw) == PINS["tests/current_runtime_half_readback.py"], "whole original Half47 reader")
    outer = base.function_span(raw, "outer_execution")
    before = b"        wrapper=repository/'tests/current_runtime_half_fixtures.py'\n        bound.read(wrapper)\n"
    after = b"        wrapper=EXACT_ADAPTER.entry_path\n        bound.read(wrapper)\n        bound.read(EXACT_ADAPTER.config_path)\n"
    original_args = b"        expected += [str(wrapper),'--reader-directory',str(reader_directory),\n"
    actual_args = b"        expected += [str(wrapper),'--admission-config',str(EXACT_ADAPTER.config_path),\n                     '--reader-directory',str(reader_directory),\n"
    base.need(outer.count(before) == outer.count(original_args) == 1, "one original actual worker route")
    adapted_outer = outer.replace(before, after, 1).replace(original_args, actual_args, 1)
    edits = identity_edits(raw, "Half47 pure reader") + [
        (base.function_span(raw, "module"),
         b"def module(raw, name, path):\n"
         b"    return EXACT_ADAPTER.reader_module(raw, name, path)\n", 1,
         "load the same whole inverse-checked wrapper used by the native worker"),
        (outer, adapted_outer, 1, "bind the full actual explicit worker argv and configuration"),
    ]
    original_qualifier = base.function_span(raw, "qualify_half47")
    actual_qualifier = original_qualifier
    qualifier_edits = [
        (b"details=adapter.half_div_successor.wrap_entry(controls['entry_controls'])(driver)",
         b"details=adapter.half_sqrt_successor.wrap_entry(controls['entry_controls'])(driver)"),
        (b"details['actual_refusals']==151", b"details['actual_refusals']==149"),
        (b"and details['actual_successful_FE_addsub']==2 and details['actual_successful_divisions']==22",
         b"and details['actual_successful_FE_addsub']==2 and details['actual_successful_divisions']==22\n"
         b"                    and details['actual_successful_sqrt']==2"),
        (b"all original239 requests:151 refusals and22/2/40/2/22 exact arithmetic successors",
         b"all original239 requests:149 refusals and22/2/40/2/22/2 exact arithmetic and sqrt successors"),
        (b"retained_refusals=151,accepted_multiplication_successors=22,accepted_division_successors=22,",
         b"retained_refusals=149,accepted_multiplication_successors=22,accepted_division_successors=22,accepted_sqrt_successors=2,"),
    ]
    for old, new in qualifier_edits:
        base.need(actual_qualifier.count(old) == 1 and new not in actual_qualifier, "one exact explicit sqrt2 census change")
        actual_qualifier = actual_qualifier.replace(old, new, 1)
    alias_edits = [
        (b"details['actual_refusals']==149", b"details['actual_refusals']==141"),
        (b"and details['actual_successful_sqrt']==2",
         b"and details['actual_successful_sqrt']==2\n"
         b"                    and details['actual_successful_aliases']==4 and details['actual_successful_views']==4\n"
         b"                    and details['actual_successful_direct_views']==2 and details['actual_successful_FE_views']==2"),
        (b"all original239 requests:149 refusals and22/2/40/2/22/2 exact arithmetic and sqrt successors",
         b"all original239 requests:141 refusals and90 original math plus8 exact alias/view successes"),
        (b"retained_refusals=149,accepted_multiplication_successors=22,accepted_division_successors=22,accepted_sqrt_successors=2,",
         b"retained_refusals=141,accepted_multiplication_successors=22,accepted_division_successors=22,accepted_sqrt_successors=2,\n"
         b"        accepted_alias_successors=4,accepted_view_successors=4,accepted_direct_view_successors=2,accepted_FE_view_successors=2,"),
    ]
    for old, new in alias_edits:
        base.need(actual_qualifier.count(old) == 1 and new not in actual_qualifier,
                  "one complete explicit original8 alias/view census extension")
        actual_qualifier = actual_qualifier.replace(old, new, 1)
    edits.append((original_qualifier, actual_qualifier, 1,
                  "same complete original replay loops with only two sqrt-successor dispatch and census additions"))
    body, proof = base.edited(raw, edits, allowed_functions={"module", "outer_execution", "qualify_half47"})
    proof["original_complete_qualify_half47"] = base.identity(original_qualifier)
    proof["derived_complete_qualify_half47"] = base.identity(actual_qualifier)
    proof["explicit_two_sqrt_dispatch_and_census"] = True
    proof["explicit_eight_alias_view_dispatch_and_census"] = True
    proof["all_original_numeric_Owner_resource_and_frame_replay_loops_preserved"] = True
    return body, proof


def planned(repository):
    repository = Path(repository).resolve(strict=True)
    outputs = {}
    for relative, name, derive in (
        ("tests/current_runtime_f64_fixtures.py", "exact2662-half-helper.py", derive_helper),
        ("tests/current_runtime_half_fixtures.py", "exact2662-half-wrapper.py", derive_wrapper),
        ("tests/current_runtime_half_readback.py", "exact2662-half-reader.py", derive_reader),
    ):
        body, proof = derive(base.read(repository / relative, PINS[relative]))
        outputs[name] = body
        outputs[name + ".inverse.json"] = image.json_bytes(proof)
    outputs.update(reference_routes.derive(repository, base))
    return outputs


class Context:
    def __init__(self, config_path, replay_reference=False):
        self.config_path = Path(config_path).resolve(strict=True)
        first_config = json.loads(base.read(self.config_path))
        verify_successor.verify(first_config["alias_view_source_manifest_sha256"])
        self.replay_reference = replay_reference
        self.lowrank = None
        self.shared = shared_reference
        self.admission = image.install(self.config_path)
        self.profile = self.admission.Profile(self.config_path)
        self.repository = self.profile.repository
        self.config = self.profile.config
        base.need(self.config.get("half47_contract") == "original800-47-141-refusals-90-math-and8-alias-view-successors",
                  "explicit original47 recipe, unchanged90 math checks and eight independently observed alias/view slots")
        self.entry_path = HERE / "entry.py"
        self.outputs = planned(self.repository)
        self.paths = {}
        for name, body in self.outputs.items():
            pin = self.config["executed_derivations"][name]
            path = Path(pin["path"]).resolve(strict=True)
            base.need(base.identity(body) == {k: pin[k] for k in ("bytes", "sha256")} and
                      base.read(path, pin["sha256"]) == body, "whole physical executed derivation: " + name)
            self.paths[name] = path
        old_path = self.repository / "tests/current_runtime_f64_fixtures.py"
        self.old_helper = base.module(base.read(old_path, PINS["tests/current_runtime_f64_fixtures.py"]),
                                      old_path, "half47_whole_unmodified_original800_helper")
        self.wrapper = base.module(self.outputs["exact2662-half-wrapper.py"],
            self.paths["exact2662-half-wrapper.py"], "half47_exact2662_wrapper", {"EXACT_ADAPTER": self})

    def successor_source(self, helper, digest, inputs):
        old_path = self.repository / 'tests' / helper
        old_digest = PINS['tests/' + helper]
        inputs.bind(old_path, old_digest)
        if helper not in reference_routes.NAMES:
            base.need(digest == old_digest, 'unchanged complete original multiplication helper')
            return old_path
        name = reference_routes.NAMES[helper]
        path = self.paths[name]
        base.need(base.sha(self.outputs[name]) == digest and inputs.bind(path, digest) == self.outputs[name],
                  'whole actual derived predecessor source; complete original source is independently retained')
        return path

    def load_successor(self, original_path, label):
        original_path = Path(original_path).resolve(strict=True)
        helper = original_path.name
        base.need(original_path == self.repository / 'tests' / helper and helper in reference_routes.NAMES,
                  'one of exactly three explicit physical arithmetic helper routes')
        base.read(original_path, PINS['tests/' + helper])
        name = reference_routes.NAMES[helper]
        return base.module(self.outputs[name], self.paths[name], label, {'EXACT_ADAPTER': self})

    def actual_negation_reference(self, directory, execution, inputs):
        return reference_routes.actual_negation_reference(self, directory, execution, inputs)

    def sqrt_successor(self, division, inputs):
        previous = sqrt_controls.Successor(division, inputs)
        return alias_controls.Successor(previous, inputs, self)

    def alias_reference(self, inputs):
        return reference8.bind(base, self.config, inputs, self.replay_reference)

    def lowrank_owner(self, adapter, original_owner, previous_owner, inputs):
        base.need(adapter.repository == self.repository and previous_owner.SOURCE == image.SOURCE
                  and previous_owner.IMAGE == image.IMAGE,
                  "original complete Owner source/build admission passed before the explicit new role extension")
        directory = Path('/data/heptatorch-half47-lowrank8-common2662-v6-recovery-v1/source')
        manifest = '9f76135157b8ff7875a946fd7f492da48ef9d42c6862d7de9d1a601035439be8'
        loader_path = directory / 'loader.py'
        loader = base.module(base.read(loader_path, 'f8fe1a92928ab95da32b712eda65facab46dab46268ed98410a4a0822c10032a'),
                             loader_path, 'original47_full_source_lowrank8_loader')
        bound = loader.setup(manifest)
        base.need(original_owner == inputs.bind(directory / 'basis-owner736.py',
                      '998b16ee4db0d65230007bf21e375f6b336d1f93c5fb07480c19f0107f0d01ee'),
                  "all83864 original Owner bytes retained before whole forward/inverse extension")
        for path, pin in bound.inputs.items():
            raw = inputs.bind(path, pin['sha256'])
            base.need(len(raw) == pin['bytes'], "all26 actual lowrank source files completely bound")
        base.need(bound.owner.SOURCE == image.SOURCE and bound.owner.IMAGE == image.IMAGE
                  and bound.owner.F64_SOURCE_SHA256 == image.SOURCE,
                  "one exact2662 explicit lowrank Owner physical producer")
        self.lowrank = bound
        return bound.owner


    def bind(self, inputs):
        self.profile.bind_producers(inputs.bind)
        for relative, digest in PINS.items():
            inputs.bind(self.repository / relative, digest)
        for name, path in self.paths.items():
            base.need(inputs.bind(path) == self.outputs[name], "complete unchanged executed producer")

    def install_helper(self, helper, helper_path):
        base.need(Path(helper_path).resolve(strict=True) == self.repository / "tests/current_runtime_f64_fixtures.py" and
                  base.sha(base.read(helper_path)) == PINS["tests/current_runtime_f64_fixtures.py"],
                  "complete original helper selected by original bridge")
        helper.__file__ = str(self.paths["exact2662-half-helper.py"])
        helper.__dict__["EXACT_ADAPTER"] = self
        exec(compile(self.outputs["exact2662-half-helper.py"], helper.__file__, "exec", dont_inherit=True, optimize=0),
             helper.__dict__)

    def reader_module(self, raw, name, path):
        path = Path(path).resolve(strict=True)
        if path == self.repository / "tests/current_runtime_half_fixtures.py":
            base.need(base.sha(raw) == PINS["tests/current_runtime_half_fixtures.py"], "unchanged original wrapper input")
            return self.wrapper
        return base.module(raw, path, name)

    def reader(self):
        return base.module(self.outputs["exact2662-half-reader.py"], self.paths["exact2662-half-reader.py"],
                           "half47_exact2662_reader", {"EXACT_ADAPTER": self})

    def candidate(self, adapter, directory, inputs, repository, kind, bridge, original_type, extension_files):
        base.need(kind == "half" and Path(directory).resolve(strict=True) == self.repository == repository,
                  "same actual repository and the exact Half47 domain")
        self.bind(inputs)
        self.profile.admit_build(self.profile.build_directory, inputs.bind)
        source = inputs.bind(self.profile.build_directory / "runtime.hepta", image.SOURCE)
        restored, inverse = self.profile.restore_800(source, inputs.bind)
        base.need(restored == inputs.bind(repository / "tools/current_runtime/source/runtime.hepta", OLD_SOURCE),
                  "all original800 bytes recovered before the unchanged ancestor admission")
        original_adapter = self.old_helper.current_adapter_type(original_type, bridge, repository, extension_files, kind)
        ancestor = original_adapter.candidate_admission(adapter, directory, inputs)
        base.need(ancestor["source_sha256"] == OLD_SOURCE and ancestor["native_sha256"] == OLD_IMAGE and
                  ancestor["functions"] == 800 and ancestor["units"] == 15 and
                  ancestor["original_numerical_and_boundary_predicates_changed"] is False,
                  "complete original source proof retains its own historical identity")
        adapter.repository, adapter.profile = repository, self.profile
        self.bind(inputs)
        return dict(schema="heptatorch.exact2662.original-half47.source-admission.v1",
            source_sha256=image.SOURCE, native_sha256=image.IMAGE, functions=2662, units=51,
            complete2662_to_original800_inverse=inverse, original800_source_admission=ancestor,
            original_numerical_and_boundary_predicates_changed=False,
            original239_frozen_refusal_recipes_preserved=True,
            exact_profile_count_guards_changed=2, current_function_count=2662,
            source_inverse_does_not_establish_semantic_compatibility=True,
            previous_PASS_transferred=False, native_executed=False, Torch_executed=False)

    def cold(self, adapter, directory, image_sha, report_sha, args, repository, kind):
        base.need(kind == "half" and len(args) == 2 and Path(args[0]).resolve(strict=True) == repository == self.repository
                  and adapter.repository == repository and adapter.profile is self.profile and image_sha == image.IMAGE,
                  "original cold argument shape and explicit actual2662 image")
        inputs, physical = args[-1], {}
        def bind(path, expected=None):
            raw = inputs.bind(Path(path), expected)
            key = str(Path(path).resolve(strict=True))
            physical[key] = inputs.rows[key]
            return raw
        built = self.profile.admit_build(directory, bind, report_sha)
        base.need(built["functions"] == 2662 and len(built["units"]) == 51 and len(built["processes"]) == 52,
                  "all actual51 compilers and one linker")
        for path, pin in built["inputs"].items():
            inputs.bind(path, pin["sha256"], pin["bytes"])
        self.bind(inputs)
        return dict(schema="heptatorch.exact2662.original-half47.cold-admission.v1",
            status="PASS_BUILD_ADMISSION_ONLY", source_sha256=image.SOURCE, native_sha256=image.IMAGE,
            build_sha256=report_sha, functions=2662, units=51, physical_inputs=len(physical), files=physical,
            compiler_processes=51, linker_processes=1, actual_original_build_inputs_rechecked=True,
            complete_paired_products=320, complete_native_processes=104, parent_mode=image.MODE,
            historical_fixed_build_receipt_used=False, original_800_cold_PASS_transferred=False,
            native_executed_by_admission=False, Torch_executed_by_admission=False,
            runtime_qualification_inferred=False)


def install(config_path, replay_reference=False):
    return Context(config_path, replay_reference)


def main():
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original predicates enabled with isolated source execution")
    argv = list(sys.argv)
    base.need(argv.count("--admission-config") == 1, "one explicit admission configuration")
    at = argv.index("--admission-config")
    base.need(at + 1 < len(argv), "admission configuration argument")
    context = install(argv[at + 1])
    sys.argv = argv[:at] + argv[at + 2:]
    try:
        return context.wrapper.main()
    finally:
        sys.argv = argv


if __name__ == "__main__":
    raise SystemExit(main())
