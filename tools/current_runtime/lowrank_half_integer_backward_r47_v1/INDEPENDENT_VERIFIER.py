import hashlib,re,collections
BEFORE={"bytes":1367,"sha256":"1cf6e98aa1c7d0f9a31dabe6beebb4270075c9bdfa996e4c706a27224fa60f32"}
AFTER={"bytes":3722,"sha256":"4602ec354ed3fc487a03ec3f86cb6c55089bb74e704ef4ab75f12486e8f15dde"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def split(raw):
 assert raw.endswith(b"end\n")
 body=raw[:-4];matches=list(re.finditer(rb"(?m)^block ([A-Za-z0-9_]+)\(",body))
 assert matches
 blocks={m.group(1).decode():body[m.start():matches[i+1].start()if i+1<len(matches)else len(body)]for i,m in enumerate(matches)}
 assert len(blocks)==len(matches)
 return body[:matches[0].start()],blocks
def verify(before,after):
 assert pin(before)==BEFORE and pin(after)==AFTER
 bh,b=split(before);ah,a=split(after);assert bh==ah
 extra={"integer_domain","integer_header","integer_seed_valid","integer_shape","integer_missing"}
 assert set(a)==set(b)|extra and not set(b)&extra
 for n,raw in b.items():
  expected=raw
  if n=="b2":
   old=b"  branch v15 b3(v9) b4(v9,v10,v11)\n";new=b"  branch v15 integer_domain(v9,v10,v11,v13) b4(v9,v10,v11)\n"
   assert raw.count(old)==1;expected=raw.replace(old,new,1)
  assert a[n]==expected,n
 new=b"".join(a[n]for n in ("integer_domain","integer_header","integer_seed_valid","integer_shape","integer_missing"))
 calls=collections.Counter(x.decode()for x in re.findall(rb'"function":"([^"]+)"',new))
 assert calls=={"dptr":1,"getw":3,"valid":1,"ranknmmad3128_shape_equal":1,"terror":1}
 operations=set(x.decode()for x in re.findall(rb" = ([A-Za-z0-9_.]+)\(",new))
 assert operations=={"const","call","compare.ge","compare.le","compare.ne","compare.eq","bool.and","bool.or","int.add.wrap","bit.or"}
 assert b'branch id_selected integer_header(id_s,id_node,id_seed) b3(id_s)'in a["integer_domain"]
 assert b'branch ih_selected integer_seed_valid(ih_s,ih_node,ih_seed) b3(ih_s)'in a["integer_header"]
 assert b'branch is_ok integer_shape(is_s,is_node,is_seed) b1()'in a["integer_seed_valid"]
 assert b'branch ish_ok integer_missing(ish_s) b3(ish_s)'in a["integer_shape"]
 assert b'const() {"value":12}'in a["integer_missing"]
 assert all(x in a["integer_header"]for x in (b'{"value":32}',b'{"value":40}',b'{"value":64}',b'compare.eq(ih_root,ih_node)',b'compare.eq(ih_flags,ih_zero)'))
 assert all(x in a["integer_domain"]for x in (b'{"value":1}',b'{"value":2}',b'{"value":9}',b'{"value":12}',b'compare.ne(id_seed,id_zero)'))
 return {"status":"PASS_EXACT_INTEGER_MISSING_GRAD_REJECTION_BODY","old_blocks_preserved_except_one_branch":len(b),"added_blocks":5,"existing_entry_valid_and_F32_path_unchanged":True,"integer_codes":[1,2,9,10,11,12],"requires_explicit_valid_same_shape_dtype_seed":True,"requires_untracked_kind0_own_root":True,"new_descriptor_or_gradient_writes":False}
