"""Produce the explicit isolated-pair profile source from complete fixed inputs."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL_ROOT=HERE/"basis/repository/tools/current_runtime/f64_factory3485_noalias_profile_v1"
ORIGINAL_MANIFEST=HERE/"original-basis.json"
EXPECTED_FILES={"read_pair.py","isolation.py","basis-binding.py","basis-custody.py","reader-inverse.json","inputs.json"}
RELATIVE="tools/current_runtime/f64_factory3485_noalias_profile_v1"
REPORTS="reports/f64_factory3485_noalias_profile_v1/isolated-reader-v2"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("whole isolated-pair profile generation: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(value):return{k:getattr(value,k)for k in FIELDS}
def record(path):
 path=Path(path);before=path.lstat()
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)and before.st_nlink==1,
      "ordinary canonical whole source")
 raw=path.read_bytes();need(physical(path.lstat())==physical(before)and len(raw)==before.st_size,"unchanged whole source")
 return raw,dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode),
  git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),physical_identity=physical(before))
def save(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(0o644);actual,row=record(path);need(actual==raw,"whole saved generated source")
 return row
def definitions(raw):
 text=raw.decode();return[(n.name,ast.get_source_segment(text,n))for n in ast.parse(text).body
  if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--pair-root",type=Path,required=True)
 parser.add_argument("--expected-reader-lock-sha256",required=True)
 parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args();package=args.pair_root.resolve(strict=True);out=args.output
 need(out.is_absolute()and out.parent.resolve(strict=True)==out.parent and not out.exists(),"new complete generation root")
 before={};payload={}
 for name in sorted(EXPECTED_FILES):
  raw,row=record(package/name);need(row["mode"]==0o644,"ordinary reviewed reader source mode")
  before[name]=row;payload[name]=raw
 need(sha(payload["inputs.json"])==args.expected_reader_lock_sha256,"entire explicitly selected reviewed reader lock")
 lock=json.loads(payload["inputs.json"])
 need(set(lock["files"])==EXPECTED_FILES-{"inputs.json"},"the complete six-file reviewed runtime package")
 for name,row in lock["files"].items():
  need(row=={k:before[name][k]for k in("bytes","sha256","mode")},"every whole locked reviewed source")
 original,original_row=record(ORIGINAL_ROOT/"profile.py")
 basis_manifest,basis_record=record(ORIGINAL_MANIFEST)
 generator_path=HERE/"derive_pair_profile.py";generator_raw,generator_row=record(generator_path)
 module=type(sys)("explicit_whole_isolated_pair_profile_generator");module.__file__=str(generator_path)
 exec(compile(generator_raw,str(generator_path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 pins={name:{k:row[k]for k in("bytes","sha256","mode")}for name,row in before.items()}
 derived,proof=module.derive(original,pins)
 restored=derived
 for edit in reversed(proof["edits"]):
  position=edit["offset"];left=edit["before"].encode();right=edit["after"].encode()
  need(restored[position:position+len(right)]==right,"independent entire inverse span")
  restored=restored[:position]+left+restored[position+len(right):]
 need(restored==original,"independent complete 36bf profile inverse")
 old,new=definitions(original),definitions(derived)
 need([n for n,_ in old]==[n for n,_ in new]
      and [a[0]for a,b in zip(old,new,strict=True)if a!=b]==["whole_pair_reader"],
      "all other twenty-two full definitions unchanged")
 need(len(proof["edits"])==5 and len(proof["unchanged_complete_definitions"])==22,"exact explicit process-routing edit population")
 compile(derived,"<complete-derived-profile>","exec",dont_inherit=True,optimize=0)
 old_reader=payload["basis-binding.py"];new_reader=payload["read_pair.py"]
 inverse=json.loads(payload["reader-inverse.json"]);restored_reader=new_reader
 for edit in reversed(inverse["edits"]):
  position=edit["offset"];left=edit["before"].encode();right=edit["after"].encode()
  need(restored_reader[position:position+len(right)]==right,"complete actual reader inverse span")
  restored_reader=restored_reader[:position]+left+restored_reader[position+len(right):]
 need(restored_reader==old_reader and sha(old_reader)=="0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a",
      "entire unchanged original 8251 cold reader")
 old_definitions=definitions(old_reader);new_definitions=dict(definitions(new_reader))
 need(all(new_definitions.get(name)==body for name,body in old_definitions),"all original ten reader function bodies retained")
 reader_tree=ast.parse(old_reader);isolation_tree=ast.parse(payload["isolation.py"])
 pair=next(n for n in reader_tree.body if isinstance(n,ast.FunctionDef)and n.name=="pair")
 renderer=next(n for n in isolation_tree.body if isinstance(n,ast.FunctionDef)and n.name=="original_pair_values")
 original_return=next(n.value for n in pair.body if isinstance(n,ast.Return))
 new_return=next(n.value for n in renderer.body if isinstance(n,ast.Return))
 need(ast.dump(original_return,include_attributes=False)==ast.dump(new_return,include_attributes=False),
      "every original main return field and value expression retained")
 original_text=old_reader.decode();isolation_text=payload["isolation.py"].decode()
 start=original_text.index('    top = K.parse_json(K.read(first / "build.json")[0])',original_text.index("def pair("))
 end=original_text.index('    K.need(K.same(left, bind(',start)
 block=original_text[start:end]
 need(isolation_text.count(block)==1 and len(block.encode())==1136,
      "the whole original 96-file comparison block is unchanged")
 after={name:record(package/name)[1]for name in EXPECTED_FILES}
 need(before==after and record(ORIGINAL_ROOT/"profile.py")[0]==original
      and record(generator_path)[0]==generator_raw,"all complete generation inputs unchanged")
 out.mkdir(mode=0o755);produced={}
 for relative,raw in {
  RELATIVE+"/profile.py":derived,
  RELATIVE+"/isolated-pair-basis/profile.py":original,
  RELATIVE+"/derive_isolated_pair_profile.py":generator_raw,
  RELATIVE+"/isolated-pair-derivation.json":encoded(proof),
  REPORTS+"/generation/executed.py":Path(__file__).read_bytes(),
  REPORTS+"/generation/original-basis.json":basis_manifest,
 }.items():produced[relative]=save(out/relative,raw)
 report=dict(
  schema="heptatorch.noalias3485.isolated-pair-profile-complete-source-generation.v2",
  status="PASS_EXPLICIT_ISOLATED_PAIR_PROFILE_SOURCE_AND_WHOLE_INVERSES_ONLY",
  original_profile=original_row,original_26_file_basis_manifest=basis_record,
  generator=generator_row,source_owned_reader_inputs=before,
  expected_reader_lock_sha256=args.expected_reader_lock_sha256,
  entire_original_profile_inverse_verified=True,profile_edits=5,
  changed_complete_profile_definitions=["whole_pair_reader"],
  unchanged_complete_profile_definitions=[a[0]for a,b in zip(old,new,strict=True)if a==b],
  entire_original_cold_reader_inverse_verified=True,
  all_ten_original_cold_reader_functions_unchanged=True,
  entire_original96_comparison=dict(bytes=len(block.encode()),sha256=sha(block.encode())),
  original_pair_return_ast_unchanged=True,
  all_complete_generation_inputs_unchanged=True,
  produced=produced,python_implementation=sys.implementation.name,python_version=sys.version,
  actual_reader_source_loaded_for_execution=False,
  source_owned_reader_executed=False,profile_admission_executed=False,
  native_executed=False,Torch_executed=False,
  original_cold_receipts_modified=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 report_record=save(out/(REPORTS+"/generation/report.json"),encoded(report))
 print(json.dumps(dict(status=report["status"],profile=produced[RELATIVE+"/profile.py"],
                       report=report_record),sort_keys=True))
if __name__=="__main__":main()
