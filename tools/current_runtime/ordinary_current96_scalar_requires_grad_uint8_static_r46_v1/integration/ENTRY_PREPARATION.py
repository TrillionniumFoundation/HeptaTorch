"""Derive the six-package entry from the frozen SOURCE11 five-package entry."""
import difflib,hashlib,json,pathlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def one(raw,before,after):
 before=before.encode();after=after.encode();assert raw.count(before)==1
 return raw.replace(before,after,1)
def delta(name,before,after):
 a=before.decode().splitlines(keepends=True);z=after.decode().splitlines(keepends=True);edits=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(a=a,b=z,autojunk=False).get_opcodes():
  if tag!="equal":edits.append(dict(before_offset=len("".join(a[:i]).encode()),after_offset=len("".join(z[:k]).encode()),whole_before="".join(a[i:j]),whole_after="".join(z[k:l])))
 return dict(name=name,before=pin(before),after=pin(after),whole_before=before.decode(),whole_after=after.decode(),exact_edits=edits)
def derive(root,application,D):
 root=pathlib.Path(root);names=sorted(n[len("parent-entry/"):]for n in D.index if n.startswith("parent-entry/"))
 old={n:D.raw("parent-entry/"+n)for n in names};assert len(old)==8
 new=dict(old);c=old["assemble_current.py"]
 c=one(c,'"""Assemble five fixed packages, including complex leaf state and six-dtype scalar truth."""','"""Assemble six fixed packages with scalar protocols, requires-grad state and uint8 transport."""')
 c=one(c,'    parser.add_argument("--complex-package",type=Path)','    parser.add_argument("--complex-package",type=Path)\n    parser.add_argument("--scalar-package",type=Path)')
 c=one(c,'("complex",args.complex_package)):', '("complex",args.complex_package),("scalar",args.scalar_package)):')
 c=one(c,'            if name=="complex": continue  # Executed once below with the exact assembled bridge8 input.','            if name in ("complex","scalar"): continue  # Each runs once below with its exact preceding 82+14 input.')
 old_final='        need(source["tools/current_runtime/source/manifest.json"]==manifest_raw,"final complete complex/truth manifest")'
 inserted='''        need({n:pin(b) for n,b in source.items()}==inputs["source11"]["source82"] and
             {n:pin(b) for n,b in client.items()}==inputs["source11"]["client14"],
             "complete frozen SOURCE11 before sixth stage")
        scalar_base=out/"base-source11"
        for dirname,tree in (("source82",source),("client14",client)):
            for name,raw in sorted(tree.items()): write(scalar_base/dirname/relative(name),raw)
        write(scalar_base/"ASSEMBLED_FILES.json",encode(inputs["source11"]))
        scalar_path,scalar_spec,_=deps["scalar"]
        scalar_output=out/"replay"/"scalar"
        run_stage("scalar",[sys.executable,"-I","-B","-S",scalar_path/"replay_local_static.py",
                            "--base-assembly",scalar_base,"--complex-package",complex_path,
                            "--output",scalar_output],scalar_spec["timeout_seconds"])
        scalar_report=json.loads(read(scalar_output/"REPORT.json"))
        need(scalar_report["status"]==scalar_spec["expected_status"],"complete sixth static replay")
        report["stages"][-1]["report"]=pin(read(scalar_output/"REPORT.json"))
        source={p.relative_to(scalar_output/"source82").as_posix():read(p)
                for p in (scalar_output/"source82").rglob("*") if p.is_file()}
        client={p.relative_to(scalar_output/"client14").as_posix():read(p)
                for p in (scalar_output/"client14").rglob("*") if p.is_file()}
        report["scalar_requires_uint8_application"]=pin(read(scalar_output/"APPLICATION.json"))
        need(source["tools/current_runtime/source/manifest.json"]==manifest_raw,"final complete scalar/requires/uint8 manifest")'''
 c=one(c,old_final,inserted)
 c=one(c,'sum(external.values())==24240','sum(external.values())==24245')
 cold=lambda raw:raw.split(b"        if args.compiler:\n",1)[1].split(b"        for name,(path,spec,saved) in deps.items():\n",1)[0]
 assert cold(c)==cold(old["assemble_current.py"])
 new["assemble_current.py"]=c
 I=json.loads(old["INPUTS.json"]);base=D.obj("parent/INDEX.json")
 identities=lambda tree:{n:{k:p[k]for k in("bytes","sha256")}for n,p in tree.items()}
 I["source11"]=dict(source82=identities(base["source82"]),client14=identities(base["client14"]))
 I["schema"]="heptatorch.current96-six-published-packages-scalar-requires-uint8.v1"
 I["published_parent"]=D.obj("PACKAGE_BOUNDARY.json")["parent_commit"]
 I["dependencies"]["scalar"]=dict(directory=root.name,files={n:pin((root/n).read_bytes())for n in("LOCK.json","MANIFEST.json","replay_local_static.py","PORTABLE_DATA.py","APPLY_SCALAR_REQUIRES_UINT8.py")},
  timeout_seconds=1200,expected_status="PASS_CURRENT96_SCALAR_REQUIRES_UINT8_PORTABLE")
 I["expected_native"]=D.obj("PACKAGE_BOUNDARY.json")["native"]
 new["INPUTS.json"]=enc(I)
 F=json.loads(old["FINAL96.json"]);F.update(source82=application["source82"],client14=application["client14"],summary=application["summary"],per_unit_external_calls=application["per_unit_external_calls"],original14_limits=application["original14_limits"])
 new["FINAL96.json"]=enc(F);new["manifest.json"]=D.raw("combined/final-manifest.json")
 C=json.loads(old["DECLARED_CLI.json"]);assert C["timeout_seconds"]==3000 and C["memory_max_bytes"]==4294967296
 C["scalar_requires_uint8_applied"]=True;C["package_count"]=6
 new["DECLARED_CLI.json"]=enc(C)
 new["README.md"]=("""# Current 96-file source and client entry

This entry composes six fixed packages: all64 block-parameter projection, Mean overload metadata, the omitted-Mean backward repair, the client finalizer bridge, complex leaf state plus scalar truth, and scalar protocols plus requires-grad state and uint8 transport. It reconstructs all 82 source files and their matching 14 clients, checks complete file identities, and retains every original limit.

Run python3 -I -B -S assemble_current.py --output <new-directory> from a checkout containing the six sibling packages. Explicit --all64-package, --mean-package, --marker-package, --bridge-package, --complex-package and --scalar-package paths select the same pinned packages. The declared assembly budget remains 3000 seconds and 4 GiB. Each appended package receives its exact preceding 82+14 assembly.

Providing both original --compiler and --linker paths additionally runs the unchanged complete 64-compiler and one-linker build. Its expected image is 16,445,440 bytes, SHA256 e3a90c3646de92b4b27627d6287452e1184cde053b02a7c9ff7e163a49cb7d6c. A source-only assembly does not run that cold build, native tests, Torch or SOURCE admission.

The sixth package replays recorded evidence and preserves the original failures, full test methods, actual frames and Owner observations. Its declaration and actual assembly authority are separate records. Canonical requires_grad_ error mapping and uint8 exposure form a separate two-file client candidate, with recorded 26-case plus original-method and 52-by-8 native checks; this entry emits the matching client14. Finite checks do not close full PyTorch compatibility or the unrelated 17 gates.
""").encode()
 M=json.loads(old["PACKAGE_MANIFEST.json"]);M["files"]={n:pin(b)for n,b in new.items()if n not in("LOCK.json","PACKAGE_MANIFEST.json")}
 new["PACKAGE_MANIFEST.json"]=enc(M);L=json.loads(old["LOCK.json"]);L["manifest"]=pin(new["PACKAGE_MANIFEST.json"]);new["LOCK.json"]=enc(L)
 return new,dict(parent_commit=I["published_parent"],files=[delta(n,old[n],new[n])for n in sorted(old)if old[n]!=new[n]],unchanged=[dict(name=n,identity=pin(old[n]))for n in sorted(old)if old[n]==new[n]],original_complete_cold65_tail_byte_identical=True,original14_limits_preserved=True,declared_timeout_seconds=3000,memory_max_bytes=4294967296,actual_source_or_cold_executed_by_derivation=False)
