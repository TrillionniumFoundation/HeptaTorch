#!/usr/bin/env python3
"""Materialize the fixed NLL public API observing SOURCE only.

The final producer preserves its complete SOURCE4400 parent in
nll-public-4400-history/shared-ua-entry and the nested shared-UA history.
Historical current14 and SOURCE13, original NLL intermediate inputs and
attribute successors stay separate; every complete transformation and CLIENT_INPUTS is read.
Only the original builder is replaced by the fixed observing builder.
Both physical source gates, all81 other files, all64 units, the original
14 limits, full object-domain transfer and original report caps remain.
The original utility remains immutable. A separately bound archive provider
supplies only the two recovery methods through the actual original P slot.
Archive logical5771 plus selected originals/output86 is an explicit schema;
no original5771 independent physical-file PASS is transferred.
No actual SOURCE, cold-build or numerical qualification is claimed.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import types

PREFIX = "continuation/main64_requires_grad_attribute_cold_v1/observing-source-v1"
SCHEMA = "heptatorch.main64-final-observing-source.input.v1"
PROFILE = "main64-nll-public-api-observing-source-v1"
VARIANT = "main64-object-layout-observation-v1"
REPORT = "SOURCE-ADMISSION.json"
BUILDER = "tools/current_runtime/build.py"
MANIFEST = "tools/current_runtime/source/manifest.json"
SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
INSPECTOR = "tools/stack_budget/inspect_stack.py"
BASE_DIRS = ("main-recovery", "source", "client", "adamw", "fourteen", "conv")
STAGE_NAMES = ("remaining", "parameters", "pool", "dropout", "gather",
               "pure-shrink", "batchnorm", "closed-round", "shared-ua-entry")
CENSUS_KEYS = ("functions", "blocks", "instructions", "units", "external_calls")
KNOWN = {"original_materializer":{"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/materialize_source.py","blob_sha":"8fd82d370e39fbde8b0c017e5bbfa3466d01c230","bytes":23114,"sha256":"b77e4efae2b04af857da8eb279845039a17cd056e69afeab2d9485e388be525f"},"original_materializer_input":{"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/input.json","blob_sha":"7e84b59759557285ca8e86f8fef50892e4ca644c","bytes":187302,"sha256":"e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"},"original_object_helper":{"path":"continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py","blob_sha":"c2b739923def92411b07c0c3d008218b975405e5","bytes":17652,"sha256":"99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"},"original_object_helper_ready":{"path":"continuation/main64_object_layout_observation_v1/original-object-domain-v1/READY.json","blob_sha":"364a9c8596ddf65d4e5677fd12f8f10ce7df4175","bytes":18826,"sha256":"24b90b96bef81e6f3dcc992928d8685d634ec2678e40c3391c0d3bdb261abf88"},"nll_client_before_input":{"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/input.json","blob_sha":"67e25af8816efbea0dadfa3ebdf8d6d8a1870e6a","bytes":324959,"sha256":"45b860969ceca83e76a42411d54cca09a76a007b406d562e1c183e07accba6eb"},"nll_client_component_derivation":{"path":"continuation/main64_nll_public_api_component_v1/complete-component-derivation.json","blob_sha":"3967d6f80efacd588a521079845eaf48d9a21195","bytes":480940,"sha256":"57b3c8babd76d8626f3075ac25cd862ad99e4f1d053bb3b268eb103a69204a64"},"nll_intermediate_source_input":{"path":"continuation/main64_nll_projection_reverse_reuse_v1/production-v1/input.json","blob_sha":"9df114c66600e5ee569b7eaf944848c4ee2ac043","bytes":356310,"sha256":"07179dc890365d37aed05ab2c308a253081fda6830d7a97decf73bb729c50038"},"nll_intermediate_functional":{"path":"continuation/main64_nll_public_api_source_v1/after/client/heptatorch/_functional.py","blob_sha":"3ef8aa3cb79ba85b4b6973024912c7c9c0b0d2e9","bytes":41515,"sha256":"e06ee1b3aa04f0a588b60cffb777f9b8b6794b727e0275c0a8254f2818ce2b4a"},"nll_intermediate_tensor":{"path":"continuation/main64_nll_public_api_source_v1/after/client/heptatorch/_tensor.py","blob_sha":"8b680a1c27aea6b566a4209383d8f9feacdff68e","bytes":127897,"sha256":"ba4d7e1d018650ca7649cb023cfac474bfa9651a3a9e807b1fcf837a4adc6b01"},"nll_intermediate_nn":{"path":"continuation/main64_nll_public_api_source_v1/after/client/heptatorch/nn.py","blob_sha":"33b2d832c2c0c7d038e0ba2797025e3019fefc76","bytes":84360,"sha256":"b27e46f0d1ec0bf2769f0f509c773b2ba9e9b85421da18fb1c85d34a6b75068e"},"nll_intermediate_client_inputs":{"path":"continuation/main64_nll_public_api_source_v1/after/CLIENT_INPUTS.json","blob_sha":"95a543319fc76eeb9bd91a6f08c9e929cb2a74e8","bytes":1650,"sha256":"e5027bcf5c828555853d2c2b1cf8774fd062f5520f5f41497a4018e29b4ebe34"},"requires_grad_component_derivation":{"path":"continuation/main64_requires_grad_attribute_component_v1/complete-client-derivation.json","blob_sha":"5e78b84b2ebd59b69374dfe13a49107e1e711335","bytes":47066,"sha256":"085cf5685b462d5d1338d8d8881eecbf841e235ca97c200aa3de9bd6b881b54f"},"requires_grad_client_manifest":{"path":"continuation/main64_requires_grad_attribute_component_v1/client14-manifest.json","blob_sha":"ad69a1279c8e48a1b534b7fc5f83e77e8ab2cf1d","bytes":19499,"sha256":"c7b08457e7089d2d70d3bc175a4c874434d11a342a07a31f9d3f8cd5b470736c"}}
BATCH = {"program":{"path":"continuation/main64_requires_grad_attribute_source_v1/source-cascade-v1/batch_source.py","blob_sha":"7d2f730e316b777a5313916d4519aa4ace035530","bytes":61930,"sha256":"d745191fb65d439cfe3198225d3f7aba2c3039ae99023df6a76128a1f8205d2d"},"input":{"path":"continuation/main64_requires_grad_attribute_source_v1/source-cascade-v1/input.json","blob_sha":"0fadd35e15dc86b8cfbe1433851e461df2ee5370","bytes":346703,"sha256":"b6923e7d29eef5d8ea2291362e83c904207a680e020a0e0222c2a9897b7eebd0"}}
FINAL_SOURCE = {"program":{"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/apply_source.py","blob_sha":"39fc19e8e9b7bd74d7ec01927f6bd53311cc999e","bytes":70563,"sha256":"f4f8359e104161300dea64a835f7c94e5c90108234114982ccadad18d528bef1"},"input":{"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/input.json","blob_sha":"a6cf6de6ea78483f4f0e05fef0e3b98edb0bd13a","bytes":366338,"sha256":"27681e2537e5f12614a94d9b8a1c925e447a7dc88cf293174d39b4177046894a"},"derivation":{"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/complete-source-derivation.json","blob_sha":"198da2262cb2f85b47610a9dd602b2cb7e57fa2d","bytes":409118,"sha256":"b713b93afd409297f3b938fa870d64b9d53c0d29c43a5677fa4b2e47378222aa"},"ready":{"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/READY-source.json","blob_sha":"312d20a2a901c42d3741e1109882eaea5507f89c","bytes":44864,"sha256":"d0b7ecf031fe85ede4c844b404b82a91b8cad230933f193aa962125a36e46730"}}
RECOVERY_PROVIDER = {
  "program": {
    "path": "continuation/main64_recovery_archive_provider_v1/archive_recovery_provider.py",
    "blob_sha": "bae711fb242768521de0695277f61374c256ac22",
    "bytes": 31141,
    "sha256": "d3a7b9255ef7ec7675d51f243c192c317ffa8d8f9170f5e09159384a053cc47d"
  },
  "input": {
    "path": "continuation/main64_recovery_archive_provider_v1/input.json",
    "blob_sha": "5b7e6cc1e03b2994eb00f1494a07b43d7fb0f846",
    "bytes": 7643,
    "sha256": "6b1109de2e45db1f5bdff6f3386b1c4c60aaacde6614eb48cb82b887f7f18631"
  },
  "driver": {
    "path": "continuation/main64_recovery_archive_provider_v1/run_recovery.py",
    "blob_sha": "c6e3fe7a99ca50e0afe60418b36312d255dba6d1",
    "bytes": 3213,
    "sha256": "eb7899959c161bcca364fcc9d8dbdc3428c6b7d9a272261e7dea03af01181504"
  }
}
ORIGINAL_OBJECT_INPUT = {"path":"continuation/main64_requires_grad_attribute_source_v1/original-object-domain-v1/input-requires-grad-source82.json","blob_sha":"2635ac858c71b14ebe586770cc543ce5240c8d2a","bytes":21862,"sha256":"a138870e305923021d0596f85900e41cb2405a677232fdeb5a508d11414701a6"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw

def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def complete_pin(value):
    require(type(value) is dict
            and set(value) == {"path", "blob_sha", "bytes", "sha256"}
            and type(value["path"]) is str and value["path"]
            and not value["path"].startswith("/") and "\\" not in value["path"]
            and all(part not in ("", ".", "..") for part in value["path"].split("/"))
            and type(value["bytes"]) is int and value["bytes"] >= 0
            and type(value["blob_sha"]) is str
            and re.fullmatch(r"[0-9a-f]{40}", value["blob_sha"]) is not None
            and type(value["sha256"]) is str
            and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None,
            "complete sealed repository-relative three-identity pin")


def require_bound():
    # First call in bind/run/read/calculate: this draft opens no files.
    require(BATCH is not None and FINAL_SOURCE is not None
            and ORIGINAL_OBJECT_INPUT is not None and RECOVERY_PROVIDER is not None,
            "UNBOUND: final batch, shared-UA SOURCE and its real object input are required")
    require(type(BATCH) is dict and set(BATCH) == {"program", "input"}
            and type(FINAL_SOURCE) is dict
            and set(FINAL_SOURCE) == {"program", "input", "derivation", "ready"},
            "exact final immutable binding roles")
    require(type(RECOVERY_PROVIDER) is dict
            and set(RECOVERY_PROVIDER) == {"program", "input", "driver"},
            "explicit complete archive provider, input and driver roles")
    for pin in (*BATCH.values(), *FINAL_SOURCE.values(),
                ORIGINAL_OBJECT_INPUT, *KNOWN.values(), *RECOVERY_PROVIDER.values()):
        complete_pin(pin)
        require(pin["bytes"] > 0, "nonempty sealed program and authority")


def lookup_census(document, paths):
    require(type(paths) is dict and set(paths) == set(CENSUS_KEYS),
            "all final census locations must be explicitly bound")
    result = {}
    for name in CENSUS_KEYS:
        route = paths[name]
        require(type(route) is list and route
                and all(type(key) is str and key for key in route),
                "explicit dictionary path in the complete final derivation")
        value = document
        for key in route:
            require(type(value) is dict and key in value,
                    "final census path exists in the sealed complete derivation")
            value = value[key]
        require(type(value) is int and value > 0,
                "the final derivation supplies an actual positive integer census")
        result[name] = value
    require(result["units"] == 64, "final SOURCE retains exactly 64 physical units")
    return result


def bind(repository, input_path, input_sha256, retained_root):
    require_bound()
    require(sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode
            and not sys.flags.optimize,
            "actual CPython3.12 -I -S -B with assertions enabled")
    repository = Path(repository).resolve(strict=True)
    pin = KNOWN["original_materializer"]
    old_M = module(initial_read(repository / pin["path"], pin),
                   repository / pin["path"], "final_observer_original_materializer")
    prior = KNOWN["original_materializer_input"]
    old_binding = old_M.bind(repository, repository / prior["path"],
                             prior["sha256"], retained_root)
    require(len(old_binding) == 5 and old_binding[0] == repository
            and len(old_binding[2]) == 15, "complete unchanged original M and Q binding")
    original_binding = old_binding
    original_old = old_binding[2]
    P, custody = original_old[2], original_old[11]
    pin = RECOVERY_PROVIDER["program"]
    V = module(custody.read(P.relative(repository, pin["path"]), pin, 64 << 20),
               repository / pin["path"], "explicit_archive_recovery_provider")
    provider = V.bind_provider(
        repository, retained_root, repository / RECOVERY_PROVIDER["input"]["path"],
        RECOVERY_PROVIDER["input"]["sha256"], utility=P, custody=custody)
    require(P.same(provider.input["program"], RECOVERY_PROVIDER["program"])
            and P.same(provider.input["driver"], RECOVERY_PROVIDER["driver"])
            and provider.original_utility is P and provider._custody is custody,
            "actual provider/driver identities and the original utility/custody objects")
    old_binding = V.rebind_original_cold(original_binding, provider)
    require(len(old_binding) == 5 and len(old_binding[2]) == 15
            and old_binding[2][2] is provider
            and all(old_binding[i] is original_binding[i] for i in range(5) if i != 2)
            and all(old_binding[2][i] is original_old[i] for i in range(15) if i != 2),
            "explicit two tuple shells replace only P; original inputs/modules remain unchanged")
    old = old_binding[2]
    P, custody = old[2], old[11]
    for pin in KNOWN.values():
        custody.read(P.relative(repository, pin["path"]), pin, 64 << 20)
    pin = BATCH["program"]
    batch = module(custody.read(P.relative(repository, pin["path"]), pin),
                   repository / pin["path"], "final_observer_source_batch")
    batch_binding = batch.bind(repository, repository / BATCH["input"]["path"],
                               BATCH["input"]["sha256"])
    require(len(batch_binding) == 5 and batch_binding[0] == repository
            and len(batch_binding[4]) == 9
            and tuple(batch.BASE_DIRS) == BASE_DIRS
            and tuple(batch.NAMES) == STAGE_NAMES
            and batch.CAP_SECONDS == 600,
            "complete fixed nine-stage batch binding and original process cap")
    # Independent imports need not be the same Python module object.
    require(Path(batch_binding[1].__file__).resolve(strict=True)
            == Path(old[5].__file__).resolve(strict=True),
            "same fixed whole SOURCE utility path across independent bindings")
    pin = KNOWN["original_object_helper"]
    O = module(custody.read(P.relative(repository, pin["path"]), pin),
               repository / pin["path"], "final_observer_original_object_domain")
    input_path = Path(input_path).resolve(strict=True)
    require(input_path == P.relative(repository, PREFIX + "/input.json")
            and type(input_sha256) is str
            and re.fullmatch(r"[0-9a-f]{64}", input_sha256) is not None,
            "fixed complete M input path and external SHA")
    raw = custody.read(input_path, limit=4 << 20)
    require(identity(raw)["sha256"] == input_sha256, "whole final M input SHA")
    I = P.decode(raw)
    require(set(I) == {
                "schema", "profile", "source_profile", "build_driver_variant",
                "program", "fixed", "batch", "final_source", "original_object_input",
                "recovery_provider",
                "files", "file_count", "python_count", "full_file_bytes",
                "source82_before", "source82_after", "client14", "source_runtime",
                "manifest_runtime", "final_census", "final_census_paths",
                "original14_limits", "compiler", "linker", "retained_files",
                "retained_commit", "retained_tree", "qualification"},
            "exact complete final M input fields")
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and I["build_driver_variant"] == VARIANT
            and P.same(I["fixed"], KNOWN) and P.same(I["batch"], BATCH)
            and P.same(I["final_source"], FINAL_SOURCE)
            and P.same(I["original_object_input"], ORIGINAL_OBJECT_INPUT)
            and P.same(I["recovery_provider"], RECOVERY_PROVIDER),
            "final immutable role binding")
    complete_pin(I["program"])
    row, final_module, final_binding = batch_binding[4][8]
    require(row["name"] == "shared-ua-entry" and len(final_binding) == 6
            and final_binding[0] == repository
            and P.same(row["program"], FINAL_SOURCE["program"])
            and P.same(row["input"], FINAL_SOURCE["input"])
            and P.same(row["ready"], FINAL_SOURCE["ready"])
            and P.same(final_binding[4]["program"], FINAL_SOURCE["program"])
            and Path(final_module.__file__).resolve(strict=True)
                == repository / FINAL_SOURCE["program"]["path"]
            and row["profile"] == I["source_profile"]
            and final_binding[4]["profile"] == I["source_profile"],
            "actual final six-slot SOURCE binding belongs to batch index8")
    final_input = P.decode(custody.read(repository / FINAL_SOURCE["input"]["path"],
                                       FINAL_SOURCE["input"], 4 << 20))
    require(P.same(final_binding[4], final_input),
            "complete original final SOURCE input and bound value")
    expected = {}

    def add(pin):
        complete_pin(pin)
        previous = expected.get(pin["path"])
        require(previous is None or P.same(previous, pin),
                "one whole identity for each declared runtime path")
        expected[pin["path"]] = pin

    for pin in (*old_binding[3]["files"], *batch_binding[2]["files"],
                *provider.input["files"]):
        add(pin)
    for pin in (*KNOWN.values(), *BATCH.values(), *FINAL_SOURCE.values(),
                ORIGINAL_OBJECT_INPUT, *RECOVERY_PROVIDER.values(), I["program"]):
        add(pin)
    require([pin["path"] for pin in I["files"]] == sorted(expected)
            and all(P.same(pin, expected[pin["path"]]) for pin in I["files"])
            and len(I["files"]) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"],
            "complete unchanged original plus final batch plus explicit M input union")
    compiled = 0
    for pin in I["files"]:
        path = P.relative(repository, pin["path"])
        body = custody.read(path, pin, 64 << 20)
        if pin["path"].endswith(".py"):
            compile(body, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
    require(compiled == I["python_count"]
            and P.relative(repository, I["program"]["path"])
                == Path(__file__).resolve(strict=True),
            "whole declared Python census and actual executing M")
    require(P.same(I["original14_limits"], old[6]["limits"])
            and len(I["original14_limits"]) == 14
            and P.same(I["retained_files"], old[6]["retained_files"])
            and len(I["retained_files"]) == 68
            and I["retained_commit"] == old[6]["retained_commit"]
            and I["retained_tree"] == old[6]["retained_tree"]
            and P.same(I["compiler"], old[6]["compiler"])
            and P.same(I["linker"], old[6]["linker"]),
            "all original14 limits, exact retained68 and both native tool identities")
    require(P.same(I["qualification"], {
                "actual_CPython_execution": False, "actual_materialization": False,
                "actual_cold_build": False, "actual_native_execution": False,
                "numerical_qualification": False, "compatibility_qualification": False,
                "qualification_transferred": False}),
            "SOURCE-only unqualified input contract")
    source_contract(repository, old_M, old_binding, batch, batch_binding, O, I)
    custody.stable()
    return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]


def nll_client_contract(repository, P, custody, before_client14, after_client14,
                        after_source82, *, before_source_input):
    """Bind historical, complete NLL intermediate and attribute final domains."""
    before_pin = KNOWN["nll_client_before_input"]
    component_pin = KNOWN["nll_client_component_derivation"]
    intermediate_pin = KNOWN["nll_intermediate_source_input"]
    attribute_pin = KNOWN["requires_grad_component_derivation"]
    manifest_pin = KNOWN["requires_grad_client_manifest"]
    before = P.decode(custody.read(repository / before_pin["path"], before_pin, 4 << 20))
    component = P.decode(custody.read(repository / component_pin["path"], component_pin, 4 << 20))
    intermediate = P.decode(custody.read(repository / intermediate_pin["path"],
                                        intermediate_pin, 4 << 20))
    attribute = P.decode(custody.read(repository / attribute_pin["path"],
                                     attribute_pin, 4 << 20))
    manifest = P.decode(custody.read(repository / manifest_pin["path"],
                                    manifest_pin, 4 << 20))
    changed = ("heptatorch/_functional.py", "heptatorch/_tensor.py", "heptatorch/nn.py")
    tensor = "heptatorch/_tensor.py"
    nll_client14 = component["complete_client14_after"]
    require(P.same(before_source_input, before)
            and P.same(component["fixed_current_source_input"], before_pin)
            and type(before_client14) is dict and type(after_client14) is dict
            and type(nll_client14) is dict
            and len(before_client14) == len(nll_client14) == len(after_client14) == 14
            and set(before_client14) == set(nll_client14) == set(after_client14)
            and P.same(before_client14, before["client14"])
            and P.same(nll_client14, intermediate["client14"])
            and P.same(intermediate["component"]["derivation"], component_pin),
            "original4400, original NLL intermediate and final attribute current14 stay separate")
    rows = component["clients"]
    require(type(rows) is list and len(rows) == 3
            and [row["path"] for row in rows] == list(changed),
            "only the three fixed complete NLL client transformations")
    carrier_roles = ("nll_intermediate_functional", "nll_intermediate_tensor",
                     "nll_intermediate_nn")
    carriers = dict(zip(changed, (KNOWN[name] for name in carrier_roles)))
    for row in rows:
        carrier = carriers[row["path"]]
        require(set(row) == {"path", "before", "after", "operations",
                             "whole_method_coverage"}
                and P.same(row["before"], before_client14[row["path"]])
                and P.same(row["after"], nll_client14[row["path"]])
                and P.same(row["after"], {k: carrier[k] for k in ("blob_sha", "bytes", "sha256")})
                and type(row["operations"]) is list and row["operations"],
                "original NLL after identities bind actual intermediate input carriers")
        for operation in row["operations"]:
            require(type(operation) is dict
                    and set(operation) == {"kind", "before", "after"}
                    and type(operation["before"]) is str
                    and type(operation["after"]) is str
                    and operation["after"]
                    and operation["kind"] in (
                        "unique-complete-literal",
                        "append-original-donor-body-to-current-EOF")
                    and ((operation["kind"] == "unique-complete-literal"
                          and operation["before"] and operation["before"] != operation["after"])
                         or (operation["kind"] == "append-original-donor-body-to-current-EOF"
                             and operation["before"] == "")),
                    "complete fixed literal operations, including exact EOF appends")
    unchanged = sorted(set(before_client14) - set(changed))
    require(len(unchanged) == 11
            and all(P.same(before_client14[name], nll_client14[name]) for name in unchanged)
            and sorted(name for name in before_client14
                       if not P.same(before_client14[name], nll_client14[name])) == sorted(changed),
            "all eleven complete current files outside the original NLL operation stay unchanged")
    require(attribute["schema"]
                == "heptatorch.current4403.requires-grad-attribute.complete-source-derivation.v1"
            and manifest["schema"]
                == "heptatorch.current4403.requires-grad-attribute.client14-source-component.v1"
            and P.same(attribute["client14"]["manifest"], manifest_pin)
            and attribute["client14"]["count"] == 14
            and attribute["client14"]["changed"] == [tensor]
            and manifest["before_client14_count"] == manifest["after_client14_count"] == 14
            and manifest["source_qualification"] is False
            and manifest["runtime_qualification"] is False
            and manifest["numerical_qualification"] is False,
            "fixed attribute component and exact complete client14 manifest")
    manifest_rows = manifest["clients"]
    require(type(manifest_rows) is list and len(manifest_rows) == 14
            and [row["logical_path"] for row in manifest_rows] == sorted(nll_client14),
            "every attribute manifest logical path appears exactly once")
    for row in manifest_rows:
        name = row["logical_path"]
        for role in ("source", "before", "after"):
            complete_pin(row[role])
        require(P.same({k: row["source"][k] for k in ("blob_sha", "bytes", "sha256")},
                       nll_client14[name])
                and P.same({k: row["before"][k] for k in ("blob_sha", "bytes", "sha256")},
                           nll_client14[name])
                and P.same({k: row["after"][k] for k in ("blob_sha", "bytes", "sha256")},
                           after_client14[name])
                and row["body_changed"] is (name == tensor),
                "whole NLL current14 is the attribute before, and exact manifest after is final14")
    attribute_unchanged = sorted(set(nll_client14) - {tensor})
    require(len(attribute_unchanged) == 13
            and attribute["client14"]["unchanged"] == attribute_unchanged
            and all(P.same(nll_client14[name], after_client14[name]) for name in attribute_unchanged)
            and sorted(name for name in nll_client14
                       if not P.same(nll_client14[name], after_client14[name])) == [tensor]
            and sum(pin["bytes"] for pin in nll_client14.values())
                == attribute["client14"]["before_bytes"] == manifest["before_client14_bytes"]
            and sum(pin["bytes"] for pin in after_client14.values())
                == attribute["client14"]["after_bytes"] == manifest["after_client14_bytes"],
            "exactly one complete attribute client changes and thirteen whole siblings stay equal")
    edit = attribute["exact_client_edit"]
    complete_pin(edit["source_before"])
    complete_pin(edit["after"])
    require(edit["logical_path"] == tensor
            and P.same(edit["source_before"], KNOWN["nll_intermediate_tensor"])
            and P.same({k: edit["after"][k] for k in ("blob_sha", "bytes", "sha256")},
                       after_client14[tensor])
            and type(edit["unique_anchor"]) is str and edit["unique_anchor"]
            and edit["before_literal"] == ""
            and type(edit["after_literal"]) is str and edit["after_literal"]
            and len(edit["after_literal"].encode("utf-8")) == edit["inserted_bytes"] == 1584
            and type(edit["before_offset_utf8"]) is int
            and edit["before_offset_utf8"] == edit["after_offset_utf8"] == 34339
            and edit["complete_forward_identity_checked"] is True
            and edit["complete_inverse_identity_checked"] is True,
            "one fixed complete getter anchor followed by the exact 1584-byte attribute addition")
    attribute_operations = [dict(kind="unique-complete-literal",
                                 before=edit["unique_anchor"],
                                 after=edit["unique_anchor"] + edit["after_literal"])]
    before_source13 = {path: pin for path, pin in before["source82"].items()
                       if path.startswith("client/heptatorch/")}
    nll_source13 = {path: pin for path, pin in intermediate["source82"].items()
                    if path.startswith("client/heptatorch/")}
    after_source13 = {path: pin for path, pin in after_source82.items()
                      if path.startswith("client/heptatorch/")}
    require(len(before_source13) == len(nll_source13) == len(after_source13) == 13
            and set(before_source13) == set(nll_source13) == set(after_source13)
            and all(path == "client/heptatorch/" + Path(path).name for path in before_source13),
            "historical13, NLL13 and final13 retain the separate SOURCE domain")
    changed_source = ["client/" + name for name in changed]
    unchanged_source = sorted(set(before_source13) - set(changed_source))
    attribute_source_path = "client/" + tensor
    attribute_source_unchanged = sorted(set(nll_source13) - {attribute_source_path})
    require(len(unchanged_source) == 10
            and all(P.same(nll_source13["client/" + name], nll_client14[name]) for name in changed)
            and all(P.same(before_source13[path], nll_source13[path]) for path in unchanged_source)
            and len(attribute_source_unchanged) == 12
            and all(P.same(nll_source13[path], after_source13[path])
                    for path in attribute_source_unchanged)
            and P.same(after_source13[attribute_source_path], after_client14[tensor])
            and sorted(path for path in nll_source13
                       if not P.same(nll_source13[path], after_source13[path])) == [attribute_source_path],
            "three original NLL SOURCE replacements then only Tensor attribute replacement")
    for mapping in (before_client14, nll_client14, after_client14,
                    before_source13, nll_source13, after_source13):
        require(all(type(pin) is dict
                    and set(pin) == {"blob_sha", "bytes", "sha256"}
                    and type(pin["bytes"]) is int and pin["bytes"] >= 0
                    and type(pin["blob_sha"]) is str
                    and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"]) is not None
                    and type(pin["sha256"]) is str
                    and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]) is not None
                    for pin in mapping.values()),
                "each of the six complete client maps retains all three exact identity fields")
    before_manifest = before["source82"]["CLIENT_INPUTS.json"]
    nll_manifest = intermediate["source82"]["CLIENT_INPUTS.json"]
    after_manifest = after_source82["CLIENT_INPUTS.json"]
    for pin in (before_manifest, nll_manifest, after_manifest):
        require(type(pin) is dict and set(pin) == {"blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int and pin["bytes"] > 0,
                "all three complete CLIENT_INPUTS authorities are explicit")
    require(P.same(nll_manifest, {k: KNOWN["nll_intermediate_client_inputs"][k]
                                 for k in ("blob_sha", "bytes", "sha256")})
            and P.same(before["original14_limits"], component["original_fourteen_limits"])
            and P.same(before["original14_limits"], intermediate["original14_limits"])
            and P.same(before["original14_limits"],
                       attribute["future_production_boundary"]["original14_limits"])
            and component["original_case_population_changed"] is False
            and attribute["future_production_boundary"]["HIA_edits"] == []
            and attribute["future_production_boundary"]["no_new_runtime_qualification"] is True,
            "both client successions preserve original limits and qualification boundaries")
    return dict(
        schema="heptatorch.nll-and-attribute-client-succession.contract.v1",
        original4400_input=before_pin, nll_component_derivation=component_pin,
        nll_intermediate_source_input=intermediate_pin,
        attribute_component_derivation=attribute_pin, attribute_client_manifest=manifest_pin,
        before_client14=before_client14, nll_intermediate_client14=nll_client14,
        after_client14=after_client14,
        changed_current_paths=list(changed), unchanged_current_paths=unchanged,
        operations=[dict(path=row["path"], before=row["before"], after=row["after"],
                         operations=row["operations"]) for row in rows],
        nll_intermediate_input_carriers=carriers,
        attribute_operation=dict(path=tensor, before=nll_client14[tensor],
                                 after=after_client14[tensor], operations=attribute_operations,
                                 anchor=edit["unique_anchor"], addition=edit["after_literal"],
                                 insertion_offset_utf8=edit["before_offset_utf8"]),
        attribute_unchanged_current_paths=attribute_unchanged,
        before_source_client13=before_source13, nll_intermediate_source_client13=nll_source13,
        after_source_client13=after_source13,
        changed_source_paths=changed_source, unchanged_source_paths=unchanged_source,
        attribute_source_path=attribute_source_path,
        attribute_unchanged_source_paths=attribute_source_unchanged,
        before_client_inputs=before_manifest, nll_intermediate_client_inputs=nll_manifest,
        nll_intermediate_client_inputs_carrier=KNOWN["nll_intermediate_client_inputs"],
        after_client_inputs=after_manifest,
        intermediate_values_are_verified_input_derivations=True,
        intermediate_output_tree_claimed=False,
        original14_limits=before["original14_limits"],
        qualification_transferred=False)


def nll_apply_client_literals(raw, operations, *, reverse=False):
    """Apply every fixed byte literal in order, or its complete inverse."""
    require(type(raw) is bytes and type(operations) is list and type(reverse) is bool,
            "explicit whole bytes and exact literal direction")
    value = raw
    sequence = list(reversed(operations)) if reverse else operations
    for operation in sequence:
        before = operation["before"].encode("utf-8")
        after = operation["after"].encode("utf-8")
        if operation["kind"] == "append-original-donor-body-to-current-EOF":
            require(before == b"" and after, "exact nonempty fixed EOF addition")
            if reverse:
                require(value.endswith(after), "complete fixed addition is at actual EOF")
                value = value[:-len(after)]
            else:
                value = value + after
        else:
            require(operation["kind"] == "unique-complete-literal"
                    and before and after, "exact nonempty complete replacement")
            old, new = (after, before) if reverse else (before, after)
            require(value.count(old) == 1, "complete literal has one actual source occurrence")
            value = value.replace(old, new, 1)
    return value


def nll_expected_client_readback(contract, parent_output):
    """Canonical result shape, admitted only after the complete physical gates."""
    return dict(
        schema="heptatorch.nll-and-attribute-client-succession.readback.v1",
        status="PASS_COMPLETE_NLL_AND_ATTRIBUTE_CLIENT_SUCCESSION_READBACK",
        contract=contract,
        historical_current_client_root=str(parent_output / "nll-public-4400-history/shared-ua-entry/client14"),
        historical_source_client_root=str(parent_output / "nll-public-4400-history/shared-ua-entry/source82"),
        final_current_client_root=str(parent_output / "shared-ua-entry/client14"),
        final_source_client_root=str(parent_output / "shared-ua-entry/source82"),
        historical_current14_whole_read=True, final_current14_whole_read=True,
        original_NLL_three_intermediate_input_carriers_whole_read=True,
        original_NLL_three_current_file_forward_and_inverse_complete=True,
        original_NLL_eleven_other_current_files_byte_equal=True,
        attribute_current_tensor_forward_and_inverse_complete=True,
        attribute_thirteen_other_current_files_byte_equal=True,
        historical_source13_whole_read=True, final_source13_whole_read=True,
        original_NLL_three_source_replacements_equal_intermediate_current_bytes=True,
        original_NLL_ten_other_source_files_byte_equal=True,
        attribute_source_tensor_equal_final_current_bytes=True,
        attribute_twelve_other_source_files_byte_equal=True,
        three_CLIENT_INPUTS_complete_original13_schema=True,
        intermediate_CLIENT_INPUTS_input_carrier_whole_read=True,
        intermediate_values_are_verified_input_derivations=True,
        intermediate_output_tree_claimed=False,
        no_historical_value_relabelled=True,
        native_executed=False, numerical_qualification=False,
        qualification_transferred=False)


def nll_read_client_succession(repository, old_M, P, custody, contract, parent_output,
                              final_sources, final_clients):
    """Verify physical historical/final trees and complete NLL intermediate inputs."""
    before_root = parent_output / "nll-public-4400-history/shared-ua-entry/client14"
    source_before_root = parent_output / "nll-public-4400-history/shared-ua-entry/source82"
    before_clients = old_M.whole_tree(P, custody, before_root, contract["before_client14"])
    require(set(final_clients) == set(contract["after_client14"])
            and all(identity(raw) == contract["after_client14"][path]
                    for path, raw in final_clients.items()),
            "entire actual final current14 tree retains every complete identity")
    nll_clients = dict(before_clients)
    for row in contract["operations"]:
        path = row["path"]
        pin = contract["nll_intermediate_input_carriers"][path]
        before = before_clients[path]
        intermediate = custody.read(repository / pin["path"], pin, 4 << 20)
        require(identity(before) == row["before"] and identity(intermediate) == row["after"]
                and nll_apply_client_literals(before, row["operations"]) == intermediate
                and nll_apply_client_literals(intermediate, row["operations"], reverse=True) == before,
                "each original NLL client forwards and inverses to its actual complete intermediate input")
        nll_clients[path] = intermediate
    require(set(nll_clients) == set(contract["nll_intermediate_client14"])
            and all(identity(raw) == contract["nll_intermediate_client14"][path]
                    for path, raw in nll_clients.items())
            and all(before_clients[path] == nll_clients[path]
                    for path in contract["unchanged_current_paths"]),
            "all fourteen intermediate identities and eleven unchanged current bytes")
    row = contract["attribute_operation"]
    path = row["path"]
    intermediate, after = nll_clients[path], final_clients[path]
    anchor, addition = row["anchor"].encode("utf-8"), row["addition"].encode("utf-8")
    require(intermediate.count(anchor) == 1 and intermediate.count(addition) == 0
            and intermediate.index(anchor) + len(anchor) == row["insertion_offset_utf8"]
            and len(addition) == 1584 and after.count(addition) == 1
            and identity(intermediate) == row["before"] and identity(after) == row["after"]
            and nll_apply_client_literals(intermediate, row["operations"]) == after
            and nll_apply_client_literals(after, row["operations"], reverse=True) == intermediate
            and all(nll_clients[name] == final_clients[name]
                    for name in contract["attribute_unchanged_current_paths"]),
            "exact attribute Tensor forward/inverse and thirteen complete unchanged siblings")
    before_source13, after_source13 = {}, {}
    for path, expected in sorted(contract["before_source_client13"].items()):
        before = custody.read(source_before_root / path, expected)
        after = final_sources[path]
        require(identity(before) == expected
                and identity(after) == contract["after_source_client13"][path],
                "complete actual historical and final SOURCE client identities")
        before_source13[path] = before
        after_source13[path] = after
    nll_source13 = dict(before_source13)
    for name in contract["changed_current_paths"]:
        nll_source13["client/" + name] = nll_clients[name]
    require(set(nll_source13) == set(contract["nll_intermediate_source_client13"])
            and all(identity(raw) == contract["nll_intermediate_source_client13"][path]
                    for path, raw in nll_source13.items())
            and all(before_source13[path] == nll_source13[path]
                    for path in contract["unchanged_source_paths"])
            and all(nll_source13[path] == after_source13[path]
                    for path in contract["attribute_unchanged_source_paths"])
            and after_source13[contract["attribute_source_path"]]
                == final_clients[contract["attribute_operation"]["path"]]
            and all(after_source13["client/" + name] == final_clients[name]
                    for name in contract["changed_current_paths"]),
            "original NLL SOURCE13 then one attribute replacement, with both unchanged domains complete")
    before_manifest_raw = custody.read(source_before_root / "CLIENT_INPUTS.json",
                                       contract["before_client_inputs"])
    pin = contract["nll_intermediate_client_inputs_carrier"]
    nll_manifest_raw = custody.read(repository / pin["path"], pin, 4 << 20)
    after_manifest_raw = final_sources["CLIENT_INPUTS.json"]
    require(identity(nll_manifest_raw) == contract["nll_intermediate_client_inputs"]
            and identity(after_manifest_raw) == contract["after_client_inputs"],
            "whole original NLL input manifest and whole actual final CLIENT_INPUTS identities")
    for raw, source_map in (
            (before_manifest_raw, contract["before_source_client13"]),
            (nll_manifest_raw, contract["nll_intermediate_source_client13"]),
            (after_manifest_raw, contract["after_source_client13"])):
        manifest = P.decode(raw)
        expected = {Path(path).name: dict(bytes=pin["bytes"], sha256=pin["sha256"])
                    for path, pin in source_map.items()}
        require(type(manifest) is dict and len(manifest) == 13
                and P.same(manifest, expected)
                and all(type(pin) is dict and set(pin) == {"bytes", "sha256"}
                        for pin in manifest.values()),
                "each whole CLIENT_INPUTS retains thirteen basename keys and original two-field values")
    custody.stable()
    return nll_expected_client_readback(contract, parent_output)

def source_contract(repository, old_M, old_binding, batch, batch_binding, O, I):
    require_bound()
    old = old_binding[2]
    P, custody = old[2], old[11]

    def fixed(role):
        pin = FINAL_SOURCE[role]
        return P.decode(custody.read(repository / pin["path"], pin, 4 << 20))

    final_I, D, ready = fixed("input"), fixed("derivation"), fixed("ready")
    require(P.same(final_I, batch_binding[4][8][2][4])
            and P.same(final_I["program"], FINAL_SOURCE["program"])
            and P.same(final_I["derivation"], FINAL_SOURCE["derivation"])
            and P.same(ready["program"], FINAL_SOURCE["program"])
            and P.same(ready["input"], FINAL_SOURCE["input"])
            and P.same(ready["derivation"], FINAL_SOURCE["derivation"])
            and P.same(D["program"], FINAL_SOURCE["program"]),
            "whole final producer, input, derivation and READY agree")
    before, after = I["source82_before"], I["source82_after"]
    before_source_input = batch_binding[4][8][2][3][4]
    client_contract = nll_client_contract(
        repository, P, custody, before_source_input["client14"], I["client14"], before,
        before_source_input=before_source_input)
    require(type(before) is dict and type(after) is dict
            and len(before) == len(after) == 82 and set(before) == set(after)
            and P.same(before, final_I["source82"])
            and P.same(before, D["source82_after"])
            and P.same(I["client14"], final_I["client14"])
            and P.same(client_contract["before_client14"], old_binding[3]["client14"])
            and P.same(client_contract["after_client14"], I["client14"])
            and len(I["client14"]) == 14,
            "actual final82, complete historical4400 client14 and exact NLL successor14")
    for mapping in (before, after, I["client14"]):
        require(all(type(pin) is dict
                    and set(pin) == {"blob_sha", "bytes", "sha256"}
                    and type(pin["bytes"]) is int and pin["bytes"] >= 0
                    for pin in mapping.values()),
                "all source and client identities retain all three fields")
    require(sorted(name for name in before if not P.same(before[name], after[name]))
                == [BUILDER]
            and before[BUILDER] == {key: old_M.FIXED["builder_before"][key]
                                   for key in ("blob_sha", "bytes", "sha256")}
            and after[BUILDER] == {key: old_M.FIXED["builder_after"][key]
                                  for key in ("blob_sha", "bytes", "sha256")},
            "exactly one complete builder substitution75f-to05c")
    require(P.same(I["source_runtime"], before[RUNTIME])
            and P.same(before[RUNTIME], after[RUNTIME])
            and P.same(I["source_runtime"], final_I["source_runtime"])
            and P.same(I["source_runtime"], D["after_runtime"])
            and P.same(I["source_runtime"], ready["after_runtime"])
            and P.same(I["original14_limits"], final_I["original14_limits"])
            and P.same(I["original14_limits"], D["original14_limits"])
            and P.same(I["original14_limits"], ready["original14_limits"]),
            "entire final aggregate and original limits across sealed authorities")
    census = lookup_census(D, I["final_census_paths"])
    require(P.same(census, I["final_census"])
            and I["manifest_runtime"]["functions"] == census["functions"]
            and I["manifest_runtime"]["blocks"] == census["blocks"]
            and I["manifest_runtime"]["instructions"] == census["instructions"]
            and I["manifest_runtime"]["path"] == "runtime.hepta"
            and I["manifest_runtime"]["sha256"] == I["source_runtime"]["sha256"],
            "final counts come only from sealed final derivation and exact manifest")
    pin = ORIGINAL_OBJECT_INPUT
    OI = P.decode(custody.read(repository / pin["path"], pin, 4 << 20))
    require(OI["schema"] == O.INPUT_SCHEMA
            and P.same(OI["program"], KNOWN["original_object_helper"])
            and P.same(OI["original_contract"], O.CONTRACT)
            and P.same(OI["source_input"], FINAL_SOURCE["input"])
            and P.same(OI["source_derivation"], FINAL_SOURCE["derivation"])
            and P.same(OI["source_ready"], FINAL_SOURCE["ready"])
            and P.same(OI["source82"], before)
            and P.same(OI["manifest_runtime"], I["manifest_runtime"])
            and P.same(OI["original14_limits"], I["original14_limits"])
            and OI["qualification_transferred"] is False,
            "object input names the true final shared-UA authority, never M or pure")
    require(len({pin["path"] for pin in (
                I["program"], ORIGINAL_OBJECT_INPUT,
                FINAL_SOURCE["input"], FINAL_SOURCE["derivation"],
                FINAL_SOURCE["ready"])}) == 5,
            "separate noncircular producer, final authority and object input files")
    return final_I, D, ready, OI


def parent_source(repository, old_M, old_binding, batch, batch_binding, O, I,
                  parent_output):
    require_bound()
    Q, old = old_binding[1], old_binding[2]
    P, custody = old[2], old[11]
    before_source_input = batch_binding[4][8][2][3][4]
    client_contract = nll_client_contract(
        repository, P, custody, before_source_input["client14"], I["client14"],
        I["source82_before"], before_source_input=before_source_input)
    original = Q.source_state(*old[:13], parent_output, *old[13:])
    require(P.same(original["source82"], old_binding[3]["source82_before"])
            and P.same(original["complete_merged_client14"], old_binding[3]["client14"])
            and P.same(original["complete_merged_client14"], client_contract["before_client14"]),
            "complete unchanged original Conv Q.source_state is retained")
    batch_read = batch.read_source(batch_binding, parent_output,
                                   parent_output / "source-cascade")
    require(batch_read["status"] == batch.READ_STATUS
            and batch_read["independent_batch_report_recomputed"] is True,
            "actual independent whole nine-stage batch read, not its saved-run status")
    final_read = batch.checked_read(batch_binding, parent_output,
                                    parent_output / "source-cascade", 8)
    row = batch_binding[4][8][0]
    require(final_read["status"] == row["read_status"]
            and final_read["profile"] == I["source_profile"]
            and final_read["public_source_merge_complete"] is True,
            "original final checked_read(index8) is independently complete")
    for result in (batch_read, final_read):
        require(all(result[key] is False for key in (
                    "native_executed", "Torch_executed", "numerical_qualification",
                    "compatibility_qualification", "qualification_transferred")),
                "neither complete parent read transfers execution qualification")
    for name, result in (("source-cascade", batch_read), ("shared-ua-entry", final_read)):
        report_raw = custody.read(parent_output / name / "REPORT.json", limit=64 << 20)
        require(report_raw == batch_binding[1].encode(result["report"]["value"])
                and P.same(P.decode(report_raw), result["report"]["value"]),
                "whole exact parent report retained in this custody")
    final_value = final_read["report"]["value"]
    require(P.same(final_value["source_runtime"], I["source_runtime"])
            and P.same(final_value["whole_client14"], I["client14"])
            and final_value["source82_count"] == 82
            and final_value["client14_count"] == 14
            and final_value["cold_build_executed"] is False,
            "actual final report agrees with complete SOURCE authority")
    source = parent_output / "shared-ua-entry/source82"
    client = parent_output / "shared-ua-entry/client14"
    originals = old_M.whole_tree(P, custody, source, I["source82_before"])
    clients = old_M.whole_tree(P, custody, client, I["client14"])
    client_readback = nll_read_client_succession(
        repository, old_M, P, custody, client_contract, parent_output, originals, clients)
    require(batch_read["report"]["value"]["final_source_root"] == str(source)
            and batch_read["report"]["value"]["final_client_root"] == str(client),
            "batch and actual final physical roots are identical")
    return original, batch_read, final_read, source, client, originals, clients, client_readback


def calculate(repository, old_M, old_binding, batch, batch_binding, O, I,
              input_fact, parent_output, output):
    require_bound()
    Q, old = old_binding[1], old_binding[2]
    P, R, custody = old[2], old[5], old[11]
    parent_output, output = old_M.paths(
        P, repository, old[1], parent_output, output)
    final_I, final_D, final_ready, object_input = source_contract(
        repository, old_M, old_binding, batch, batch_binding, O, I)
    original, batch_read, final_read, original_root, client_root, originals, clients, client_readback = (
        parent_source(repository, old_M, old_binding, batch, batch_binding,
                      O, I, parent_output))
    recovery_state = original["complete_original4395_SOURCE_state"]
    recovery_terminals = recovery_state["original_recovery_terminals"]
    require(P.same(I["recovery_provider"], RECOVERY_PROVIDER)
            and P.same(P.input["program"], RECOVERY_PROVIDER["program"])
            and P.same(P.input["driver"], RECOVERY_PROVIDER["driver"])
            and recovery_terminals["schema"]
                == "heptatorch.retained-r46.archive-selected-terminals.v1"
            and recovery_terminals["old_restore_process_required"] is False
            and recovery_terminals["old_restore_PASS_reused"] is False
            and recovery_terminals["old5771_physical_contract_claimed"] is False
            and recovery_terminals["qualification_transferred"] is False
            and len(recovery_state["original_recovery_selected"]) == 86,
            "explicit archive-selected recovery, complete current86 and no old5771 physical PASS")
    recovery_provider_admission = dict(
        schema="heptatorch.main64.archive-recovery-provider.admission.v1",
        authorities=RECOVERY_PROVIDER, count_root=str(parent_output),
        source_selection_schema="heptatorch.retained-r46.archive-selected-output-report.v1",
        archive_schema="heptatorch.retained-r46.archive-backed-custody.v1",
        terminal_schema=recovery_terminals["schema"],
        original_utility_modified=False, original_SOURCE_consumers_modified=False,
        original_PI_RI_modified=False, old5771_physical_contract_claimed=False,
        old_restore_PASS_reused=False, qualification_transferred=False,
        complete_selected_report=recovery_state["original_recovery_report"],
        complete_driver_readback=recovery_terminals["complete_driver_readback"],
        complete_archive_report=recovery_terminals["archive_custody_report"],
        current_selected_physical_count=len(recovery_state["original_recovery_selected"]))
    wanted = sorted("source82/" + name for name in I["source82_after"])
    require(P.inventory(output) in (wanted, sorted(wanted + [REPORT])),
            "only complete observing source82 and its optional saved admission")
    source = output / "source82"
    observing = old_M.whole_tree(P, custody, source, I["source82_after"])
    driver_D = old_M.driver_contract(
        repository, P, custody, originals[BUILDER], observing[BUILDER])
    require(all(observing[name] == originals[name]
                for name in originals if name != BUILDER),
            "all81 non-builder files equal the actual final physical SOURCE")
    A = old[14][3][3][1]
    custody.read(Path(A.__file__).resolve(strict=True), old_M.FIXED["adamw_helpers"])
    B0 = module(originals[BUILDER], original_root / BUILDER,
                "final_original_physical_builder")
    B1 = module(observing[BUILDER], source / BUILDER,
                "final_observing_physical_builder")
    require(B0.ROOT == original_root and B1.ROOT == source
            and P.same(B0.LIMITS, I["original14_limits"])
            and P.same(B1.LIMITS, I["original14_limits"])
            and B0.COMPILER == B1.COMPILER == I["compiler"]["sha256"]
            and B0.LINKER == B1.LINKER == I["linker"]["sha256"]
            and B0.INSPECTOR == B1.INSPECTOR
                == old_M.FIXED["stack_inspector"]["sha256"],
            "both actual builder roots, tools, inspector and original14 limits")
    inspector_pin = old_M.FIXED["stack_inspector"]
    inspector = custody.read(repository / inspector_pin["path"], inspector_pin)
    require(originals[INSPECTOR] == observing[INSPECTOR] == inspector
            and B1.ROOT / INSPECTOR == source / INSPECTOR,
            "the original complete inspector resides at the actual observing root")
    raw0, units0, summary0, external0 = A.check_sources(
        B0, R, original_root, originals)
    raw1, units1, summary1, external1 = A.check_sources(
        B1, R, source, observing)
    require(raw0 == raw1 == observing[RUNTIME]
            and identity(raw1) == I["source_runtime"]
            and P.same(summary0, summary1) and P.same(units0, units1)
            and len(units0) == len(units1) == 64 and external0 == external1
            and summary1["functions"] == summary1["complete_core_bodies_matched"],
            "both whole physical SOURCE gates, complete aggregate and every unit ABI/body")
    census = dict(functions=summary1["functions"], blocks=summary1["blocks"],
                  instructions=summary1["instructions"], units=summary1["units_planned"],
                  external_calls=external1)
    require(P.same(census, I["final_census"])
            and P.same(census, lookup_census(final_D, I["final_census_paths"])),
            "physical final counts match the sealed final derivation, never Conv counts")
    require(originals[MANIFEST] == observing[MANIFEST],
            "whole original and observing manifest bytes are identical")
    manifest = P.decode(observing[MANIFEST])
    require(len(manifest["units"]) == 64
            and P.same(manifest["runtime"], I["manifest_runtime"]),
            "actual final64 manifest and complete runtime record")
    admission = O.admit_original_object_domain(
        custody, repository, original_root,
        repository / ORIGINAL_OBJECT_INPUT["path"], ORIGINAL_OBJECT_INPUT["sha256"])
    require(admission["status"] == "PASS_COMPLETE_PHYSICAL_ORIGINAL_OBJECT_DOMAIN_READ"
            and admission["candidate_root"] == str(original_root)
            and P.same(admission["source82"], I["source82_before"])
            and admission["physical_source82_whole_read"] is True
            and admission["physical_unit64_whole_read"] is True
            and admission["original_contract_whole_read"] is True
            and admission["admission_must_be_saved_before_first_cold"] is True
            and admission["cold_processes_required_per_build"] == 65
            and admission["whole_products_required_per_build"] == 68
            and admission["two_independent_cold_builds_required"] is True
            and admission["qualification_transferred"] is False,
            "real final shared-UA authority is fully admitted before any cold")
    original_contract = P.decode(custody.read(
        repository / O.CONTRACT["path"], O.CONTRACT, 4 << 20))
    domain = O.derive_domain(original_contract, I["source82_after"], manifest)
    require(P.same(domain, admission["domain"])
            and P.same(domain["original14_limits"], I["original14_limits"])
            and P.same(domain["original_compiler"], I["compiler"])
            and P.same(domain["original_linker"], I["linker"])
            and domain["counts"]["omitted_original_units"] == 0
            and domain["all_eligible_original_object_gates_retained"] is True,
            "complete original-object domain transfers only through exact physical equality")
    unit_facts = [
        dict(unit=unit, source=I["source82_after"][SOURCE + unit["path"]])
        for unit, _, _ in units1]
    selected = {str(repository / pin["path"]) for pin in I["files"]}
    selected.add(input_fact["path"])
    selected.update(str(original_root / name) for name in originals)
    selected.update(str(source / name) for name in observing)
    selected.update(str(client_root / name) for name in clients)
    selected.update(str(parent_output / "conv/source82" / name)
                    for name in old_binding[3]["source82_before"])
    selected.update(str(parent_output / "conv/client14" / name)
                    for name in old_binding[3]["client14"])
    selected.update(str(parent_output / name / "REPORT.json")
                    for name in ("source-cascade", "shared-ua-entry"))
    historical_root = parent_output / "nll-public-4400-history/shared-ua-entry"
    selected.update(str(historical_root / "client14" / name)
                    for name in client_readback["contract"]["before_client14"])
    selected.update(str(historical_root / "source82" / name)
                    for name in client_readback["contract"]["before_source_client13"])
    selected.add(str(historical_root / "source82/CLIENT_INPUTS.json"))
    custody.stable()
    facts = {path: custody.files[path] for path in sorted(selected)}
    return dict(
        schema="heptatorch.main64-final-observing-source.admission.v1",
        status="PASS_COMPLETE_FINAL_OBSERVING_SOURCE_ADMISSION",
        profile=PROFILE, source_profile=I["source_profile"],
        build_driver_variant=VARIANT, program=I["program"], input_fact=input_fact,
        original_source_state=original,
        archive_recovery_provider=recovery_provider_admission,
        complete_independent_batch_readback=batch_read,
        complete_final_SOURCE=final_read,
        original_source_root=str(original_root), observing_source_root=str(source),
        original_client_root=str(client_root),
        source82_before=I["source82_before"], source82_after=I["source82_after"],
        whole_client14=I["client14"], client14_succession=client_readback,
        source82_changed=[BUILDER], source82_unchanged=81,
        original14_limits=I["original14_limits"],
        compiler=I["compiler"], linker=I["linker"],
        retained_commit=I["retained_commit"], retained_tree=I["retained_tree"],
        retained_files=I["retained_files"],
        final_authority=FINAL_SOURCE, original_object_input=ORIGINAL_OBJECT_INPUT,
        complete_driver_derivation=driver_D,
        inspector=dict(path=str(source / INSPECTOR), identity=identity(inspector)),
        source_checks=dict(
            summary=summary1, external_calls=external1, census=census,
            final_census_paths=I["final_census_paths"], units=unit_facts,
            both_physical_SOURCE_gates=True, whole_runtime_equal=True,
            all64_unit_bodies_and_ABIs_equal=True, whole_manifest_equal=True),
        original_object_admission=admission, original_object_domain=domain,
        original_object_names=sorted(domain["unchanged_original_objects"]),
        object_domain_transfer=dict(
            admission_root=str(original_root), observing_root=str(source),
            source82_before=I["source82_before"], source82_after=I["source82_after"],
            changed_paths=[BUILDER], unchanged_file_count=81,
            whole_manifest_equal=True, all64_units_equal=True,
            complete_domain_equal=True, helper_invoked_on_observing_root=False,
            pure_authority_substituted=False, qualification_transferred=False),
        original_before_cold_contract=dict(
            stages=list(Q.STAGES), parent_scope=str(parent_output),
            guarded_in_run_before_and_after_materialization=True,
            guarded_immediately_before_exclusive_admission_write=True,
            complete_object_admission_embedded_before_first_cold=True,
            later_read_reasserts_cold_absence=False,
            future_caller_must_complete_run_then_read_before_first_cold=True),
        complete_selected_physical_facts=facts,
        source82_count=82, client14_count=14,
        source_only=True, compiler_executed=False, linker_executed=False,
        native_executed=False, Torch_executed=False,
        numerical_qualification=False, compatibility_qualification=False,
        qualification_transferred=False, original_Q_modified=False,
        original_batch_or_SOURCE_stages_modified=False)


def run_source(repository, old_M, old_binding, batch, batch_binding, O, I,
               input_fact, parent_output, output):
    require_bound()
    Q, old = old_binding[1], old_binding[2]
    P, custody = old[2], old[11]
    parent_output, output = old_M.paths(
        P, repository, old[1], parent_output, output)
    old_M.before_cold(Q, parent_output)
    require(not output.exists() and not output.is_symlink(), "fresh final observing output")
    parent_source(repository, old_M, old_binding, batch, batch_binding, O, I, parent_output)
    output.mkdir(mode=0o700)
    value = None
    try:
        source = output / "source82"
        for name, pin in sorted(I["source82_before"].items()):
            raw = custody.read(parent_output / "shared-ua-entry/source82" / name, pin, 64 << 20)
            if name == BUILDER:
                pin = old_M.FIXED["builder_after"]
                raw = custody.read(repository / pin["path"], pin)
            P.put(P.relative(source, name), raw)
        value = calculate(repository, old_M, old_binding, batch, batch_binding,
                          O, I, input_fact, parent_output, output)
        old_M.before_cold(Q, parent_output)
        P.put(output / REPORT, P.encode(value))
        result = read_source(repository, old_M, old_binding, batch, batch_binding,
                             O, I, input_fact, parent_output, output)
        old_M.before_cold(Q, parent_output)
        return result
    except BaseException as exc:
        try:
            failure = dict(
                schema="heptatorch.main64-final-observing-source.failure.v1",
                status="FAIL_COMPLETE_FINAL_SOURCE_ADMISSION",
                exception_type=type(exc).__name__, message=str(exc),
                complete_calculated_admission_if_available=value,
                compiler_or_linker_started_by_this_component=False,
                original_link_exit_or_streams_substituted=False)
            if not (output / "FAILURE.json").exists():
                P.put(output / "FAILURE.json", P.encode(failure))
        except BaseException as retention_error:
            if hasattr(exc, "add_note"):
                exc.add_note("failure evidence retention: " + repr(retention_error))
        raise


def read_source(repository, old_M, old_binding, batch, batch_binding, O, I,
                input_fact, parent_output, output):
    require_bound()
    old = old_binding[2]
    P, custody = old[2], old[11]
    parent_output, output = old_M.paths(
        P, repository, old[1], parent_output, output)
    saved = custody.read(output / REPORT, limit=64 << 20)
    value = P.decode(saved)
    complete = calculate(repository, old_M, old_binding, batch, batch_binding,
                         O, I, input_fact, parent_output, output)
    require(P.same(value, complete) and saved == P.encode(complete),
            "independent complete final observing SOURCE admission byte/value readback")
    return dict(
        status="PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK",
        profile=PROFILE, source_profile=I["source_profile"], build_driver_variant=VARIANT,
        report=dict(fact=custody.files[str(output / REPORT)], value=value),
        source_root=str(output / "source82"), source82=I["source82_after"],
        client_root=str(parent_output / "shared-ua-entry/client14"),
        whole_client14=I["client14"],
        client14_succession=value["client14_succession"],
        original_source_state=value["original_source_state"],
        complete_final_SOURCE=value["complete_final_SOURCE"],
        final_candidate=dict(
            summary=value["source_checks"]["summary"],
            after_source82=I["source82_after"],
            external_call_sites=value["source_checks"]["external_calls"]),
        original_object_names=value["original_object_names"],
        original_object_domain=value["original_object_domain"],
        original_object_admission=value["original_object_admission"],
        object_domain_transfer=value["object_domain_transfer"],
        source_only=True, compiler_executed=False, linker_executed=False,
        native_executed=False, Torch_executed=False,
        numerical_qualification=False, compatibility_qualification=False,
        qualification_transferred=False, original_Q_modified=False,
        original_batch_or_SOURCE_stages_modified=False)
