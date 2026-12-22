"""Apply the frozen numerical function delta to an aggregate HIA source.
This writes source only. Module placement and native compilation remain separate gates.
"""
import argparse,hashlib,json,pathlib,re

def sha(data):
    return hashlib.sha256(data).hexdigest()

def load_file(root,record):
    raw=(root/record["path"]).read_bytes()
    assert len(raw)==record["bytes"] and sha(raw)==record["sha256"],record["path"]
    return raw.decode()

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source",type=pathlib.Path,required=True)
    parser.add_argument("--output",type=pathlib.Path,required=True)
    args=parser.parse_args()
    assert not args.output.exists(),"preserve existing source"
    root=pathlib.Path(__file__).resolve().parent
    manifest=json.loads((root/"delta.json").read_text())
    original=args.source.read_text()
    source=original
    changes=[]
    for row in manifest["replacements"]:
        before=load_file(root,row["before"])
        after=load_file(root,row["after"])
        assert source.count(before)==1,row["before_name"]
        source=source.replace(before,after)
        changes.append({"before":row["before_name"],"after":row["after_name"]})
    hunk=manifest["view_value_hunk"]
    before=load_file(root,hunk["before"])
    after=load_file(root,hunk["after"])
    body=re.search(r"^fn f64permview_gradient_v1\(.*?^end\n",source,re.M|re.S)
    assert body is not None and body[0].count(before)==1,"view value block identity"
    replaced=body[0].replace(before,after)
    assert replaced.replace(after,before)==body[0],"unrelated view bytes changed"
    source=source[:body.start()]+replaced+source[body.end():]
    names=set(re.findall(r"^fn (\w+)\(",source,re.M))
    for row in manifest["additions"]:
        assert row["name"] not in names,row["name"]
        source=source.rstrip()+"\n"+load_file(root,row["body"])
        names.add(row["name"])
    all_names=re.findall(r"^fn (\w+)\(",source,re.M)
    assert len(all_names)==len(set(all_names)),"duplicate function"
    retired={row["before_name"] for row in manifest["replacements"] if row["before_name"]!=row["after_name"]}
    assert all(re.search(r"\b"+re.escape(name)+r"\b",source) is None for name in retired),"retired helper still referenced"
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(source)
    receipt={"schema":"heptatorch.f64-binary-v2.aggregate-source-delta.v1",
             "source_before_sha256":sha(original.encode()),
             "source_after_sha256":sha(source.encode()),
             "replacements":changes,"added_functions":[row["name"] for row in manifest["additions"]],
             "view_changed_block":"value","other_view_bytes_preserved":True,
             "function_count":len(all_names),"native_compilation_performed":False,
             "numerical_qualification":"OPEN"}
    args.output.with_name(args.output.name+".delta.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    print(json.dumps(receipt,sort_keys=True))

if __name__=="__main__":
    main()
