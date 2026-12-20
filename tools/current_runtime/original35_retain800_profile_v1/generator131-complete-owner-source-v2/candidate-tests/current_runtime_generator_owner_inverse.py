"""Exact historical712 Owner-source restoration for actual b689 Generator131."""
import ast,hashlib,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=HERE/"generator131_owner_basis"
OLD_OWNER="867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"
ACTUAL_OWNER="7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"
OLD_BINDING="05709363b09b8f4a0612f93c27adab374d7be218e71e28f16840e76dfdbc31d4"
OLD_FIXTURES="b09750917a3ad233f8ef1c4d7fc7436d4d46515ae58f5e0f33006588596cfbb1"
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n",re.M|re.S)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError("Generator131 complete Owner inverse: "+message)
def whole(name,size,digest,bind):
    raw=bind(BASIS/name,digest)
    need(len(raw)==size and sha(raw)==digest,"entire frozen source "+name)
    return raw
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def derive(raw,edits,changed):
    current=raw.decode();records=[]
    for label,before,after in edits:
        need(current.count(before)==1 and before!=after,"single complete edit "+label)
        current=current.replace(before,after,1)
        records.append(dict(label=label,before=before,after=after,count=1))
    inverse=current
    for row in reversed(records):
        need(inverse.count(row["after"])==1,"single complete inverse "+row["label"])
        inverse=inverse.replace(row["after"],row["before"],1)
    need(inverse.encode()==raw,"every original byte restored")
    old,new=definitions(raw),definitions(current.encode())
    need(old.keys()==new.keys()and[n for n in old if old[n]!=new[n]]==changed,"only explicitly named source-proof functions change")
    return current.encode(),dict(original=dict(bytes=len(raw),sha256=sha(raw)),derived=dict(bytes=len(current.encode()),sha256=sha(current.encode())),edits=records,changed_functions=changed,whole_file_inverse_exact=True)
def derive_binding(original,helper_sha):
    need(len(original)==20203 and sha(original)==OLD_BINDING,"complete original selected binding")
    before="    physical = {entry['name']: raw for entry, raw, parsed in units}\n"
    after=(before+
        "    owner_path = Path(__file__).with_name('current_runtime_generator_owner_inverse.py')\n"+
        "    owner_guard = loaded(owner_path, read(owner_path, inputs, "+repr(helper_sha)+"), 'generator131_complete_owner_source_inverse')\n"+
        "    historical_owner, actual_owner_inverse = owner_guard.restore_owner(physical['owners'], lambda path, expected=None: read(path, inputs, expected))\n")
    old_units="        if name in ('rng03', 'owners'):\n            raw = physical[name]\n"
    new_units="        if name == 'owners':\n            raw = historical_owner\n        elif name == 'rng03':\n            raw = physical[name]\n"
    old_proof="        all11_generator_bodies_byte_exact=True, owners_and_rng_support_byte_exact=True,\n"
    new_proof=(old_proof+
        "        owners_and_rng_support_byte_exact_subject='labelled historical712 source fixtures only',\n"+
        "        actual_owner_source_inverse=actual_owner_inverse,\n"+
        "        actual_owner_whole_file_equals_historical=False,\n")
    return derive(original,[("complete actual Owner inverse",before,after),("labelled original712 Owner fixture",old_units,new_units),("explicit physical and historical source scopes",old_proof,new_proof)],["parent_source_files"])
def derive_fixtures(original,helper_sha):
    need(len(original)==21679 and sha(original)==OLD_FIXTURES,"complete original selected fixtures")
    before=("    historical_binding, binding_inverse = current_admission.restore_observer(\n"
            "        'tests/current_runtime_generator_binding.py', binding_raw, bind)\n")
    after=("    owner_path = binding_path.with_name('current_runtime_generator_owner_inverse.py')\n"
           "    owner_raw = bind(owner_path, "+repr(helper_sha)+")\n"
           "    owner_spec = _successor_importlib.spec_from_file_location('generator131_fixture_owner_inverse', owner_path)\n"
           "    owner_guard = _successor_importlib.module_from_spec(owner_spec)\n"
           "    exec(compile(owner_raw, str(owner_path), 'exec', dont_inherit=True, optimize=0), owner_guard.__dict__)\n"
           "    staged_binding, owner_binding_inverse = owner_guard.restore_binding(binding_raw, bind)\n"
           "    historical_binding, binding_inverse = current_admission.restore_observer(\n"
           "        'tests/current_runtime_generator_binding.py', staged_binding, bind)\n")
    old_manifest="        canonical800_binding_source_inverse=binding_inverse,\n"
    new_manifest=old_manifest+"        actual_owner_binding_source_inverse=owner_binding_inverse,\n"
    old_member="        raw = reconstructed[name] if name in reconstructed else matches(repository / current, pins[name], inputs)\n"
    new_member=("        if name in reconstructed:\n"
                "            raw = reconstructed[name]\n"
                "        elif name == 'tools/current_runtime/build.py':\n"
                "            current_builder = read(repository / current, inputs=inputs)\n"
                "            require(sha(current_builder) == '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46', 'whole actual source checker before the historical builder inverse')\n"
                "            raw, historical_builder_inverse = current_admission.restore_observer(current, current_builder, lambda path, expected=None: read(path, expected, inputs))\n"
                "            require(historical_builder_inverse['whole_file_inverse_exact'] is True and sha(raw) == pins[name]['sha256'], 'complete labelled original712 Python source fixture')\n"
                "        else:\n"
                "            raw = matches(repository / current, pins[name], inputs)\n")
    return derive(original,[("complete labelled original712 builder source",old_member,new_member),("complete additional binding inverse before original canonical inverse",before,after),("retain both complete source-inverse layers",old_manifest,new_manifest)],["restore_candidate","successor_qualifier"])
def restore_binding(actual,bind):
    helper=bind(Path(__file__).resolve())
    original=whole("current_runtime_generator_binding.py",20203,OLD_BINDING,bind)
    expected,proof=derive_binding(original,sha(helper))
    need(actual==expected,"executed binding equals entire exact derived source")
    return original,proof
def restore_owner(actual,bind):
    helper=bind(Path(__file__).resolve())
    original=whole("canonical-owners.hepta",18082,OLD_OWNER,bind)
    frozen=whole("actual-owners.hepta",20509,ACTUAL_OWNER,bind)
    need(actual==frozen,"entire physically admitted actual Owner unit")
    def blocks(raw):
        matches=list(FUNCTION.finditer(raw));b={m[1].decode():m[0]for m in matches}
        need(len(b)==len(matches)==10 and raw[:matches[0].start()]+b"".join(b.values())==raw,"all ten complete Owner definitions and prefix")
        return raw[:matches[0].start()],b
    old_prefix,old=blocks(original);new_prefix,new=blocks(actual)
    need(list(old)==list(new)and[n for n in old if old[n]!=new[n]]==["step_impl"],"only actual Tensor step_impl differs")
    extra=(b"fn native_targeted_grad_commit_error(q:readbuf,o:mutbuf,n:u64) -> (u64) effects(read,write,trap) external()\n"
           b"fn native_targeted_grad_error_clear_reply(o:mutbuf) -> (u64) effects(read,write,trap) external()\n"
           b"fn scalartypereply3323_valid_size(s:readbuf,o:mutbuf,n:u64) -> (u64) effects(read,write,trap) external()\n")
    need(new_prefix.count(extra)==1 and new_prefix.replace(extra,b"",1)==old_prefix,"only the three complete added Tensor error declarations")
    need(b'"function":"step_impl"'not in new["generator_step"],"unchanged Generator entry remains separate from Tensor step_impl")
    edits=[dict(label="three actual Tensor helper declarations",before=old_prefix.decode(),after=new_prefix.decode(),count=1),
           dict(label="complete actual Tensor step_impl",before=old["step_impl"].decode(),after=new["step_impl"].decode(),count=1)]
    inverse=actual
    for row in reversed(edits):
        a,b=row["after"].encode(),row["before"].encode();need(inverse.count(a)==1,"whole Owner inverse anchor");inverse=inverse.replace(a,b,1)
    need(inverse==original,"complete canonical Owner bytes recovered")
    forward=original
    for row in edits:
        a,b=row["before"].encode(),row["after"].encode();need(forward.count(a)==1,"whole Owner forward anchor");forward=forward.replace(a,b,1)
    need(forward==actual,"complete actual Owner round trip")
    proof=dict(schema="heptatorch.generator131.actual-owner-to-labelled712-source.v1",
        actual=dict(bytes=len(actual),sha256=sha(actual)),historical_source_fixture=dict(bytes=len(original),sha256=sha(original)),
        unchanged_definitions=[n for n in old if old[n]==new[n]],changed_definitions=["step_impl"],edits=edits,
        complete_source_inverse_exact=True,complete_round_trip_exact=True,unchanged_actual_generator_step=True,
        helper_sha256=sha(helper),historical_source_only=True,historical_products_or_build_receipts_substituted=False,
        current31_objects_changed=False,native_or_Torch_executed=False,numerical_qualification_transferred=False)
    return original,proof
