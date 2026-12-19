import ast,hashlib,json,pathlib
P=pathlib.Path("/run/heptatorch-scalar67-legacy-regressions-v1/package")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
records=[]
def edits(path,changes):
 old=path.read_bytes();s=old.decode();rows=[]
 for before,after in changes:
  assert s.count(before)==1,(path,before,s.count(before));s=s.replace(before,after,1);rows.append(dict(before=before,after=after,count=1))
 inverse=s
 for row in reversed(rows):assert inverse.count(row["after"])==1;inverse=inverse.replace(row["after"],row["before"],1)
 assert inverse.encode()==old;ast.parse(s);path.write_text(s)
 records.append(dict(path=path.relative_to(P).as_posix(),before=pin(old),after=pin(s.encode()),edits=rows,whole_original_inverse=True))
def pins(source=True):
 return ([("12464498","12532492"),("73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859","bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406")] if source else [])+[("13209600","13320192"),("8b007c312300b34c4f3411b378c38bd66db1ee064969806761d3f36bac84aef3","0999296c7173ca5fe216fa0a871fd975c0b8219a44b81a449292ba1b4975a9fd")]
for component in ("public48","wide8","beta27"):
 d=P/component;edits(d/"native.py",pins())
 path=d/"run_native.py";s=path.read_text();start=s.index(" pair=json.loads(admit(root/'build-v2/paired.json'))");end=s.index(" raw=admit(HERE/'cases.json'",start);before=s[start:end]
 after=" admission_path=HERE.parent/'admission.py';admit(admission_path)\n spec=importlib.util.spec_from_file_location('scalar67legacy_complete_admission_bridge',admission_path)\n A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)\n accepted=A.admit(root,a.build_basis.resolve(),a.parent.resolve(),admit)\n assert accepted['source']==N.SOURCE and accepted['native']==N.NATIVE\n"
 edits(path,[("for n in ('root','output')","for n in ('root','output','build-basis','parent')"),(before,after),("root/'build-v2/native-first/heptatorch'","root/'native-v2/build/native-first/heptatorch'"),(" for p,want in inputs.items():assert pin(Path(p).read_bytes())==want,p"," A.recheck_modes(accepted)\n for p,want in inputs.items():assert pin(Path(p).read_bytes())==want,p"),("all_inputs_unchanged=True,source=N.SOURCE","all_inputs_unchanged=True,complete_image_admission=accepted,source=N.SOURCE")])
 for name in ("cases.json","public_wire.py","reader.py","compare_component.py"):assert (d/name).read_bytes()==(P/"basis"/component/name).read_bytes()
 def definitions(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 assert definitions((P/"basis"/component/"native.py").read_bytes())==definitions((d/"native.py").read_bytes())
edits(P/"boundary88/qualify.py",pins());edits(P/"boundary88/pure.py",pins(False))
def casebody(path):return ast.dump(next(n for n in ast.parse(path.read_bytes()).body if isinstance(n,ast.FunctionDef) and n.name=="case"),include_attributes=False)
assert casebody(P/"basis/boundary88/qualify.py")==casebody(P/"boundary88/qualify.py")
for name in ("plan.json","basis.py","public_wire.py"):
 if (P/"boundary88"/name).exists():assert (P/"boundary88"/name).read_bytes()==(P/"basis/boundary88"/name).read_bytes()
proof=dict(schema="heptatorch.scalar67legacy.frozen-consumer-inverses.v1",status="PASS_COMPLETE_SOURCE_BINDING_INVERSES",changes=records,all_original_observer_function_and_class_ASTs_identical=True,all_original_boundary_case_AST_identical=True,all_cases_readers_wire_and_numeric_comparators_byte_identical=True,complete_scalar67_source_and_paired_admission=True,existing_3825_build_recompiled=False,native_executed=False,original14_qualification_inherited=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
(P/"derivation.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=proof["status"],changed_files=len(records)),sort_keys=True))
