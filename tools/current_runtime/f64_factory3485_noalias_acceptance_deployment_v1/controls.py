#!/usr/bin/env python3
"""Finite source/input rejection controls; no compiler, native or Torch execution."""
import argparse,copy,hashlib,json,os,stat,subprocess,sys,traceback,types
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError("foundation controls: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--foundation",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated assertions")
 need(a.output.is_absolute()and not a.output.exists(),"fresh finite-control output");a.output.mkdir()
 raw=a.foundation.read_bytes();m=types.ModuleType("fixed_foundation_controls");m.__file__=str(a.foundation);exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 manifest_path=a.foundation.with_name("foundation-manifest.json");manifest_raw=manifest_path.read_bytes()
 need((len(manifest_raw),sha(manifest_raw))==(m.MANIFEST_BYTES,m.MANIFEST_SHA256),"entire fixed manifest")
 original=json.loads(manifest_raw);checks=[]
 def passed(name,fn):
  result=fn();checks.append(dict(name=name,expected="accept",actual="accept",result=result))
 def refused(name,fn):
  try:fn()
  except (ValueError,KeyError,UnicodeError,TypeError,IndexError)as error:
   checks.append(dict(name=name,expected="reject",actual="reject",exception=type(error).__name__,message=str(error)));return
  raise ValueError("accepted refusal control: "+name)
 def mutation(name,edit):
  value=copy.deepcopy(original);edit(value);refused(name,lambda:m.verify_manifest(value))
 report=dict(schema="heptatorch.noalias-original35.foundation-controls.v1",status="FAIL_FINITE_FOUNDATION_CONTROLS",
  python=sys.version,foundation_bytes=len(raw),foundation_sha256=sha(raw),manifest_bytes=len(manifest_raw),manifest_sha256=sha(manifest_raw),
  scope="finite source/input and local Git tracking controls only",compiler_executed=False,native_executed=False,Torch_executed=False,
  source_gates_executed=False,original35_executed=False,F64_executed=False,checks=checks)
 try:
  passed("entire_fixed_manifest",lambda:dict(files=len(m.verify_manifest(original))))
  batches=m.object_batches(original["files"])
  passed("all1889_objects_once_60_bounded_requests",lambda:dict(requests=len(batches),objects=sum(len(b)for b in batches),
   bytes=sum(r["size"]for b in batches for r in b),maximum_objects=max(map(len,batches)),maximum_bytes=max(sum(r["size"]for r in b)for b in batches)))
  need(len(batches)==60 and sum(len(b)for b in batches)==1889,"actual entire batching census")
  first=next(iter(original["files"]));strong=next(n for n,r in original["files"].items()if "sha256"in r)
  mutation("different_fixed_commit",lambda v:v.update(commit="0"*40))
  mutation("moving_original_ref",lambda v:v["files"][first].update(git_ref="main"))
  mutation("missing_original_file",lambda v:v["files"].pop(first))
  mutation("smaller_claimed_population",lambda v:v.update(expected_files=2129))
  mutation("changed_complete_byte_count",lambda v:v.update(expected_bytes=m.BYTES-1))
  mutation("changed_unique_object_population",lambda v:v.update(expected_unique_objects=1888))
  mutation("changed_original_strong_population",lambda v:v.update(original_sha256_contracts=523))
  mutation("negative_file_size",lambda v:v["files"][first].update(bytes=-1))
  mutation("boolean_file_size",lambda v:v["files"][first].update(bytes=True))
  mutation("wrong_Git_object_format",lambda v:v["files"][first].update(git_blob_sha1="z"*40))
  mutation("symlink_Git_mode",lambda v:v["files"][first].update(git_mode="120000",mode=0o777))
  mutation("changed_physical_mode",lambda v:v["files"][first].update(mode=0o600))
  mutation("remove_original_sha_contract",lambda v:v["files"][strong].pop("sha256"))
  mutation("duplicate_original_role",lambda v:v["files"][strong]["original_roles"].append(v["files"][strong]["original_roles"][0]))
  mutation("unknown_original_role",lambda v:v["files"][strong]["original_roles"].append("reduced-case-domain"))
  mutation("remove_complete_package",lambda v:v["directories"].pop())
  mutation("duplicate_package",lambda v:v["directories"].__setitem__(0,v["directories"][1]))
  mutation("duplicate_individual_path",lambda v:v["individual_paths"].__setitem__(0,v["individual_paths"][1]))
  mutation("uncovered_individual_path",lambda v:v["individual_paths"].__setitem__(0,"other/unfixed.py"))
  for name in ("",".","..","../outside","a/../b","a//b","/absolute",".git/config","ordinary/.git/config","trailing/"):
   refused("noncanonical_path_"+repr(name),lambda name=name:m.relative(name))
  raw_a=b"whole\x00binary\xffbody";raw_b=b"";rows={
   "inputs/a.bin":dict(bytes=len(raw_a),git_blob_sha1=m.git(raw_a),sha256=sha(raw_a)),
   "inputs/b.bin":dict(bytes=0,git_blob_sha1=m.git(raw_b),sha256=sha(raw_b))}
  payload=b"".join((r["git_blob_sha1"]+" blob "+str(r["bytes"])+"\n").encode()+body+b"\n"for (_,r),body in zip(sorted(rows.items()),(raw_a,raw_b)))
  got=[]
  passed("complete_binary_and_empty_payload_frames",lambda:m.consume_payload(payload,rows,lambda name,row,data:got.append((name,bytes(data)))))
  need(got==[("inputs/a.bin",raw_a),("inputs/b.bin",raw_b)],"whole frame payloads preserved")
  refused("truncated_payload",lambda:m.consume_payload(payload[:-1],rows,lambda *x:None))
  refused("extra_payload",lambda:m.consume_payload(payload+b"extra",rows,lambda *x:None))
  refused("altered_payload_byte",lambda:m.consume_payload(payload.replace(b"whole",b"Whole",1),rows,lambda *x:None))
  wrong=copy.deepcopy(rows);wrong["inputs/a.bin"]["sha256"]="0"*64
  refused("wrong_original_strong_payload_pin",lambda:m.consume_payload(payload,wrong,lambda *x:None))
  tree=(b"100644 blob "+rows["inputs/a.bin"]["git_blob_sha1"].encode()+b"\tinputs/a.bin\x00")
  passed("whole_NUL_tree",lambda:m.parse_tree(tree))
  refused("tree_without_terminal_NUL",lambda:m.parse_tree(tree[:-1]))
  refused("duplicate_tree_member",lambda:m.parse_tree(tree+tree))
  refused("symlink_tree_member",lambda:m.parse_tree(tree.replace(b"100644",b"120000")))
  refused("tree_kind_mode_disagreement",lambda:m.parse_tree(tree.replace(b"100644",b"040000")))
  sample=a.output/"sample";sample.mkdir();m.put(sample/"inputs/a.bin",raw_a);m.put(sample/"inputs/b.bin",raw_b)
  passed("complete_physical_sample_census",lambda:m.census(sample,rows))
  passed("stable_complete_regular_file",lambda:dict(bytes=len(m.stable(sample/"inputs/a.bin")[0])))
  os.symlink(sample/"inputs/a.bin",a.output/"linked")
  refused("symlink_input",lambda:m.stable(a.output/"linked"))
  os.link(sample/"inputs/a.bin",a.output/"hardlinked")
  refused("multiple_link_input",lambda:m.stable(sample/"inputs/a.bin"))
  (a.output/"hardlinked").unlink()
  m.put(sample/"extra",b"unlisted")
  refused("extra_physical_file",lambda:m.census(sample,rows))
  # Real local Git validates scoped tree semantics and force-add of original ignored members.
  repo=a.output/"local-git";repo.mkdir();calls=[]
  def git(args):
   argv=["git","-c","core.hooksPath=/dev/null","-c","core.autocrlf=false","-C",str(repo),*args]
   r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
   calls.append(dict(argv=argv,exit_code=r.returncode,stdout_hex=r.stdout.hex(),stderr_hex=r.stderr.hex()))
   need(r.returncode==0,"ordinary local Git control");return r.stdout
  git(["init","--template="]);(repo/".gitignore").write_text("ignored.bin\n")
  for n,b in (("one/p.py",b"one"),("one/deep/q.py",b"two"),("two/r.py",b"three"),("ignored.bin",b"four")):m.put(repo/n,b)
  git(["add","--force","--all"]);tree_oid=git(["write-tree"]).decode().strip()
  selected=m.parse_tree(git(["ls-tree","-r","-z","--full-tree",tree_oid,"--","one","ignored.bin"]))
  need(set(selected)=={"one/p.py","one/deep/q.py","ignored.bin"},"real recursive full package plus individual path")
  package=m.parse_tree(git(["ls-tree","-d","-z","--full-tree",tree_oid,"--","one"]))
  need(set(package)=={"one"}and package["one"]["type"]=="tree","real exact package tree root")
  passed("real_local_Git_scope_and_force_tracking",lambda:dict(selected=selected,package=package,processes=calls))
  need(a.foundation.read_bytes()==raw and manifest_path.read_bytes()==manifest_raw,"all complete source inputs unchanged")
  report.update(status="PASS_FINITE_FOUNDATION_CONTROLS_ONLY",positive_controls=sum(x["expected"]=="accept"for x in checks),
   refusal_controls=sum(x["expected"]=="reject"for x in checks),all_fixed_inputs_unchanged=True)
 except BaseException:report["error"]=traceback.format_exc()
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k]for k in ("status","foundation_sha256","positive_controls","refusal_controls")if k in report}),flush=True)
 return 0 if report["status"]=="PASS_FINITE_FOUNDATION_CONTROLS_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
