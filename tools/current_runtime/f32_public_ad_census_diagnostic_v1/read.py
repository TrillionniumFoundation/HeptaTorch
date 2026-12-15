#!/usr/bin/env python3
"""Read the original failed5436 gate and reproduce CodeType serialization with frozen source."""
import argparse
import hashlib
import importlib.util
import inspect
import json
import marshal
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import tarfile
import types
import zipfile

ARTIFACT = dict(id=16938653906, run_id=49661132669, job_id=152959725605,
    head_sha="3290171a16c2376ec4a812310e51bacc565c6c44", bytes=2553723566,
    sha256="d77b0f424e83df729422e2de2df064c73a4d212986b3a654ca8db01936bd0270")
TAR = dict(bytes=5511290880, sha256="378ee52bb4e2367ef6bfdeefdb92d448ab7f3a4adafbddd8ed47107f5239cd40",
           members=239476)
SOURCE_SHA = "b94ec1eb647f19c2a0a8b26e16548d24206d9118eda31427d7df9b1fd0d6e7d3"
BINARY_SHA = "d4b89d913639787946b1ec7c308db8c42ecd5dcbd675e6cca132851d441ea2be"
ROOT = "runner-temp/hia-f32-public-ad-interop-v2/"
NATIVE = ROOT + "evidence/interop-qualification/native/"
PREFLIGHT = ROOT + "evidence/interop-source-preflight.json"
PINNED_PRODUCERS = {
    "tests/f32_public_ad_interop_v2/admission.py": "43ab135ea25204ebf9572a99d09fdbfaaa4a980606661619c98c4d20c13e45bf",
    "tests/f32_public_ad_interop_v2/source-edits.json": "53dc843a3a84e8c298bffe197f398fba2976b1388d49a7a78f19ccd35a1499b5",
    "tests/f32_public_ad_interop_v2/plan.py": "0e68e9913aa8c1295d69406e78453251fee5a8bb459a2e370193db81adb9fa39",
    "tests/f32_public_ad_interop_v2/routing.py": "4827d68109db4372ca15493b638ad068cde24d37928b27761419320aebdb31d8",
    "tests/f32_public_ad_interop_v2/native.py": "f2f55d5560d356a0298f3109118b442b84a3306f67c25f80ca61fcfb31b16dc1",
    "tests/f32_public_ad_interop_v2/replay.py": "c4ec57e49c0090efc1d71fd5acfaf53f22648d277ae380f0787db24a7579d778",
    "tests/f32_public_ad_interop_v2/check.py": "dae3c56db6ad1e0d8e78061ff0a57a4dbf7c0e151584ba7c2c03f6f820c01aa1",
    "tests/f32_public_ad_interop_v2/launch.py": "2a2f6bde1ce1cef4659d664bf421ec9d6b10752cd784eca6709ab560e9b0a84c",
    "tests/f32_public_ad_interop_v2/qualify.py": "c982cd2c98ca848b2eccaf1cac25d698f2ee340ccec1bd6291f1558dd2775640",
    "tests/f32_public_ad_interop_v2/negative.py": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
    "tests/f32_public_ad_interop_v2/README.md": "5b6d3f878ca542df1200d0b7664132b16467d23f731324d62ab1c15cf65e44ef",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tests/rankn_expand_v1/fixed_cases.py": "fe5ef6e001fa683905daa89af648309a2c7261383c323093bbb07d0aee027a2f",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "tests/pinned_reference_custody.py": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
    "tests/rankn_triangle_v1/cases.py": "90ff2154d1ba195afad894e42bcf2d5885c5b4cfca15712cedbd5b0e00acf9b1",
    "tests/triangle_owned_training_v1/reference_custody.py": "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/rankn_float_copysign_v1/reference_environment.py": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
    "tests/rankn_triangle_autograd_v1/native.py": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
    "tests/rankn_triangle_autograd_v1/replay.py": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
    "tests/rankn_triangle_autograd_v1/resources.py": "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
    "tests/rankn_triangle_autograd_v1/negative.py": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
    "tests/rankn_triangle_autograd_v1/observer.py": "c554f048723f5d2c2416693443348fced9c52270e81f2d42b8f09f304f6b0728",
    "tests/rankn_triangle_autograd_v1/cases.py": "07946baf32345e4b7cc0099eda118a406dae92863d98390cee44da5330d16e80",
    "tests/rankn_triangle_autograd_v1/reference.py": "3e2aa8abc51709c0d330e14f7df2b8b2c94f037425f047d020e3bb6aa1260179",
    "tests/rankn_triangle_autograd_v1/reference_rows.py": "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df",
    "tools/current_runtime/rankn_triangle_autograd_v1/recheck.py": "5982f34e84bb534e6be36ac3b05f4a7e4b1d644a8257f0752425c17de0372751",
    "tests/nested_triangle_autograd_v1/admission.py": "31d13a064b4363b747d311bdc01dd7fb959df2f98961de269baf06f3cfab359f",
    "tests/nested_triangle_autograd_v1/derive.py": "d71313dddf25cf7ddfd189c3f4a4a27238f983e7835acf74a9a83b63470424f8",
    "tests/nested_triangle_autograd_v1/edits.json": "05ee6d9e090bcaf56a878c9391d816b8b377a1969b3e6dd8cf80d067015d8ac5",
    "tests/nested_triangle_autograd_v1/native.py": "38eebbf1df35170e28d36d57540dabf4b2b95e98b811ed0c9092b1843edb5787",
    "tests/nested_triangle_autograd_v1/replay.py": "71d721985f37addb2d223a473ad5ee36422d7429a6078c563e3a46810ed1c166",
    "tests/nested_triangle_autograd_v1/resources.py": "683d4ce9e36e01c371989532e15bdd7c23c52ba8beb4c31c2194f3166033e78a",
    "tests/nested_triangle_autograd_v1/negative.py": "40865b1d47f7b8d8f441d644e1f8837950225f9bfdc8e5e1c5354ba48f46f7f7",
    "tests/nested_triangle_autograd_v1/reference_custody.py": "e276a5cdb2ef7c04a1170bc8f9b872aaaf3f42eb554e641c9bbe9c03649235be",
    "tests/nested_triangle_autograd_v1/collect.py": "0c59031792823f3fe389a85a04fb3c6b0dbc6699b31b8061065adcc6458dc35c",
    "tests/nested_triangle_autograd_v1/launch.py": "469ea6bac388aea2183db5aecd78661a4c498e84b4fa41f36cabe5d881b8419c",
    "tests/nested_triangle_autograd_v1/qualify.py": "832d4df139af5f06fc117f2eae01d02274ad2a95b6c5b8174e865c8f4eea9d71",
    "tests/nested_triangle_autograd_v1/check.py": "cc4d46dc187196231dc9c84dda563fbd31d931b3e15fc2a367f29266cd3080ed",
    "tests/nested_triangle_autograd_v1/README.md": "3adf7c6a82eda081a880269efa2ad1d526b601ce62b23a599eaec7736779e8ec",
    "tests/f32_public_autograd_v2/binding.py": "8541ef1253ec8e522c66661cefa5a057d600fe63d873213791b004b70c6879d1"
}
SELECTED = (
    NATIVE+"report.json", PREFLIGHT, ROOT+"application/candidate.json",
    ROOT+"evidence/interop-qualification/report.json",
    ROOT+"evidence/interop-qualification/processes/native/runner.json",
    ROOT+"evidence/interop-qualification/processes/native/runner.stdout",
    ROOT+"evidence/interop-qualification/processes/native/runner.stderr",
    *(NATIVE+"producer/"+name for name in PINNED_PRODUCERS),
    *("workspace/"+name for name in PINNED_PRODUCERS),
)
CODE_FIELDS = {
    "co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
    "co_stacksize", "co_flags", "co_code", "co_consts", "co_names", "co_varnames",
    "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_linetable",
    "co_exceptiontable", "co_freevars", "co_cellvars", "co_lnotab",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def safe(name):
    path=PurePosixPath(name)
    need(name and not path.is_absolute() and str(path)==name
         and not any(part in (".","..") for part in path.parts) and "\0" not in name,
         "normalized contained archive member")
    return path


class DigestReader:
    def __init__(self,stream):
        self.stream,self.digest,self.size=stream,hashlib.sha256(),0
    def read(self,size=-1):
        raw=self.stream.read(size)
        self.digest.update(raw)
        self.size+=len(raw)
        return raw


def difference(before, after, path=""):
    """Preserve every changed field, including type changes and additions/removals."""
    if type(before) is not type(after):
        return [dict(path=path, before=before, after=after)]
    if isinstance(before, dict):
        rows=[]
        for key in sorted(set(before)|set(after)):
            at=path+"/"+str(key)
            if key not in before:
                rows.append(dict(path=at, added=after[key]))
            elif key not in after:
                rows.append(dict(path=at, removed=before[key]))
            else:
                rows.extend(difference(before[key],after[key],at))
        return rows
    if isinstance(before,list):
        if len(before)!=len(after):
            return [dict(path=path,before=before,after=after)]
        return [row for index,(a,b) in enumerate(zip(before,after))
                for row in difference(a,b,path+"/"+str(index))]
    return [] if before==after else [dict(path=path,before=before,after=after)]


def typed(value):
    """All public immutable CodeType fields; tagged constants retain float/complex bits."""
    kind=type(value)
    if kind is types.CodeType:
        fields={name for name in dir(value) if name.startswith("co_")
                and not callable(getattr(value,name))}
        need(fields==CODE_FIELDS, ("complete interpreter CodeType field census",sorted(fields)))
        return ["code", {name:typed(getattr(value,name)) for name in sorted(fields)},
                ["co_lines",typed(tuple(value.co_lines()))],
                ["co_positions",typed(tuple(value.co_positions()))]]
    if value is None:
        return ["None"]
    if value is Ellipsis:
        return ["Ellipsis"]
    if kind is bool:
        return ["bool",value]
    if kind is int:
        return ["int",str(value)]
    if kind is float:
        return ["float64-bits",struct.pack(">d",value).hex()]
    if kind is complex:
        return ["complex128-bits",struct.pack(">dd",value.real,value.imag).hex()]
    if kind is str:
        return ["str-utf8-surrogatepass",value.encode("utf-8","surrogatepass").hex()]
    if kind is bytes:
        return ["bytes",value.hex()]
    if kind is tuple:
        return ["tuple",[typed(item) for item in value]]
    if kind is frozenset:
        return ["frozenset",sorted((typed(item) for item in value),key=canonical)]
    raise TypeError(("unrepresented immutable CodeType constant",kind.__module__,kind.__qualname__))


def callables(module):
    result={}
    for name,value in vars(module).items():
        if inspect.isfunction(value) and value.__module__==module.__name__:
            result[name]=value
        elif inspect.isclass(value) and value.__module__==module.__name__:
            for key,method in vars(value).items():
                if isinstance(method,(classmethod,staticmethod)):
                    method=method.__func__
                if inspect.isfunction(method):
                    result[name+"."+key]=method
    need(result,"complete nonempty actual module callable census")
    return result


def constants(code):
    result=[code.co_consts]
    def visit(value):
        result.append(value)
        if type(value) is types.CodeType:
            result.append(value.co_consts)
            for item in value.co_consts:
                visit(item)
        elif type(value) in (tuple,frozenset):
            for item in value:
                visit(item)
    for value in code.co_consts:
        visit(value)
    return result


def reproduce(workspace):
    path=workspace/"tests/f32_public_ad_interop_v2/routing.py"
    spec=importlib.util.spec_from_file_location("frozen_original5436_routing_diagnostic",path)
    routing=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(routing)
    original, replay = routing.original, routing.original_replay
    modules=dict(native=original, original_replay=replay, replay_native=replay.native,
        transport_runner=original.s, wire=original.s.wire,
        process_transport=original.s.wire.transport, physical_decoder=original.observer,
        physical_primitives=original.observer.base, legacy_view_decoder=original.s.observer,
        exact_reference_reader=original.reader, exact_recipes=original.cases, owner_cas=replay.cas)
    functions={label+"."+name:fn for label,module in modules.items()
               for name,fn in callables(module).items()}
    code_objects={name:fn.__code__ for name,fn in functions.items()}
    before=routing.predicate_census()
    structural_before={name:identity(canonical(typed(code)))
                       for name,code in code_objects.items()}
    # Only add external references to existing immutable constants; never replace code.
    keepers=[item for code in code_objects.values() for item in constants(code)]
    retained=routing.predicate_census()
    structural_retained={name:identity(canonical(typed(fn.__code__)))
                         for name,fn in functions.items()}
    need(all(fn.__code__ is code_objects[name] for name,fn in functions.items())
         and structural_retained==structural_before,
         "same actual CodeType objects and every immutable semantic field")
    retained_count=len(keepers)
    del keepers
    restored=routing.predicate_census()
    structural_restored={name:identity(canonical(typed(fn.__code__)))
                         for name,fn in functions.items()}
    need(structural_restored==structural_before and
         all(fn.__code__ is code_objects[name] for name,fn in functions.items()),
         "all exact original code objects/fields unchanged after releasing references")

    namespace={}
    probe_source="def produce():\n    return (123456789012345678901, 'ordinary-immutable-output-retained-by-caller')\n"
    exec(compile(probe_source,"<marshal-constant-return-diagnostic>","exec",
                 dont_inherit=True,optimize=0),namespace)
    produce=namespace["produce"]
    probe_code=produce.__code__
    probe_structure=typed(probe_code)
    probe_before=marshal.dumps(probe_code)
    returned=produce()
    probe_after=marshal.dumps(probe_code)
    need(produce.__code__ is probe_code and typed(produce.__code__)==probe_structure,
         "calling a real function keeps the same complete CodeType")
    returned_fact=typed(returned)
    del returned
    probe_restored=marshal.dumps(probe_code)

    recipe=original.cases.cases()[0]
    commands=[original.s.create(recipe["input"]),original.s.create(recipe["seed"])]
    producer_bytes=original.s.wire.packet(commands)
    foreign_error=None
    try:
        replay.s.wire.packet(commands)
    except (TypeError,ValueError) as exc:
        foreign_error=dict(type=type(exc).__name__,message=str(exc))
    need(foreign_error is not None and original.s.wire.Payload is not replay.s.wire.Payload,
         "original source-identical but distinct Payload classes reproduce actual packet rejection")
    return dict(
        original_callable_count=len(functions),
        original_marshaled_census_before=before,
        original_marshaled_census_with_external_constant_references=retained,
        original_marshaled_census_after_release=restored,
        original_marshal_changed_fields=difference(before,retained),
        original_marshal_after_release_differences=difference(before,restored),
        original_complete_typed_CodeType_census=structural_before,
        all_original_CodeType_objects_identical=True,
        all_original_complete_CodeType_semantic_fields_identical=True,
        retained_constant_references=retained_count,
        real_function_return_probe=dict(source=probe_source,whole_code_fields=probe_structure,
            returned=returned_fact,marshal_before_hex=probe_before.hex(),
            marshal_after_real_call_hex=probe_after.hex(),marshal_after_release_hex=probe_restored.hex(),
            same_actual_CodeType_object=True,all_CodeType_fields_unchanged=True,
            marshal_changes_when_actual_return_is_held=probe_before!=probe_after,
            marshal_returns_to_original_after_release=probe_before==probe_restored),
        independent_original_Payload_reproduction=dict(
            same_source_distinct_classes=True, actual_reader_exception=foreign_error,
            unmodified_producer_packet=identity(producer_bytes), payload_conversion_used=False),
        native_executed=False,torch_imported=False,original_function_bodies_modified=False)


def retained_rows(stream):
    """Count complete retained records; this is not a replacement physical replay."""
    state,total,count=hashlib.sha256(),0,0
    orders=((57,217,221),(57,221,217),(217,57,221),
            (217,221,57),(221,57,217),(221,217,57))
    backwards={str(entry):0 for entry in orders[0]}
    getters={str(entry):0 for entry in orders[0]}
    for line in stream:
        state.update(line);total+=len(line)
        need(line.endswith(b"\n") and line.strip(),"complete nonempty original record line")
        row=json.loads(line)
        need(count<5436,"bounded complete original5436 record population")
        schedule=orders[count//906]
        source_index=count%906
        directory="entry-"+"-".join(map(str,schedule))+f"-batch-{source_index//32:04d}"
        need(row["status"]=="PASS" and row["native_executed"] is True
             and row["actual_torch_comparison"] is True
             and row["source_index"]==source_index and row["entry_schedule"]==list(schedule)
             and row["session"]==directory
             and row["full_public_metadata_checked"] is True
             and row["full_raw_owner_retained"] is True
             and row["all_tensor_owners_reclaimed"] is True
             and row["stale_handle_full_rollback"] is True,
             "complete original retained success-record metadata and ordering")
        steps=row["backward"]
        need(len(steps)==4 and [x["index"] for x in steps]==list(range(4))
             and [x["retain_graph"] for x in steps]==[True,True,False,False]
             and all(x["status"]=="success" for x in steps),"all four original recorded backwards")
        route=row["physical_interface_route"]
        need(route["id"]==row["id"] and route["schedule"]==list(schedule)
             and len(route["backward"])==4 and len(route["gradient_getters"])==5,
             "whole retained physical route record")
        for i,step in enumerate(route["backward"]):
            need(step["entry"]==schedule[i%3] and step["index"]==i,
                 "all original retained entry order")
            backwards[str(step["entry"])]+=1
        for group in route["gradient_getters"]:
            for entry in group["entries"]:
                need(entry in schedule,"original retained public getter entry")
                getters[str(entry)]+=1
        count+=1
    need(count==5436 and backwards=={str(entry):7248 for entry in orders[0]},
         "all retained original5436 records and21744 backward observations")
    return dict(file=dict(bytes=total,sha256=state.hexdigest()),case_records=count,
                recorded_backward_calls=sum(backwards.values()),backwards_per_entry=backwards,
                recorded_gradient_getters=getters,full_physical_replay_performed=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B without optimization")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip",type=Path,required=True)
    parser.add_argument("--metadata",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(not args.output.exists(),"fresh diagnostic output")
    before=args.zip.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size==ARTIFACT["bytes"],"exact original ZIP size")
    with args.zip.open("rb") as stream:
        digest=DigestReader(stream)
        while digest.read(1<<20):
            pass
    need(digest.digest.hexdigest()==ARTIFACT["sha256"],"complete original ZIP SHA-256")
    metadata=json.loads(args.metadata.read_bytes())
    need(metadata["id"]==ARTIFACT["id"] and metadata["size_in_bytes"]==ARTIFACT["bytes"]
         and metadata["digest"]=="sha256:"+ARTIFACT["sha256"] and not metadata["expired"]
         and metadata["workflow_run"]["id"]==ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"]==ARTIFACT["head_sha"],
         "official exact original run/head/artifact metadata")
    selected,records,seen={},[],set()
    row_observations=None
    captured_bytes=0
    with zipfile.ZipFile(args.zip) as zipped:
        infos=zipped.infolist()
        expected_zip={"native-evidence.tar","manifest.json","SHA256SUMS","native-member-readback.json"}
        need(len(infos)==len(expected_zip) and {i.filename for i in infos}==expected_zip
             and all(not i.is_dir() for i in infos),"complete original four-file archive bundle")
        need(zipped.getinfo("manifest.json").file_size<=256<<20,"bounded whole manifest")
        manifest_raw=zipped.read("manifest.json")
        manifest=json.loads(manifest_raw)
        checks=zipped.read("SHA256SUMS").decode("ascii").splitlines()
        need(checks==[TAR["sha256"]+"  native-evidence.tar",
                      identity(manifest_raw)["sha256"]+"  manifest.json"],
             "original full tar and full manifest checksums")
        need(manifest["schema"]=="heptatorch-evidence-archive-v1"
             and manifest["qualification"]=="transport-only"
             and manifest["archive"]["sha256"]==TAR["sha256"] and not manifest["missing_inputs"],
             "complete original evidence transport receipt")
        member_rows=manifest["members"]
        index={row["path"]:row for row in member_rows}
        need(len(index)==len(member_rows)==TAR["members"],"entire original member census")
        wanted=set(SELECTED)
        pending=list(wanted)
        while pending:
            name=pending.pop()
            need(name in index,"selected original member present: "+name)
            link=index[name].get("hardlink_to")
            if link and link not in wanted:
                wanted.add(link);pending.append(link)
        with zipped.open("native-evidence.tar") as packed:
            streamed=DigestReader(packed)
            with tarfile.open(fileobj=streamed,mode="r|") as tar:
                for info in tar:
                    safe(info.name)
                    need(info.name not in seen and info.name in index,"unique whole manifested tar member")
                    seen.add(info.name)
                    row=index[info.name]
                    need(info.mode==int(row["mode"],8) and info.uid==row["uid"] and info.gid==row["gid"],
                         "all original member permissions and owner fields")
                    records.append(dict(path=info.name,bytes=info.size,mode=info.mode,
                                        type=info.type.decode("ascii"),linkname=info.linkname))
                    if info.isdir():
                        need(row["kind"]=="directory","original directory kind")
                    elif info.issym():
                        need(row["kind"]=="symlink" and info.linkname==row["target"],"original symbolic link identity")
                    elif info.islnk():
                        safe(info.linkname)
                        need(row["kind"]=="file" and info.linkname==row["hardlink_to"],"original hardlink identity")
                    else:
                        need(info.isfile() and row["kind"]=="file" and info.size==row["size"],
                             "complete original regular payload extent")
                        if info.name==NATIVE+"cases.jsonl":
                            payload=tar.extractfile(info)
                            need(payload is not None,"whole actual original matrix record stream")
                            row_observations=retained_rows(payload)
                            need(row_observations["file"]==dict(bytes=row["size"],sha256=row["sha256"]),
                                 "all original case-record bytes match the original manifest")
                        elif info.name in wanted:
                            need(info.size<=64<<20,"bounded selected complete payload")
                            payload=tar.extractfile(info)
                            need(payload is not None,"selected original regular payload")
                            raw=payload.read()
                            captured_bytes+=len(raw)
                            need(captured_bytes<=256<<20 and identity(raw)==dict(bytes=row["size"],sha256=row["sha256"]),
                                 "whole original selected member bytes")
                            selected[info.name]=raw
            while streamed.read(1<<20):
                pass
            need(streamed.size==manifest["archive"]["size"]==TAR["bytes"]
                 and streamed.digest.hexdigest()==TAR["sha256"],"complete sequential original tar readback")
        need(seen==set(index),"all original manifested paths visited once")
        for name in wanted:
            if name in selected:
                continue
            chain,at=set(),name
            while at not in selected:
                need(at not in chain and at in index and "hardlink_to" in index[at],
                     "retained selected hardlink resolves only within original archive")
                chain.add(at);at=index[at]["hardlink_to"]
            selected[name]=selected[at]
            need(identity(selected[name])==dict(bytes=index[name]["size"],sha256=index[name]["sha256"]),
                 "complete selected hardlink payload readback")
        native_readback=zipped.read("native-member-readback.json")
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(args.zip.stat()),"original downloaded ZIP unchanged")
    need(set(SELECTED)<=set(selected),"all fixed original diagnostic inputs read")
    need(row_observations is not None,"all original5436 records actually streamed")
    report=json.loads(selected[NATIVE+"report.json"])
    preflight=json.loads(selected[PREFLIGHT])
    candidate=json.loads(selected[ROOT+"application/candidate.json"])
    receipt=json.loads(selected[ROOT+"evidence/interop-qualification/processes/native/runner.json"])
    need(report["schema"]=="heptatorch.f32-public-ad-v2.same-graph-native.v1"
         and report["status"]=="FAIL_F32_PUBLIC_V2_SAME_GRAPH_MATRIX"
         and report["exception_type"]=="ValueError"
         and report["message"]=="f32public2388 admission: entire source, cold products and all original predicate CodeTypes unchanged"
         and report["cases"]==report["planned_cases"]==5436
         and len(report["sessions"])==175 and report["native_executed"] is True,
         "exact original failure boundary, all native records and completed sessions")
    need(candidate["functions"]==report["build"]["functions"]==2388
         and candidate["native_sha256"]==report["build"]["native_sha256"]==BINARY_SHA
         and candidate["source_sha256"]==report["build"]["source_sha256"]==SOURCE_SHA
         and candidate["native_bytes"]==9019392 and candidate["units"]==43,
         "exact original source and cold-image identity")
    need(preflight["status"]=="PASS_F32_PUBLIC_V2_SAME_GRAPH_SOURCE_AND_ROUTE_ADMISSION"
         and receipt["started"] is True and receipt["exit_code"]!=0,
         "actual completed source preflight and failed real native supervision")
    need(report["sources"]==PINNED_PRODUCERS,"whole47 actual producer population")
    actual_sources={}
    args.output.mkdir(parents=True,exist_ok=False)
    workspace=args.output/"frozen-source"
    for name,pin in PINNED_PRODUCERS.items():
        producer=selected[NATIVE+"producer/"+name]
        checkout=selected["workspace/"+name]
        need(producer==checkout and identity(producer)["sha256"]==pin,
             "complete actual frozen producer and checkout bytes: "+name)
        target=workspace.joinpath(*safe(name).parts)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(producer)
        actual_sources[name]=identity(producer)
    # Native report contains both complete build facts, but not the post-run census.
    # Do not manufacture the missing historical value from a new Python process.
    build_changes=difference(report["build"],report["post_execution_build"])
    same_build=not build_changes
    facts=dict(
        schema="heptatorch.f32-public-ad-v2.original5436-failure-branch-diagnostic.v1",
        status="PASS_EXACT_ORIGINAL5436_FAILURE_BRANCH_READBACK",
        original_run=ARTIFACT, original_tar=TAR,
        native_report=identity(selected[NATIVE+"report.json"]),
        actual_original_failure_status=report["status"],
        actual_original_failure_message=report["message"],
        original_status_preserved=True, original_failure_relabelled_as_success=False,
        actual_before_build=report["build"], actual_after_build=report["post_execution_build"],
        complete_before_after_build_equal=same_build,
        complete_build_differences=build_changes,
        logical_failed_branch=("original_predicate_code_census" if same_build else
                               "build_equality_false_census_branch_not_evaluated"),
        historical_post_predicate_census_recorded=False,
        historical_post_predicate_census_recovered=False,
        original_pre_predicate_census=report["original_predicate_code_census"],
        original_preflight_predicate_census=preflight["original_predicate_code_census"],
        preflight_versus_native_initial_census_differences=difference(
            preflight["original_predicate_code_census"],report["original_predicate_code_census"]),
        retained_record_observations=row_observations,
        actual_complete_source_identities=actual_sources,
        original_supervisor_receipt=receipt,
        full_physical_replay_performed=False, new_numerical_qualification=False,
        native_executed=False,torch_imported=False,
        original_archive_modified=False, full_pytorch_rewrite_complete=False)
    dump(args.output/"actual-branch-diagnosis.json",facts)
    for label,name in (
        ("original-native-report.json",NATIVE+"report.json"),
        ("original-source-preflight.json",PREFLIGHT),
        ("original-candidate.json",ROOT+"application/candidate.json"),
        ("original-native-supervisor.json",ROOT+"evidence/interop-qualification/processes/native/runner.json"),
        ("original-native.stdout",ROOT+"evidence/interop-qualification/processes/native/runner.stdout"),
        ("original-native.stderr",ROOT+"evidence/interop-qualification/processes/native/runner.stderr"),
    ):
        (args.output/label).write_bytes(selected[name])
    (args.output/"original-native-member-readback.json").write_bytes(native_readback)
    dump(args.output/"selected-member-identities.json",
         {name:identity(raw) for name,raw in selected.items()})
    print(json.dumps({key:facts[key] for key in
        ("status","complete_before_after_build_equal","logical_failed_branch",
         "historical_post_predicate_census_recorded","historical_post_predicate_census_recovered")},
        sort_keys=True),flush=True)
    probe=reproduce(workspace)
    need({name:identity((workspace/name).read_bytes()) for name in PINNED_PRODUCERS}==actual_sources,
         "every frozen diagnostic source byte remains identical")
    probe.update(schema="heptatorch.f32-public-ad-v2.immutable-code-serialization-probe.v1",
        status="PASS_FROZEN_SOURCE_IMMUTABLE_CODE_AND_PAYLOAD_DIAGNOSTIC",
        actual_branch_report=identity((args.output/"actual-branch-diagnosis.json").read_bytes()),
        selected_source_identities=actual_sources, python=sys.version,
        python_executable=dict(path=sys.executable,
            **identity(Path(sys.executable).resolve(strict=True).read_bytes())),
        mechanism_experiment_is_historical_post_census=False,
        mechanism_experiment_is_a_new_numerical_or_physical_qualification=False)
    dump(args.output/"code-serialization-probe.json",probe)
    print(json.dumps(dict(status=probe["status"],
        original_marshal_changed_fields=len(probe["original_marshal_changed_fields"]),
        original_marshal_after_release_differences=len(probe["original_marshal_after_release_differences"]),
        all_original_complete_CodeType_semantic_fields_identical=True,
        real_return_changes_marshal=probe["real_function_return_probe"]["marshal_changes_when_actual_return_is_held"],
        original_Payload_rejection_reproduced=True),sort_keys=True),flush=True)


if __name__=="__main__":
    main()
