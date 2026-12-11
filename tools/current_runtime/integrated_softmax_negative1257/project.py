#!/usr/bin/env python3
"""Exact three-input union of frozen Softmax1253 and F32 Neg1221."""
import argparse,gzip,hashlib,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
COMMON="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
SELECTED="b789a2a575d9f4f8f59d414eff42eb30a52c78b92bd991ab6a389a96cf2907a8"
NEGATIVE="d2e8dac716b683858138388a46c93093fc6b1c369750fb746565194667eb8ede"
CANDIDATE="d624a5b5a0a731e4401732dd382a4647aacd8a98f37ea36b00427ad516f1b793"
CONTRACT="1e022e7114f06f51f711d2349893591d9b1d1a5b607d67b0f4fa266d1c60145b"
CHANGED=("unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets")
ADDED=("negative_layout_previous_unary","negative_layout_previous_incoming_describe","native_f32_negative_preserve","native_negative_incoming_layout")
def need(value,message):
 if not value:raise ValueError("Softmax/Neg exact union: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 path=Path(path).absolute();a=path.lstat()
 need(path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical regular single-link input")
 raw=path.read_bytes();b=path.lstat()
 signature=lambda st:(st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
 need(signature(a)==signature(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"stable complete input")
 return raw
def contract():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"unoptimized CPython3.12 -I -S -B")
 return json.loads(read(HERE/"source-contract.json",CONTRACT))
def parts(raw,expected):
 matches=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S))
 need(len(matches)==expected,"complete function population")
 bodies={m[1].decode():m[0]for m in matches}
 need(len(bodies)==len(matches),"unique whole functions")
 prefix=raw[:matches[0].start()]
 need(prefix+b"".join(bodies.values())==raw,"all source bytes parsed without separators")
 return prefix,bodies
def inputs(selected,negative,common):
 need(sha(selected)==SELECTED and sha(negative)==NEGATIVE and sha(common)==COMMON,"three exact complete parents")
 ap,a=parts(selected,1253);np,n=parts(negative,1221);cp,c=parts(common,1217)
 need(ap==np==cp,"unchanged complete source prefix")
 need(set(c)<=set(a)and set(n)==set(c)|set(ADDED),"exact parent membership")
 need({name for name in c if n[name]!=c[name]}==set(CHANGED),"all and only three Neg substitutions")
 need(all(a[name]==c[name]for name in CHANGED),"no conflicting changed target")
 need(not(set(ADDED)&set(a))and list(n)[-4:]==list(ADDED),"no conflicting additions and fixed order")
 return ap,a,n,c
def construct(selected,negative,common):
 c=contract();prefix,a,n,base=inputs(selected,negative,common)
 result=dict(a)
 for name in CHANGED:result[name]=n[name]
 for name in ADDED:result[name]=n[name]
 raw=prefix+b"".join(result.values())
 need(sha(raw)==CANDIDATE and c["source_sha256"]==CANDIDATE,"exact combined source")
 parts(raw,1257)
 return raw
def recover_selected(candidate,common):
 contract();need(sha(candidate)==CANDIDATE and sha(common)==COMMON,"exact inverse inputs")
 prefix,new=parts(candidate,1257);cp,base=parts(common,1217)
 need(prefix==cp and list(new)[-4:]==list(ADDED),"complete source ordering")
 prior=dict(new)
 for name in ADDED:prior.pop(name)
 for name in CHANGED:prior[name]=base[name]
 raw=prefix+b"".join(prior.values())
 need(sha(raw)==SELECTED,"whole selected1253 inverse")
 return raw
def recover_negative(candidate,common):
 contract();need(sha(candidate)==CANDIDATE and sha(common)==COMMON,"exact peer inverse inputs")
 prefix,new=parts(candidate,1257);cp,base=parts(common,1217)
 need(prefix==cp,"complete peer prefix")
 peer=dict(base)
 for name in CHANGED:peer[name]=new[name]
 for name in ADDED:peer[name]=new[name]
 raw=prefix+b"".join(peer.values())
 need(sha(raw)==NEGATIVE,"whole independent Neg1221 inverse")
 return raw
def verify_union(candidate,selected,negative,common):
 need(construct(selected,negative,common)==candidate,"complete forward reconstruction")
 need(recover_selected(candidate,common)==selected and recover_negative(candidate,common)==negative,"both complete parent inverses")
 _,a=parts(selected,1253);_,new=parts(candidate,1257)
 need({n for n in a if a[n]!=new[n]}==set(CHANGED)and set(new)-set(a)==set(ADDED),"exact union delta")
 return dict(status="PASS_REVERSIBLE_SOURCE_UNION_ONLY",source_sha256=CANDIDATE,selected_source_sha256=SELECTED,negative_source_sha256=NEGATIVE,common_source_sha256=COMMON,functions=1257,unchanged_selected_functions=1250,changed_functions=list(CHANGED),added_functions=list(ADDED),complete_selected_inverse=True,complete_negative_inverse=True,whole_original800_admission_performed=False,cold_build_performed=False,native_execution_performed=False,full_pytorch_rewrite_complete=False)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in("selected","negative","common","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();selected=read(a.selected,SELECTED);negative=read(a.negative,NEGATIVE);common=read(a.common,COMMON)
 candidate=construct(selected,negative,common);report=verify_union(candidate,selected,negative,common)
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(candidate)
 (a.output/"aggregate.hepta.gz").write_bytes(gzip.compress(candidate,compresslevel=9,mtime=0))
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
