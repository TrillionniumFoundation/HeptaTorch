"""Derive the current96 entry from the exact published bridge entry."""
import difflib,hashlib,json,pathlib,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def one(b,a,z):
 a=a.encode()if isinstance(a,str)else a;z=z.encode()if isinstance(z,str)else z;assert b.count(a)==1;return b.replace(a,z,1)
def delta(name,b,a):
 bl=b.decode().splitlines(keepends=True);al=a.decode().splitlines(keepends=True);edits=[]
 for tag,x,y,c,d in difflib.SequenceMatcher(a=bl,b=al,autojunk=False).get_opcodes():
  if tag!="equal":edits.append(dict(before_offset=len("".join(bl[:x]).encode()),after_offset=len("".join(al[:c]).encode()),whole_before="".join(bl[x:y]),whole_after="".join(al[c:d])))
 return dict(name=name,before=pin(b),after=pin(a),whole_before=b.decode(),whole_after=a.decode(),exact_edits=edits)
def derive(root,application):
 root=pathlib.Path(root);p=root/"PORTABLE_DATA.py";m=types.ModuleType("complex_entry_data");exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);D=m.Data(root)
 actual=sorted(n[len("parent-entry/"):]for n in D.index if n.startswith("parent-entry/"))
 old={n:D.raw("parent-entry/"+n)for n in actual};assert len(old)==8
 new=dict(old);c=old["assemble_current.py"]
 c=one(c,'"""Assemble all64, Mean v4 and the omitted-Mean backward repair into the current 82+14 files."""','"""Assemble five fixed packages, including complex leaf state and six-dtype scalar truth."""')
 c=one(c,'    parser.add_argument("--bridge-package",type=Path)','    parser.add_argument("--bridge-package",type=Path)\n    parser.add_argument("--complex-package",type=Path)')
 c=one(c,'("bridge",args.bridge_package)):', '("bridge",args.bridge_package),("complex",args.complex_package)):')
 c=one(c,'        for name,(path,spec,saved) in deps.items():\n            destination=out/"replay"/name','        for name,(path,spec,saved) in deps.items():\n            if name=="complex": continue  # Executed once below with the exact assembled bridge8 input.\n            destination=out/"replay"/name')
 c=one(c,'        need(source["tools/current_runtime/source/manifest.json"]==manifest_raw,"marker complete manifest")','        need(pin(source["tools/current_runtime/source/manifest.json"])==inputs["bridge8"]["source82"]["tools/current_runtime/source/manifest.json"],"complete bridge8 manifest")')
 anchor='        for tree,expected_tree in ((source,expected["source82"]),(client,expected["client14"])):'
 inserted='''        need({n:pin(b) for n,b in source.items()}==inputs["bridge8"]["source82"] and
             {n:pin(b) for n,b in client.items()}==inputs["bridge8"]["client14"],"whole bridge8 input before new ordered stages")
        base_directory=out/"base-bridge8"
        for dirname,tree in (("source82",source),("client14",client)):
            for name,raw in sorted(tree.items()): write(base_directory/dirname/relative(name),raw)
        write(base_directory/"ASSEMBLED_FILES.json",encode(inputs["bridge8"]))
        complex_path,complex_spec,_=deps["complex"]
        complex_output=out/"replay"/"complex"
        run_stage("complex",[sys.executable,"-I","-B","-S",complex_path/"replay_local_static.py",
                            "--base-assembly",base_directory,"--output",complex_output],
                  complex_spec["timeout_seconds"])
        complex_report=json.loads(read(complex_output/"REPORT.json"))
        need(complex_report["status"]==complex_spec["expected_status"],"complete complex state/truth static replay")
        report["stages"][-1]["report"]=pin(read(complex_output/"REPORT.json"))
        source={p.relative_to(complex_output/"source82").as_posix():read(p)
                for p in (complex_output/"source82").rglob("*") if p.is_file()}
        client={p.relative_to(complex_output/"client14").as_posix():read(p)
                for p in (complex_output/"client14").rglob("*") if p.is_file()}
        report["complex_state_and_truth_application"]=pin(read(complex_output/"APPLICATION.json"))
        need(source["tools/current_runtime/source/manifest.json"]==manifest_raw,"final complete complex/truth manifest")
'''
 c=one(c,anchor,inserted+anchor)
 c=one(c,'sum(external.values())==24227','sum(external.values())==24240')
 new["assemble_current.py"]=c
 I=json.loads(old["INPUTS.json"]);base=D.obj("parent/source8.json")
 I["bridge8"]={"source82":base["after"],"client14":base["client_after"]}
 I["published_parent"]="67b6fe790cf73dbd85903755cfe1426ad7a9966a"
 I["schema"]="heptatorch.current96-five-published-packages-complex-state-truth.v1"
 I["dependencies"]["complex"]=dict(directory=root.name,files={n:pin((root/n).read_bytes())for n in("LOCK.json","MANIFEST.json","replay_local_static.py","PORTABLE_DATA.py","APPLY_COMPLEX_STATE_TRUTH.py")},
  timeout_seconds=1200,expected_status="PASS_CURRENT96_COMPLEX90_STATE_TYPED_TRUTH_PORTABLE")
 I["expected_native"]=D.obj("PACKAGE_BOUNDARY.json")["native"]
 new["INPUTS.json"]=enc(I)
 F=json.loads(old["FINAL96.json"]);F.update(source82=application["source82"],client14=application["client14"],summary=application["summary"],per_unit_external_calls=application["per_unit_external_calls"],original14_limits=application["original14_limits"])
 new["FINAL96.json"]=enc(F);new["manifest.json"]=D.raw("manifests/final11.json")
 new["README.md"]=("""# Current 96-file source and client entry\n\nThis entry composes five fixed packages: the all64 block-parameter projection, Mean overload metadata, the omitted-Mean backward repair, the client finalizer bridge, and the complex leaf state plus six-dtype scalar truth increment. It reconstructs all 82 source files and the matching 14 bridge clients, checks every original limit and whole-file identity, and runs each package's complete static replay.\n\nRun python3 -I -B -S assemble_current.py --output <new-directory> from a checkout containing the five sibling packages. Optional explicit --all64-package, --mean-package, --marker-package, --bridge-package, and --complex-package paths select those same pinned packages.\n\nSupplying both original --compiler and --linker paths additionally executes the original 64 compilers and one linker with all original limits. The exact expected image is 16,441,344 bytes, SHA256 ef3ea3b2d6b5cff5bc9dbf6d60379d973cec91fc5aaedf6f9719a8a27a321711. A source-only assembly does not execute this cold build, native tests, Torch, or SOURCE admission.\n\nThe package preserves the independent actual complete cold build, both 12-case complex state/factory runs, and both corrected 149-case truth runs. Its static replay checks those existing bytes without rerunning them. Canonical client changes are a separate exact four-file application; the entry always emits the matching bridge client. Full PyTorch compatibility and the unrelated 17 gates are not claimed.\n""").encode()
 manifest=json.loads(old["PACKAGE_MANIFEST.json"]);manifest["files"]={n:pin(b)for n,b in new.items()if n not in("LOCK.json","PACKAGE_MANIFEST.json")}
 new["PACKAGE_MANIFEST.json"]=enc(manifest);lock=json.loads(old["LOCK.json"]);lock["manifest"]=pin(new["PACKAGE_MANIFEST.json"]);new["LOCK.json"]=enc(lock)
 return new,dict(parent_commit="67b6fe790cf73dbd85903755cfe1426ad7a9966a",files=[delta(n,old[n],new[n])for n in sorted(old)if old[n]!=new[n]],unchanged=[dict(name=n,identity=pin(old[n]))for n in sorted(old)if old[n]==new[n]],original_cold65_function_and_limits_preserved=True,actual_source_or_cold_executed_by_derivation=False)
