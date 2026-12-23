"""Pure admission of a future actual Integral01 cold build, no child execution.

The caller supplies a separately frozen complete actual binding. No placeholder
is executable. Every emitted byte, original process stream and linked object is
read; the 696 -> 699 inverse is recomputed independently of the build's status.
"""
import json
from pathlib import Path, PurePosixPath
import re
import struct
from admit_reference24 import file_bytes, require, sha

SOURCE = "afd54444849ed10f7b4af53231c9db6542854b70f33e3927f8b05dfbb23ed1e3"
REPORT = "22abfcdde8279a02cbebb4848fe7c5f69a45ddf71ba24f1442894069c1c7036d"
INVERSE = "be4874ccc4456d5aa26ff27ab09f080950533af0f4139fe2d6fe52072e60ed42"
PARENT = "be841bf3468b4ce6ce66daead602d540839dadb1f8ceca2fd3b5940ff2e6d545"
PARENT_IMAGE = "cff287705bc2c9cfc9eb53f0c3f68b287c30e6e93c2b44cfe8954047fc386234"
PARENT_BUILD = "b2d9dd9eff9b9f1887a9d3268fe5692024b65804e73bd319539ce9644df3ea6f"
PARENT_EMISSION = "c545a70923207f90cb9cce9054c4fa8f5ade9d960a71cc7f45c8d1a763b759fa"
AUTHOR_MANIFEST = "cbdb6b7331f1d4f4cf2e1d88cb9306cc17875d9051feca47c958646f04dec6a6"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16"
RNG = "a3fa507339b40435285dc1fa65e3cd519b6a0921a4c93bccf6ea834bb24763a3"
OWNERS = "9c02b75c44eee8459c476049f4d9ebe10935d9d9ed8b27f5842c699f8e6a0884"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 sum_integral_runtime\n"
COUNTS = {"functions":699, "blocks":9300, "instructions":33297, "units":14}
AUTHORS = {"sum_integral.py", "sum_integral_command.py", "sum_integral_overlay.py",
           "authoring_support.py", "parent_emitter.py", "emit_source.py"}
MODIFIED = {"to_command", "init_state", "state_header", "so_state_init", "so_state_header"}
ADDED = {"si_plan", "si_sum_integral", "si_dispatch_sum"}
FUNCTIONS = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)

def split_functions(raw):
    matches = FUNCTIONS.findall(raw)
    result = {name.decode(): body for body, name in matches}
    require(len(matches) == len(result) and result, "unique-nonempty-HIA-function-set")
    return result

def exact_pin(pin, inputs, label):
    require(isinstance(pin,dict) and set(pin)=={"path","bytes","sha256","mode"} and
            isinstance(pin["path"],str) and re.fullmatch("[0-9a-f]{64}",pin["sha256"]) is not None and
            type(pin["bytes"]) is int and pin["bytes"] >= 0 and type(pin["mode"]) is int,
            "real-complete-file-pin-required",label=label)
    raw, record = file_bytes(pin["path"],pin["sha256"],inputs)
    require(record == pin,"original-file-bytes-size-mode",label=label)
    return raw

def relative_name(name):
    rel = PurePosixPath(name)
    require(isinstance(name,str) and not rel.is_absolute() and ".." not in rel.parts and
            rel.as_posix()==name and name not in ("","."),"safe-relative-member",name=name)
    return rel

def manifest_members(manifest, root, inputs, label):
    rows = manifest["files"]
    if isinstance(rows,dict):
        pairs = list(rows.items())
    else:
        require(isinstance(rows,list),"manifest-files-map-or-explicit-list",label=label)
        pairs = [(row["path"],{k:row[k] for k in ("bytes","sha256","mode")}) for row in rows]
    require(len(pairs) == len({name for name,_ in pairs}),"unique-manifest-members",label=label)
    result = {}
    for name,pin in pairs:
        relative_name(name)
        require(set(pin)=={"bytes","sha256","mode"},"member-metadata-fields",name=name,label=label)
        full = {"path":str((root/name).resolve()),**pin}
        result[name] = exact_pin(full,inputs,label+"/"+name)
    return result

def admitted_integral_transition(runtime, parent_raw, members):
    bodies, parent = split_functions(runtime), split_functions(parent_raw)
    require(HEADER+b"".join(bodies.values()) == runtime and len(bodies)==699,
            "entire-integral-runtime-no-extra-text")
    parent_header = parent_raw[:parent_raw.index(b"fn ")]
    require(parent_header+b"".join(parent.values())==parent_raw and len(parent)==696,
            "entire-real-696-parent")
    changed = [name for name in parent if bodies.get(name)!=parent[name]]
    added = [name for name in bodies if name not in parent]
    unchanged = [name for name in parent if bodies.get(name)==parent[name]]
    require(set(parent)<=set(bodies) and set(changed)==MODIFIED and set(added)==ADDED and
            len(unchanged)==691 and list(bodies)[:696]==list(parent),
            "exact691-5-3-transition-and-order")
    inverse_raw = members["sum03-to-integral01-body-inverse.json"]
    require(sha(inverse_raw)==INVERSE,"actual-entire-runtime-inverse-pin")
    inverse = json.loads(inverse_raw)
    fixed = {"schema":"heptatorch.sum-integral.whole-runtime-inverse.v1",
        "parent_source_sha256":PARENT,"child_source_sha256":SOURCE,
        "parent_header":parent_header.decode(),"child_header":HEADER.decode(),
        "parent_function_order":list(parent),"child_function_order":list(bodies),
        "whole_forward_exact":True,"whole_inverse_exact":True,
        "old_count":696,"current_count":699,"unchanged_count":691,"modified_count":5,"added_count":3}
    for name,value in fixed.items():
        require(inverse[name]==value and type(inverse[name]) is type(value),
                "whole-runtime-inverse-field",name=name)
    wanted_changed = [{"name":name,"before_sha256":sha(parent[name]),"after_sha256":sha(bodies[name]),
                       "before_body":parent[name].decode(),"after_body":bodies[name].decode()}
                      for name in changed]
    wanted_added = [{"name":name,"sha256":sha(bodies[name]),"body":bodies[name].decode()} for name in added]
    wanted_unchanged = [{"name":name,"sha256":sha(parent[name])} for name in unchanged]
    require(inverse["changed_functions"]==wanted_changed and inverse["added_functions"]==wanted_added and
            inverse["unchanged_functions"]==wanted_unchanged,"entire-inverse-body-records-no-summary")
    forward = dict(parent)
    restored = dict(bodies)
    for item in inverse["changed_functions"]:
        require(forward[item["name"]]==item["before_body"].encode() and
                restored[item["name"]]==item["after_body"].encode(),"original-body-replacement")
        forward[item["name"]] = item["after_body"].encode()
        restored[item["name"]] = item["before_body"].encode()
    for item in inverse["added_functions"]:
        require(item["name"] not in forward,"new-function-not-overwrite")
        forward[item["name"]] = item["body"].encode()
        del restored[item["name"]]
    require(HEADER+b"".join(forward.values()) == runtime and
            parent_header+b"".join(restored[name] for name in parent)==parent_raw,
            "full-forward-and-reverse-runtime-original-bytes")
    fragment = split_functions(members["sum-integral-fragment.hepta"])
    require(set(fragment)==ADDED|{"to_command"} and
            all(bodies[name]==body for name,body in fragment.items()),"complete-emitted-new-fragment")
    tags = []
    for name in ("init_state","state_header","so_state_init","so_state_header"):
        outer = name in ("init_state","state_header")
        oldtag,newtag = (b"HTSUM003",b"HTSINT01") if outer else (b"HTOSUM03",b"HTOSIN01")
        before = ('{"value":'+str(int.from_bytes(oldtag,"little"))+'}').encode()
        after = ('{"value":'+str(int.from_bytes(newtag,"little"))+'}').encode()
        require(parent[name].count(before)==bodies[name].count(after)==1 and
                parent[name].replace(before,after)==bodies[name] and
                bodies[name].replace(after,before)==parent[name],"only-exact-format-literal",name=name)
        tags.append({"function":name,"before":before.decode(),"after":after.decode(),"count":1})
    custody = json.loads(members["sum-integral-source-custody.json"])
    expected_custody = {
        "schema":"heptatorch.sum-integral.source-overlay.v1","status":"SOURCE_EMITTED_NOT_COMPILED",
        "parent_source_sha256":PARENT,"parent_image_sha256":PARENT_IMAGE,
        "source_inputs_sha256":{
            "sum_integral.py":"37f61ec44fb3f4844ce81b73a33899f1705e6d19c3eea827ef2372c2bf4b95ae",
            "sum_integral_command.py":"768ce2e48ce3053c563a52c2a3632ec1fbce9719faf5b0dfea6ace21f302e589"},
        "changed_parent_functions":sorted(changed),"unchanged_parent_functions":sorted(unchanged),
        "added_functions":sorted(added),"tag_edits":tags,"public_command_extended":115,
        "new_public_commands":[],"new_autograd_operations":[],"integer_output_requires_grad":False,
        "integer_output_records_op47":False,"f32_TensorIterator_kernel_unchanged":True,
        "no_float_conversion_for_integer_values":True,"wrap_overflow_parity":"PENDING_FIXED_PLATFORM_ACTUAL",
        "state_format":"HTSINT01","backing_format":"HTOSIN01","descriptor_bytes":672,
        "compiler_executed":False,"native_executed":False,"torch_executed":False,
        "runtime_qualified":False,"schema_closure":False,"full_project_status":"HOLD"}
    require(custody==expected_custody,"all-source-custody-fields-reconstructed")
    expected_map = [{"name":name,"sha256":sha(body),
                     "parent_sha256":sha(parent[name]) if name in parent else None,
                     "unchanged_parent":parent.get(name)==body} for name,body in bodies.items()]
    require(json.loads(members["source-map.json"])==expected_map,"all699-source-map-original-order")
    return bodies,{"unchanged":691,"modified":sorted(changed),"added":sorted(added),
        "whole_forward_exact":True,"whole_inverse_exact":True,"inverse_sha256":sha(inverse_raw),
        "all_map_custody_fragment_bytes_verified":True}

def admit_build(binding_path, binding_sha256, inputs):
    require(re.fullmatch("[0-9a-f]{64}",binding_sha256) is not None,"actual-build-binding-pin")
    binding_raw,_ = file_bytes(binding_path,binding_sha256,inputs)
    binding = json.loads(binding_raw)
    required_files = {"build_report","runtime","binary","emission_manifest","emission_report",
        "driver","compiler_source_manifest","author_manifest","parent_runtime","parent_binary",
        "parent_build_report","parent_emission_manifest"}
    require(set(binding)==required_files|{"schema","status","source_revision","profile"} and
            binding["schema"]=="heptatorch.sum-integral.native24.actual-build-binding.v1" and
            binding["status"]=="ACTUAL_BUILD_BOUND" and
            binding["source_revision"]=="sum-integral-source01","pending-binding-cannot-run")
    contents = {name:exact_pin(binding[name],inputs,name) for name in sorted(required_files)}
    for name,pin in {"runtime":SOURCE,"emission_report":REPORT,
                     "emission_manifest":"ea9e7bd6a8582e2b211daece6ae05d28d5571922e16dcdfe9a3fbefe352321fb",
                     "author_manifest":AUTHOR_MANIFEST,
                     "parent_runtime":PARENT,"parent_binary":PARENT_IMAGE,
                     "parent_build_report":PARENT_BUILD,"parent_emission_manifest":PARENT_EMISSION}.items():
        require(sha(contents[name])==pin,"fixed-actual-emission-and-parent",name=name)
    require(binding["driver"]["sha256"] == "a92a7576a04e0fb5109480327380de582935f9536c9972747419c880a8cf5b01" and
            binding["compiler_source_manifest"]["sha256"] == "c2f362ff577ad1d1b2a6876f80ab01073583fde1b8586399fdf2211ef6ad2def",
            "fixed-complete-reviewed-integral-compiler-source01")
    fixed_profile = {**COUNTS,"state_format":"HTSINT01","backing_format":"HTOSIN01","descriptor_bytes":672,
        "native_basename":"tensor-sum-integral-session","build_schema":"heptatorch.sum-integral.native-build.v1",
        "driver_revision":"01","public_command_extended":115,"new_public_commands":[],"new_autograd_operations":[]}
    profile = binding["profile"]
    require(profile==fixed_profile,"actual-integral699-and14-profile")
    unit_count = profile["units"]
    runtime,image = contents["runtime"],contents["binary"]
    require(len(image)>4096 and image[:4]==b"\x7fELF" and sha(image)!=PARENT_IMAGE and
            binding["binary"]["mode"]==0o500,"new-actual-integral-ELF-not-parent")
    require(len(re.findall(rb"^block ",runtime,re.M))==COUNTS["blocks"] and
            runtime.count(b" = ")==COUNTS["instructions"],"actual-integral-block-instruction-counts")
    author_package = json.loads(contents["author_manifest"])
    require(author_package["schema"]=="heptatorch.sum-integral.source-handoff.v1" and
            len(author_package["files"])==26 and set(author_package["author_files"])==AUTHORS,
            "fixed26-author-package")
    authors = manifest_members(author_package,Path(binding["author_manifest"]["path"]).parent,inputs,"authors")
    require(sum(map(len,authors.values()))==1183376,"all26-author-payload-bytes")
    compiler_manifest = json.loads(contents["compiler_source_manifest"])
    require(compiler_manifest["schema"] == "heptatorch.sum-integral.cold-build-source.v1" and
            compiler_manifest["source_revision"] == "01" and compiler_manifest["payload_count"] == 8 and
            compiler_manifest["payload_bytes"] == 231701, "complete-reviewed-compiler-package")
    compiler_files = manifest_members(compiler_manifest,
        Path(binding["compiler_source_manifest"]["path"]).parent,inputs,"compiler-source")
    require(len(compiler_files) == 8 and sum(map(len,compiler_files.values())) == 231701 and
            "build.py" in compiler_files and compiler_files["build.py"]==contents["driver"],
            "complete-reviewed-compiler-package-bound")
    parent_build = json.loads(contents["parent_build_report"])
    parent_manifest = json.loads(contents["parent_emission_manifest"])
    require(parent_build["schema"]=="heptatorch.sum-dims-f32.native-build.v4" and
            parent_build["status"]=="PASS_NATIVE_BUILD_ONLY" and parent_build["source_sha256"]==PARENT and
            parent_build["native_sha256"]==PARENT_IMAGE and parent_build["functions"]==696 and
            parent_build["units_compiled"]==len(parent_build["units"])==14 and
            parent_manifest["source_sha256"]==PARENT and parent_manifest["functions"]==696 and
            parent_manifest["unit_count"]==14 and parent_manifest["file_count"]==len(parent_manifest["files"])==30,
            "original-parent-build-is-fixed-ancestry-only")
    parent_emission = manifest_members(parent_manifest,Path(parent_manifest["emission_directory"]),inputs,"parent-emission")
    require(parent_emission["runtime.hepta"]==contents["parent_runtime"] and
            sum(map(len,parent_emission.values()))==parent_manifest["payload_bytes"] and
            parent_manifest["source02_transition"]==parent_build["source02_transition_admission"],
            "entire30-parent-emission-and-original-transition")
    parent_directory = Path(binding["parent_build_report"]["path"]).parent
    for unit in parent_build["units"]:
        file_bytes(parent_directory/(unit["name"]+".hepta"),unit["source_sha256"],inputs)
        file_bytes(parent_directory/(unit["name"]+".o"),unit["object_sha256"],inputs)
    emission = json.loads(contents["emission_manifest"])
    EMISSION_MANIFEST,EMISSION_REPORT,DRIVER = (binding[x]["sha256"] for x in
        ("emission_manifest","emission_report","driver"))
    names = ["rng03"]+["sum_integral_%02d" % i for i in range(unit_count-2)]+["owners"]
    required_emission = AUTHORS | {name+".hepta" for name in names} | {
        "runtime.hepta","source-map.json","sum-integral-source-custody.json","sum-integral-fragment.hepta",
        "sum03-to-integral01-body-inverse.json","report.json","emission-inventory.json"}
    require(emission["schema"]=="heptatorch.sum-integral.actual-emission-members.v1" and
            emission["status"]=="ACTUAL_EMISSION_SEALED" and emission["source_sha256"]==SOURCE and
            emission["functions"]==699 and emission["unit_count"]==14 and
            emission["file_count"]==len(emission["files"])==27 and
            set(emission["files"])==required_emission and
            emission["emission_report_sha256"]==REPORT,"all27-actual-emission-members")
    emission_root = Path(emission["emission_directory"])
    require(not emission_root.is_symlink() and
            {str(p.relative_to(emission_root)) for p in emission_root.rglob("*") if p.is_file()}==required_emission and
            not any(p.is_symlink() for p in emission_root.rglob("*")),"entire-original-emission-directory")
    members = manifest_members(emission,emission_root,inputs,"emission")
    require(sum(map(len,members.values()))==emission["payload_bytes"] and
            members["runtime.hepta"]==runtime and members["report.json"]==contents["emission_report"] and
            all(members[name]==authors[name] for name in AUTHORS),"emission-all-original-bytes")
    inventory = json.loads(members["emission-inventory.json"])
    expected_inventory = {"schema":"heptatorch.sum-integral.emission-inventory.v1",
        "status":"EMISSION_OUTPUT_BYTES_RECORDED_NOT_INDEPENDENTLY_ADMITTED",
        "files":{name:pin for name,pin in emission["files"].items() if name!="emission-inventory.json"},
        "file_count":26,"only_self_exclusion":"emission-inventory.json","functions":699,"units":14,
        "source_sha256":SOURCE,"compiler_executed":False,"native_executed":False,"torch_executed":False}
    require(inventory==expected_inventory,"inventory-exact-single-self-exclusion-complete-manifest-includes-self")
    body_map,transition_summary = admitted_integral_transition(runtime,contents["parent_runtime"],members)
    source_package = {"manifest":binding["author_manifest"],"payload_count":26,"payload_bytes":1183376,
        "author_count":6,"all_package_bytes_and_modes_verified":True}
    require(emission["source_package"]==source_package,"complete-author-package-admission-object")
    emitted_report = json.loads(contents["emission_report"])
    expected_report = {
        "schema":"heptatorch.sum-integral.source-emission.v1","status":"SOURCE_EMITTED_NOT_COMPILED",
        "parent_source_sha256":PARENT,"parent_native_sha256":PARENT_IMAGE,
        "parent_build_sha256":PARENT_BUILD,"parent_emission_manifest_sha256":PARENT_EMISSION,
        "package_manifest_sha256":AUTHOR_MANIFEST,"state_format":"HTSINT01","backing_format":"HTOSIN01",
        "descriptor_bytes":672,"public_command_extended":115,"new_public_commands":[],"new_autograd_operations":[],
        "compiler_executed":False,"native_executed":False,"torch_executed":False,
        "numeric_expectations_computed_by_host":False,"runtime_qualified":False,"schema_closure":False,
        "full_project_status":"HOLD","source_sha256":SOURCE,"functions":699,"blocks":9300,
        "instructions":33297,"units_planned":14,"all_inputs_unchanged":True,
        "source_transition":{"old_functions":696,"current_functions":699,"unchanged":691,"modified":5,"added":3,
            "whole_forward_exact":True,"whole_inverse_exact":True,"inverse_sha256":INVERSE}}
    for key,value in expected_report.items():
        require(emitted_report[key]==value and type(emitted_report[key]) is type(value),
                "real-emission-fixed-field",key=key)
    for group in ("parent_inputs","package_inputs"):
        for path,pin in emitted_report[group].items():
            exact_pin({"path":path,**pin},inputs,"actual-emitter-"+group)
    require({str((Path(binding["author_manifest"]["path"]).parent/name).resolve()) for name in authors} |
            {str(Path(binding["author_manifest"]["path"]).resolve())} ==
            set(emitted_report["package_inputs"]),"exact27-author-input-records")
    require([u["name"] for u in emitted_report["units"]]==names,"emission-unit-order")
    build = json.loads(contents["build_report"])
    directory = Path(binding["build_report"]["path"]).resolve().parent
    expected = {
        "schema":profile["build_schema"],"source_revision":"01","status":"PASS_NATIVE_BUILD_ONLY",
        "source_sha256":SOURCE,"native_sha256":sha(image),"native_bytes":len(image),
        "native_basename":profile["native_basename"],"functions":699,"blocks":9300,"instructions":33297,
        "descriptor_bytes":672,"state_format":"HTSINT01","backing_format":"HTOSIN01",
        "units_planned":14,"units_compiled":14,"objects_reused":False,"result_executable_executed":False,
        "torch_executed":False,"runtime_qualified":False,"schema_closure":False,"full_project_status":"HOLD",
        "all_inputs_unchanged":True,"link_exit":0,"link_stderr_bytes":0,
        "emission_manifest_sha256":EMISSION_MANIFEST,"emission_report_sha256":EMISSION_REPORT,
        "parent_source_sha256":PARENT,"compiler_sha256":COMPILER,"linker_sha256":LINKER}
    for name,value in expected.items():
        require(build[name]==value and type(build[name]) is type(value),"actual-build-fixed-field",name=name)
    require(Path(binding["binary"]["path"]).resolve()==directory/"tensor-sum-integral-session" and
            Path(binding["runtime"]["path"]).resolve()==directory/"runtime.hepta","actual-build-local-products")
    require(build["integral_transition_admission"]==emission["integral_transition"] and
            build["source_package_admission"]==emission["source_package"] and
            build["emission_auxiliary_admission"]==emission["emission_auxiliary_admission"] and
            build["emission_inventory_admission"]==emission["emission_inventory_admission"],
            "all-four-independent-admission-objects-exact")
    require(build["emission_member_count"]==27 and build["emission_member_inventory"]==emission["files"],
            "complete-build-emission-inventory")
    declared = build["checked_inputs"]
    require(isinstance(declared,dict) and declared,"nonempty-build-input-custody")
    for path,pin in declared.items():
        require(set(pin)=={"sha256","bytes","mode"},"build-input-fields",path=path)
        exact_pin({"path":path,**pin},inputs,"build-input")
    required_hashes = {DRIVER,PARENT,PARENT_IMAGE,PARENT_BUILD,PARENT_EMISSION,AUTHOR_MANIFEST,
        EMISSION_MANIFEST,REPORT,COMPILER,LINKER,
        "81e81deac67e8e061b5ea4680cfc3ea98a0ce34e077737de09444984105d984c",
        "04dcc36abb367bec3e205d5b7da4f85ff12f029d2d4003c2bc5debab982fa09c"} | {p["sha256"] for p in emission["files"].values()}
    require(required_hashes <= {p["sha256"] for p in declared.values()},"build-required-input-custody")
    driver,_ = file_bytes(directory/"build-driver.py",DRIVER,inputs)
    require(driver==contents["driver"],"actual-reviewed-driver-exact-copy")
    validation_pins = {
        "emission_validation.py":"81e81deac67e8e061b5ea4680cfc3ea98a0ce34e077737de09444984105d984c",
        "parent_admission.py":"04dcc36abb367bec3e205d5b7da4f85ff12f029d2d4003c2bc5debab982fa09c"}
    require(build["validation_modules_sha256"] == validation_pins, "all-two-original-validator-module-pins")
    for module_name,digest in validation_pins.items():
        copied,record = file_bytes(directory/module_name,digest,inputs)
        require(copied == compiler_files[module_name] and record["mode"] == compiler_manifest["files"][module_name]["mode"],
                "whole-validator-copy-and-original-mode",name=module_name)
    # Resolve the actual two-step source alias chain without importing it.
    pins = {}
    for name in ("COMPILER","LINKER"):
        require((name+" = validation."+name+"\n").encode() in driver and
                (name+" = prior."+name+"\n").encode() in compiler_files["emission_validation.py"],
                "exact-tool-binding-source-chain",name=name)
        match = re.search(rb"^"+name.encode()+rb" = '([0-9a-f]{64})'$",compiler_files["parent_admission.py"],re.M)
        require(match is not None,"fixed-parent-tool-literal",name=name)
        pins[name] = match.group(1).decode()
    require(pins=={"COMPILER":COMPILER,"LINKER":LINKER},"original-fixed-native-tools")
    for relative,expected_raw,pin in (
            ("emission-original-manifest.json",contents["emission_manifest"],EMISSION_MANIFEST),
            ("emission-original-report.json",contents["emission_report"],REPORT)):
        raw,_ = file_bytes(directory/relative,pin,inputs)
        require(raw==expected_raw,"original-emission-copy",path=relative)
    for relative in ("source-map.json","sum-integral-source-custody.json","sum-integral-fragment.hepta",
                     "sum03-to-integral01-body-inverse.json","emission-inventory.json"):
        pin = emission["files"][relative]
        raw,record = file_bytes(directory/relative,pin["sha256"],inputs)
        require(raw==members[relative] and {k:record[k] for k in ("bytes","sha256","mode")}==pin,
                "complete-generated-companion-original-mode",path=relative)
    for inverse_name in ("source01-to02-body-inverse.json","source02-to03-body-inverse.json"):
        original = parent_emission[inverse_name]
        copied,record = file_bytes(directory/inverse_name,sha(original),inputs)
        require(copied == original and record["mode"] == parent_manifest["files"][inverse_name]["mode"],
                "original-Sum-ancestry-inverse-copy",path=inverse_name)
    require(len(build["units"])==14 and [u["name"] for u in build["units"]]==names,"all14-compiled-unit-order")
    objects,core = [],{}
    for unit,emitted in zip(build["units"],emitted_report["units"]):
        name = unit["name"]
        source_raw,source_record = file_bytes(directory/(name+".hepta"),unit["source_sha256"],inputs)
        object_raw,_ = file_bytes(directory/(name+".o"),unit["object_sha256"],inputs)
        require(source_raw==members[name+".hepta"] and
                {k:source_record[k] for k in ("bytes","sha256","mode")}==emission["files"][name+".hepta"] and
                len(object_raw)==unit["object_bytes"] and len(object_raw)>64 and object_raw[:4]==b"\x7fELF" and
                unit["compiler_exit"]==0 and unit["compiler_stderr_bytes"]==0,"real-unit-source-object")
        functions = split_functions(source_raw)
        metrics = {"functions":len(functions),"blocks":len(re.findall(rb"^block ",source_raw,re.M)),
                   "instructions":source_raw.count(b" = ")}
        require(all(unit[k]==v and emitted[k]==v for k,v in metrics.items()) and
                emitted["source_sha256"]==sha(source_raw) and emitted["bytes"]==len(source_raw) and
                emitted["compiler_executed"] is False,"unit-emission-build-metrics")
        if name=="rng03":
            require(sha(source_raw)==RNG and len(functions)==17,"fixed-original-RNG-unit")
        elif name=="owners":
            require(sha(source_raw)==OWNERS,"fixed-original-owner-unit")
        else:
            require(not set(core)&set(functions),"core-function-single-owner")
            core.update(functions)
        objects.append(object_raw)
    require(core==body_map,"all699-real-unit-bodies-equal-whole-runtime")
    processes = build["processes"]
    require(len(processes) == unit_count+1 and [p["label"] for p in processes] == names+["link"],
            "all-real-compiler-processes-plus-link")
    request = b"HIASTKS1"+struct.pack("<3Q", unit_count, 4, 0)+b"step"
    request += b"".join(struct.pack("<Q", len(obj))+obj for obj in objects)
    raw_request, _ = file_bytes(directory/"link.request.bin", sha(request), inputs)
    require(raw_request == request, "exact-link-order-and-object-bytes")
    for i, process in enumerate(processes):
        label = process["label"]
        expected_stdin = request if label == "link" else inputs[str((directory/(label+".hepta")).resolve())]["raw"]
        wanted_tool = pins["LINKER" if label == "link" else "COMPILER"]
        require(process["started"] is True and process["completed"] is True
                and process["returncode"] == 0 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
                and process["env"] == {"PATH": ""} and not process["cleanup_errors"]
                and not process["evidence_write_errors"] and not process["additional_partial_streams"]
                and "primary_error" not in process, "real-process-success-and-EOF", label=label)
        require(len(process["argv"]) == 1 and
                declared[str(Path(process["argv"][0]).resolve())]["sha256"] == wanted_tool,
                "real-process-executable-pin", label=label)
        require(process["stdin_sha256"] == sha(expected_stdin)
                and process["stdin_bytes"] == len(expected_stdin), "real-process-input-bytes", label=label)
        for channel in ("stdout", "stderr"):
            relative = process[channel+"_path"]
            require(Path(relative).name == relative, "safe-process-stream-path")
            raw, _ = file_bytes(directory/relative, process[channel+"_sha256"], inputs)
            require(len(raw) == process[channel+"_bytes"], "complete-process-stream", label=label)
            if channel == "stderr":
                require(raw == b"", "empty-process-stderr", label=label)
            elif label == "link":
                require(raw == image, "linked-image-equals-original-link-stdout")
            else:
                require(raw == objects[i], "object-equals-original-compiler-stdout", label=label)
        argv_raw, _ = file_bytes(directory/(label+".argv.json"), inputs=None)
        require(json.loads(argv_raw) == process, "original-process-record", label=label)
        file_bytes(directory/(label+".argv.json"), sha(argv_raw), inputs)
    return binding, build, {
        "status":"ADMITTED_ACTUAL_BUILD_ONLY",
        "source_sha256":SOURCE,"native_sha256":sha(image),
        "functions":699,"blocks":9300,"instructions":33297,"units":14,
        "processes":len(processes),"complete_emission_members":27,
        "emission_inventory_members":26,"inventory_only_self_exclusion":"emission-inventory.json",
        "integral_transition":transition_summary,
        "all_source_object_process_streams_and_EOF_verified":True,
        "all_original_input_bytes_and_modes_bound":True,
        "parent_build_qualification_transferred":False,
        "native_executed_here":False,"compiler_executed_here":False,"Torch_executed_here":False,
        "runtime_qualified":False,"schema_closure":False,"full_project_status":"HOLD"}
