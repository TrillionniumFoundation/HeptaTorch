"""Exact one-site successor of the frozen complete original33 source runner."""
import argparse,ast,hashlib,json
from pathlib import Path
BEFORE_SHA="652231b2db3d9a602c4743045f535b1dcf1a1119846e0ff184d5e2314acb4511"
OLD=b"        return observer.frozen_reader(ROOT, inputs)\n"
NEW=(b"        with observer.frozen_reader(ROOT, inputs):\n"
     b"            pass\n"
     b"        return dict(reader_context_entered=True, reader_context_exited=True,\n"
     b"                    native_execution_performed=False)\n")
def sha(b):return hashlib.sha256(b).hexdigest()
def apply(raw):
 if sha(raw)!=BEFORE_SHA or raw.count(OLD)!=1:raise ValueError("exact complete original33 source required")
 result=raw.replace(OLD,NEW,1)
 if result.count(NEW)!=1 or result.replace(NEW,OLD,1)!=raw:raise ValueError("complete inverse failed")
 oldtree,newtree=ast.parse(raw),ast.parse(result)
 assertions=lambda t:[ast.dump(n,include_attributes=False) for n in ast.walk(t) if isinstance(n,ast.Assert)]
 if assertions(oldtree)!=assertions(newtree):raise ValueError("original assertions changed")
 return result
def inverse(raw):
 if raw.count(NEW)!=1:raise ValueError("exact single successor site required")
 old=raw.replace(NEW,OLD,1)
 if sha(old)!=BEFORE_SHA or apply(old)!=raw:raise ValueError("complete predecessor differs")
 return old
def main():
 p=argparse.ArgumentParser();p.add_argument("--before",type=Path,required=True);p.add_argument("--after",type=Path,required=True);a=p.parse_args()
 raw=a.before.read_bytes();new=apply(raw)
 with a.after.open("xb") as f:f.write(new)
 print(json.dumps({"status":"PASS_EXACT_PUBLIC192_CONTEXT_SUCCESSOR","before":{"bytes":len(raw),"sha256":sha(raw)},"after":{"bytes":len(new),"sha256":sha(new)},"whole_inverse_exact":inverse(new)==raw,"native_executed":False,"source33_qualified":False},sort_keys=True))
if __name__=="__main__":main()
