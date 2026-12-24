"""Install the two complete Tensor methods over the pinned source6 client."""
import ast
from common import *
def materialize(package,source,output):
 package=pathlib.Path(package);source=pathlib.Path(source);output=pathlib.Path(output)
 proof=json.loads(read(package/"SOURCE_PROOF.json"));assert proof["status"]=="PASS_TWO_COMPLETE_METHODS_ONLY"
 assert members(source)==sorted(proof["before"])and len(proof["before"])==14
 before={n:read(source/n,e)for n,e in proof["before"].items()}
 changed=proof["changed_file"];assert changed=="heptatorch/_tensor.py"
 after=read(package/"client"/changed,proof["after"][changed]);block=proof["whole_added_block"].encode()
 assert after.count(block)==1 and after.replace(block,b"",1)==before[changed]
 oldast=ast.parse(before[changed]);newast=ast.parse(after)
 oldclass=next(x for x in oldast.body if isinstance(x,ast.ClassDef)and x.name=="Tensor")
 newclass=next(x for x in newast.body if isinstance(x,ast.ClassDef)and x.name=="Tensor")
 assert not any(isinstance(x,ast.FunctionDef)and x.name in proof["added_methods"]for x in oldclass.body)
 added=[x for x in newclass.body if isinstance(x,ast.FunctionDef)and x.name in proof["added_methods"]]
 assert {x.name for x in added}=={"softmax","log_softmax"}
 for node in added:
  body=b"".join(after.splitlines(keepends=True)[node.lineno-1:node.end_lineno]);e=proof["added_methods"][node.name]
  assert body.decode()==e["whole_source"]and pin(body)=={k:e[k]for k in("bytes","sha256")}
 newclass.body=[x for x in newclass.body if x not in added]
 assert ast.dump(newast,include_attributes=False)==ast.dump(oldast,include_attributes=False)
 assert not output.exists();output.mkdir(parents=True)
 for n,b in before.items():
  if n==changed:b=after
  assert pin(b)==proof["after"][n];put(output/n,b)
 assert members(output)==sorted(proof["after"])
 inverse={n:read(output/n,e)for n,e in proof["after"].items()};inverse[changed]=inverse[changed].replace(block,b"",1)
 assert inverse==before;stable()
 report={"status":"PASS_COMPLETE14_CLIENT_INVERSE","added_methods":["softmax","log_softmax"],"all_other_AST_unchanged":True,"all13_other_files_unchanged":True,"runtime_arithmetic_added_in_Python":False,"native_source_or_image_modified":False,"before":proof["before"],"after":proof["after"]}
 return report
