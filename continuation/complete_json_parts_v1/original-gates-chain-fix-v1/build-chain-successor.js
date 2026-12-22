const CHAIN_EDITS={
  "typed/common": [
    {
      "label": "same complete bounded physical-parts helpers",
      "before": "def sources(contract_sha,reference=False):",
      "after": "COMPLETE_JSON_PARTS_SCHEMA=\"heptatorch.complete-json-physical-parts.v1\"\nCOMPLETE_JSON_PARTS_RECEIPT=\"heptatorch.complete-json-physical-parts-receipt.v1\"\nCOMPLETE_JSON_MEMBER_CAP=1<<24\nCOMPLETE_JSON_PART_BYTES=1<<20\n\ndef verify_complete_json_parts(path,receipt,raw):\n    \"\"\"Verify every original byte against bounded physical members, without a lossy projection.\"\"\"\n    path=Path(path).absolute()\n    need(type(raw) is bytes and type(receipt) is dict\n         and set(receipt)=={\"schema\",\"logical_identity\",\"manifest\"}\n         and receipt[\"schema\"]==COMPLETE_JSON_PARTS_RECEIPT\n         and receipt[\"logical_identity\"]==identity(raw),\n         \"complete logical JSON identity and exact parts receipt\")\n    fact=receipt[\"manifest\"]\n    need(type(fact) is dict and set(fact)=={\"path\",\"identity\",\"physical\"}\n         and fact[\"path\"]==str(path) and set(fact[\"physical\"])==set(FIELDS)\n         and type(fact[\"identity\"].get(\"bytes\")) is int\n         and 0<fact[\"identity\"][\"bytes\"]<=COMPLETE_JSON_MEMBER_CAP,\n         \"one complete bounded manifest and original physical fields\")\n    manifest_raw,actual=whole(path,fact[\"identity\"])\n    need(actual==fact and fact[\"physical\"][\"st_nlink\"]==1,\n         \"complete manifest physical identity is unchanged\")\n    manifest=decode(manifest_raw)\n    need(encode(manifest)==manifest_raw and type(manifest) is dict\n         and set(manifest)=={\"schema\",\"logical_name\",\"logical_identity\",\"member_cap_bytes\",\n                            \"part_bytes\",\"parts\"}\n         and manifest[\"schema\"]==COMPLETE_JSON_PARTS_SCHEMA\n         and manifest[\"logical_name\"]==path.name\n         and manifest[\"logical_identity\"]==identity(raw)\n         and type(manifest[\"member_cap_bytes\"]) is int\n         and manifest[\"member_cap_bytes\"]==COMPLETE_JSON_MEMBER_CAP\n         and type(manifest[\"part_bytes\"]) is int\n         and manifest[\"part_bytes\"]==COMPLETE_JSON_PART_BYTES,\n         \"entire exact JSON manifest, logical identity and unchanged member bound\")\n    rows=manifest[\"parts\"]\n    need(type(rows) is list and len(rows)==(len(raw)+COMPLETE_JSON_PART_BYTES-1)//COMPLETE_JSON_PART_BYTES\n         and len(rows)>0,\"all and only complete logical JSON parts\")\n    directory=path.with_name(path.name+\".parts\")\n    need(directory.resolve(strict=True)==directory and directory.is_dir()\n         and not directory.is_symlink(),\"canonical separate complete parts directory\")\n    expected_names={\"%06d.bin\"%index for index in range(len(rows))}\n    need({item.name for item in directory.iterdir()}==expected_names,\n         \"no missing or undeclared physical JSON part\")\n    offset=0\n    for index,row in enumerate(rows):\n        filename=\"%06d.bin\"%index\n        need(type(row) is dict and set(row)=={\"ordinal\",\"offset\",\"file\"}\n             and type(row[\"ordinal\"]) is int and row[\"ordinal\"]==index\n             and type(row[\"offset\"]) is int and row[\"offset\"]==offset,\n             \"ordered unique contiguous whole JSON parts\")\n        part=directory/filename;part_fact=row[\"file\"]\n        size=min(COMPLETE_JSON_PART_BYTES,len(raw)-offset)\n        need(type(part_fact) is dict and set(part_fact)=={\"path\",\"identity\",\"physical\"}\n             and part_fact[\"path\"]==str(part) and set(part_fact[\"physical\"])==set(FIELDS)\n             and type(part_fact[\"identity\"].get(\"bytes\")) is int\n             and part_fact[\"identity\"][\"bytes\"]==size\n             and 0<size<=COMPLETE_JSON_PART_BYTES<=COMPLETE_JSON_MEMBER_CAP,\n             \"one exact part path, byte extent and original member cap\")\n        piece,current=whole(part,part_fact[\"identity\"])\n        need(current==part_fact and part_fact[\"physical\"][\"st_nlink\"]==1\n             and piece==raw[offset:offset+size],\n             \"every original logical byte and all seven physical fields match\")\n        offset+=size\n    need(offset==len(raw),\"complete original JSON reaches its exact final byte\")\n    need(whole(path,fact[\"identity\"])[1]==fact\n         and {item.name for item in directory.iterdir()}==expected_names,\n         \"complete manifest and part population remain unchanged after readback\")\n    for row in rows:\n        current=Path(row[\"file\"][\"path\"]).lstat()\n        need(all(getattr(current,key)==row[\"file\"][\"physical\"][key] for key in FIELDS),\n             \"every complete part retains all original physical fields after readback\")\n    return receipt\n\ndef write_complete_json_parts(path,value,progress):\n    \"\"\"Keep the complete encoded value; the named JSON file is an explicit physical-parts manifest.\"\"\"\n    path=Path(path).absolute()\n    need(type(progress) is dict and not progress,\"fresh caller-retained complete-storage progress\")\n    progress.update(status=\"ENCODING_COMPLETE_ORIGINAL_JSON\",logical_path=str(path),\n                    complete_parts=[])\n    raw=encode(value)\n    progress.update(status=\"CREATING_COMPLETE_PARTS\",logical_identity=identity(raw),\n                    member_cap_bytes=COMPLETE_JSON_MEMBER_CAP,part_bytes=COMPLETE_JSON_PART_BYTES)\n    need(path.resolve()==path and not path.exists() and not path.is_symlink(),\n         \"fresh canonical complete JSON manifest; no overwrite or resume\")\n    path.parent.mkdir(parents=True,exist_ok=True)\n    directory=path.with_name(path.name+\".parts\")\n    need(not directory.exists() and not directory.is_symlink(),\n         \"fresh independent complete JSON parts directory\")\n    directory.mkdir()\n    rows=[]\n    for index,offset in enumerate(range(0,len(raw),COMPLETE_JSON_PART_BYTES)):\n        part=directory/(\"%06d.bin\"%index)\n        progress[\"pending_part\"]=dict(ordinal=index,offset=offset,path=str(part))\n        piece=raw[offset:offset+COMPLETE_JSON_PART_BYTES]\n        need(0<len(piece)<=COMPLETE_JSON_PART_BYTES<=COMPLETE_JSON_MEMBER_CAP,\n             \"every complete physical member retains the original16MiB cap\")\n        fact=B.write_bytes(part,piece)\n        need(fact[\"physical\"][\"st_nlink\"]==1,\"new complete part has one physical link\")\n        row=dict(ordinal=index,offset=offset,file=fact)\n        rows.append(row);progress[\"complete_parts\"].append(row)\n        del progress[\"pending_part\"]\n    manifest=dict(schema=COMPLETE_JSON_PARTS_SCHEMA,logical_name=path.name,\n        logical_identity=identity(raw),member_cap_bytes=COMPLETE_JSON_MEMBER_CAP,\n        part_bytes=COMPLETE_JSON_PART_BYTES,parts=rows)\n    progress[\"status\"]=\"WRITING_COMPLETE_MANIFEST\"\n    manifest_fact=write(path,manifest)\n    progress[\"complete_manifest\"]=manifest_fact\n    receipt=dict(schema=COMPLETE_JSON_PARTS_RECEIPT,logical_identity=identity(raw),\n                 manifest=manifest_fact)\n    verify_complete_json_parts(path,receipt,raw)\n    progress[\"status\"]=\"COMPLETE_EXACT_JSON_PARTS_READ_BACK\"\n    return receipt\n\ndef sources(contract_sha,reference=False):",
      "occurrences": 1
    }
  ],
  "typed/run": [
    {
      "label": "complete before proof physical parts",
      "before": "        report[\"complete_new_image_admission_before\"]=C.write(out/\"new-image-before.json\",image[\"proof\"])",
      "after": "        report[\"complete_new_image_admission_before\"]=C.write_complete_json_parts(\n            out/\"new-image-before.json\",image[\"proof\"],\n            report.setdefault(\"complete_new_image_admission_before_storage\",{}))",
      "occurrences": 1
    },
    {
      "label": "retain all old SOURCE predicates and require separate actual file controls",
      "before": "            and source[\"complete_NON_NATIVE_controls\"][\"status\"]==\"PASS_FINITE_NON_NATIVE_CONTROLS\",",
      "after": "            and source[\"complete_NON_NATIVE_controls\"][\"status\"]==\"PASS_FINITE_NON_NATIVE_CONTROLS\"\n            and source[\"complete_json_parts_controls\"]==18,",
      "occurrences": 1
    },
    {
      "label": "complete after proof and terminal before proof recheck",
      "before": "        report[\"complete_new_image_admission_after\"]=C.write(out/\"new-image-after.json\",after)",
      "after": "        report[\"complete_new_image_admission_after\"]=C.write_complete_json_parts(\n            out/\"new-image-after.json\",after,\n            report.setdefault(\"complete_new_image_admission_after_storage\",{}))\n        C.verify_complete_json_parts(out/\"new-image-before.json\",\n            report[\"complete_new_image_admission_before\"],C.encode(image[\"proof\"]))",
      "occurrences": 1
    }
  ],
  "typed/check_source": [
    {
      "label": "eighteen real IO controls unchanged from first sealed implementation",
      "before": "def main():",
      "after": "def complete_json_parts_controls(env,report,out):\n    \"\"\"Real file IO and actual writer/verifier, with one declared write-fault injection; no native backend.\"\"\"\n    rows=report[\"complete_json_parts_control_results\"]\n    root=Path(out)/\"complete-json-parts-controls\";root.mkdir()\n    def passed(label,detail):\n        rows.append(dict(name=label,passed=True,classification=\"NON_NATIVE_REAL_FILE_IO\",\n                         complete_detail=detail))\n    def refused(label,callback,detail):\n        try:\n            callback()\n        except (ValueError,OSError) as error:\n            rows.append(dict(name=label,passed=True,classification=\"NON_NATIVE_REAL_FILE_IO_REFUSAL\",\n                             complete_detail=detail,complete_exception=C.error(error)))\n        else:\n            raise ValueError(\"required complete JSON parts refusal did not occur: \"+label)\n    large=dict(payload=\"x\"*((1<<24)+37),unicode=\"完整证据 \\U0001f642\",tuple_value=(0,-0.0,1))\n    large_raw=C.encode(large)\n    C.need(len(large_raw)>1<<24,\"actual complete record exceeds the unchanged original member cap\")\n    legacy=root/\"legacy-too-large.json\"\n    refused(\"original-single-member-cap-remains\",lambda:C.write(legacy,large),\n            dict(logical_identity=C.identity(large_raw),member_cap_bytes=1<<24))\n    C.need(not legacy.exists(),\"the original large single-member write remains refused before creation\")\n    large_path=root/\"complete-large.json\";large_progress={}\n    large_receipt=C.write_complete_json_parts(large_path,large,large_progress)\n    C.need(C.verify_complete_json_parts(large_path,large_receipt,large_raw)==large_receipt\n           and large_progress[\"status\"]==\"COMPLETE_EXACT_JSON_PARTS_READ_BACK\"\n           and len(large_progress[\"complete_parts\"])==17\n           and all(0<row[\"file\"][\"identity\"][\"bytes\"]<=1<<20\n                   for row in large_progress[\"complete_parts\"]),\n           \"all original large JSON bytes survive seventeen bounded physical parts\")\n    passed(\"complete-over-cap-record-roundtrip\",\n           dict(receipt=large_receipt,complete_storage_progress=large_progress))\n    def fixture(label,value=None):\n        if value is None:\n            value=dict(label=label,complete_text=\"原文 \\U0001f642\",values=(0,-0.0,3))\n        path=root/(label+\".json\");progress={}\n        receipt=C.write_complete_json_parts(path,value,progress)\n        raw=C.encode(value)\n        C.need(C.verify_complete_json_parts(path,receipt,raw)==receipt,\"fresh complete fixture roundtrip\")\n        return path,receipt,raw,progress\n    path,receipt,raw,progress=fixture(\"small\")\n    passed(\"small-unicode-and-tuple-canonical-bytes\",dict(\n        receipt=receipt,complete_original_json_utf8=raw.decode(\"utf-8\",\"strict\")))\n    path,receipt,raw,progress=fixture(\"empty\",{})\n    passed(\"complete-empty-JSON-object\",dict(\n        receipt=receipt,complete_original_json_utf8=raw.decode(\"utf-8\",\"strict\")))\n    def manifest_refusal(label,mutate):\n        path,receipt,raw,progress=fixture(label)\n        original_manifest=C.whole(path,receipt[\"manifest\"][\"identity\"])[0]\n        value=C.decode(original_manifest);mutate(value)\n        C.need(C.whole(path,receipt[\"manifest\"][\"identity\"])[1]==receipt[\"manifest\"],\n               \"only the test-owned manifest is changed by a negative control\")\n        path.unlink()\n        changed=C.B.write_bytes(path,C.encode(value))\n        broken=dict(receipt,manifest=changed)\n        refused(label,lambda:C.verify_complete_json_parts(path,broken,raw),\n            dict(complete_original_json_utf8=raw.decode(\"utf-8\",\"strict\"),\n                 complete_original_manifest_utf8=original_manifest.decode(\"utf-8\",\"strict\"),\n                 complete_changed_manifest=value,changed_physical_manifest=changed))\n    manifest_refusal(\"reject-missing-manifest-part\",lambda value:value[\"parts\"].clear())\n    manifest_refusal(\"reject-noncontiguous-part-offset\",\n                     lambda value:value[\"parts\"][0].__setitem__(\"offset\",1))\n    manifest_refusal(\"reject-wrong-part-ordinal\",\n                     lambda value:value[\"parts\"][0].__setitem__(\"ordinal\",1))\n    manifest_refusal(\"reject-altered-whole-logical-identity\",\n                     lambda value:value[\"logical_identity\"].__setitem__(\"sha256\",\"0\"*64))\n    manifest_refusal(\"reject-altered-part-byte-identity\",\n                     lambda value:value[\"parts\"][0][\"file\"][\"identity\"].__setitem__(\"sha256\",\"0\"*64))\n    manifest_refusal(\"reject-escaped-part-path\",\n                     lambda value:value[\"parts\"][0][\"file\"].__setitem__(\"path\",str(root/\"outside.bin\")))\n    manifest_refusal(\"reject-changed-member-cap\",lambda value:value.__setitem__(\"member_cap_bytes\",1<<25))\n    manifest_refusal(\"reject-unrecognized-manifest-field\",lambda value:value.__setitem__(\"ignored\",True))\n    path,receipt,raw,progress=fixture(\"missing-file\")\n    part=Path(progress[\"complete_parts\"][0][\"file\"][\"path\"])\n    kept=root/\"kept-missing-file.bin\";part.rename(kept)\n    refused(\"reject-missing-physical-member\",lambda:C.verify_complete_json_parts(path,receipt,raw),\n            dict(receipt=receipt,complete_original_json_utf8=raw.decode(\"utf-8\",\"strict\"),\n                 retained_original_member=C.whole(kept)[1]))\n    path,receipt,raw,progress=fixture(\"changed-file\")\n    part=Path(progress[\"complete_parts\"][0][\"file\"][\"path\"])\n    original=C.whole(part)[0];part.write_bytes(bytes((original[0]^1,))+original[1:])\n    refused(\"reject-changed-physical-member\",lambda:C.verify_complete_json_parts(path,receipt,raw),\n            dict(receipt=receipt,complete_original_json_utf8=raw.decode(\"utf-8\",\"strict\"),\n                 changed_member=C.whole(part)[1]))\n    path,receipt,raw,progress=fixture(\"extra-file\")\n    extra=path.with_name(path.name+\".parts\")/\"undeclared.bin\";extra.write_bytes(b\"extra\\n\")\n    refused(\"reject-undeclared-physical-member\",lambda:C.verify_complete_json_parts(path,receipt,raw),\n            dict(receipt=receipt,undeclared_member=C.whole(extra)[1]))\n    path,receipt,raw,progress=fixture(\"linked-file\")\n    part=Path(progress[\"complete_parts\"][0][\"file\"][\"path\"])\n    kept=root/\"kept-linked-file.bin\";part.rename(kept);part.symlink_to(kept)\n    try:\n        refused(\"reject-symbolic-physical-member\",lambda:C.verify_complete_json_parts(path,receipt,raw),\n                dict(receipt=receipt,retained_original_member=C.whole(kept)[1]))\n    finally:\n        # Test-owned symlink must not leak into the original regular-file-only artifact population.\n        if part.is_symlink():\n            part.unlink()\n        if kept.exists() and not part.exists():\n            kept.rename(part)\n    before_manifest=C.whole(large_path,large_receipt[\"manifest\"][\"identity\"])\n    refused(\"reject-overwrite-or-resume\",\n            lambda:C.write_complete_json_parts(large_path,large,{}),\n            dict(complete_original_receipt=large_receipt))\n    C.need(C.whole(large_path,large_receipt[\"manifest\"][\"identity\"])==before_manifest\n           and C.verify_complete_json_parts(large_path,large_receipt,large_raw)==large_receipt,\n           \"a refused repeated writer cannot alter any original part or manifest\")\n    failure=OSError(\"declared second physical-part write failure\")\n    original_write=C.B.write_bytes;calls=[];failed_progress={};failed_path=root/\"write-failure.json\"\n    def fail_second(path,raw):\n        calls.append(str(path))\n        if len(calls)==2:\n            raise failure\n        return original_write(path,raw)\n    C.B.write_bytes=fail_second\n    try:\n        try:\n            C.write_complete_json_parts(failed_path,large,failed_progress)\n        except OSError as error:\n            C.need(error is failure and len(calls)==2\n                   and len(failed_progress[\"complete_parts\"])==1\n                   and failed_progress[\"pending_part\"][\"ordinal\"]==1\n                   and not failed_path.exists(),\n                   \"original write failure and complete caller-retained partial progress survive\")\n        else:\n            raise ValueError(\"declared second physical-part failure did not propagate\")\n    finally:\n        C.B.write_bytes=original_write\n    first=failed_progress[\"complete_parts\"][0][\"file\"]\n    C.need(C.whole(first[\"path\"],first[\"identity\"])[1]==first,\n           \"the complete first part remains available after the original write failure\")\n    passed(\"original-write-failure-and-partial-evidence-retained\",dict(\n        complete_calls=calls,complete_storage_progress=failed_progress,\n        complete_original_exception=dict(type=type(failure).__name__,message=str(failure))))\n    C.need(len(rows)==18 and all(row[\"passed\"] for row in rows),\n           \"eighteen separately counted bounded complete-evidence file controls\")\n    report[\"complete_json_parts_controls\"]=len(rows)\n\n\ndef main():",
      "occurrences": 1
    },
    {
      "label": "caller-retained separate control rows",
      "before": "        image_binding=None,complete_inputs={})",
      "after": "        image_binding=None,complete_inputs={},complete_json_parts_control_results=[])",
      "occurrences": 1
    },
    {
      "label": "actual helper controls after untouched original population controls",
      "before": "        controls=M[\"source_controls\"].run(C,M[\"population\"],M[\"actions\"],M[\"image\"],M[\"records\"],plan,pending,c)\n",
      "after": "        controls=M[\"source_controls\"].run(C,M[\"population\"],M[\"actions\"],M[\"image\"],M[\"records\"],plan,pending,c)\n        complete_json_parts_controls(env,result,out)\n",
      "occurrences": 1
    }
  ],
  "original/mse_run": [
    {
      "label": "strict explicitly bound typed126 parts reader",
      "before": "def prior_populations(C,inputs,spec,original135,typed126,proof):",
      "after": "def verify_typed126_image_parts(C,inputs,spec,root,name,receipt,proof):\n    \"\"\"Read the entire typed126 proof through its exact bound physical-parts implementation.\"\"\"\n    root=Path(root)\n    C.need(root.is_absolute() and root.resolve(strict=True)==root\n        and name in (\"new-image-before.json\",\"new-image-after.json\"),\n        \"exact typed126 proof role in its canonical original output directory\")\n    contract_pin=spec[\"cumsum126_gate\"][\"contract\"]\n    contract_path=C.relative(ROOT,contract_pin[\"path\"])\n    contract_raw=inputs.read(contract_path,contract_pin)\n    C.need(hashlib.sha1(b\"blob \"+str(len(contract_raw)).encode(\"ascii\")+b\"\\0\"+contract_raw).hexdigest()\n        ==contract_pin[\"blob_sha\"],\"whole typed126 declaration Git identity\")\n    typed=C.decode(contract_raw)\n    common_path=\"tests/public_tensor_cumsum_typed_training3997_v1/common.py\"\n    pin=spec[\"production_files\"][common_path]\n    C.need(typed[\"production_files\"][common_path]==pin,\n        \"the predecessor reader and typed126 producer bind the same complete parts implementation\")\n    path=C.relative(ROOT,common_path);body=inputs.read(path,pin)\n    C.need(hashlib.sha1(b\"blob \"+str(len(body)).encode(\"ascii\")+b\"\\0\"+body).hexdigest()==pin[\"blob_sha\"],\n        \"whole typed126 parts implementation Git identity\")\n    parts=inputs.module(path,pin,\"original_mse_typed126_complete_parts\")\n    expected=C.encode(proof)\n    C.need(parts.encode(proof)==expected,\"both original encoders preserve every complete proof byte\")\n    manifest_path=root/name\n    parts.verify_complete_json_parts(manifest_path,receipt,expected)\n    manifest_fact=receipt[\"manifest\"]\n    manifest_raw=inputs.read(manifest_path,manifest_fact[\"identity\"])\n    C.need(C.whole(manifest_path,manifest_fact[\"identity\"])[1]==manifest_fact,\n        \"the complete typed126 manifest enters original input custody unchanged\")\n    manifest=C.decode(manifest_raw)\n    for row in manifest[\"parts\"]:\n        fact=row[\"file\"]\n        inputs.read(fact[\"path\"],fact[\"identity\"])\n        C.need(C.whole(fact[\"path\"],fact[\"identity\"])[1]==fact,\n            \"each complete typed126 part enters original input custody unchanged\")\n    parts.verify_complete_json_parts(manifest_path,receipt,expected)\n    return True\n\n\ndef prior_populations(C,inputs,spec,original135,typed126,proof):",
      "occurrences": 1
    },
    {
      "label": "only two full typed126 proof reads use the explicit physical-parts protocol",
      "before": "    C.need(read_fact(C,inputs,scan[\"complete_new_image_admission_before\"])==proof\n        and read_fact(C,inputs,scan[\"complete_new_image_admission_after\"])==proof,",
      "after": "    C.need(verify_typed126_image_parts(C,inputs,spec,roots[1],\"new-image-before.json\",\n            scan[\"complete_new_image_admission_before\"],proof)\n        and verify_typed126_image_parts(C,inputs,spec,roots[1],\"new-image-after.json\",\n            scan[\"complete_new_image_admission_after\"],proof),",
      "occurrences": 1
    }
  ],
  "original/source_controls": [
    {
      "label": "seven actual consumer source and whole physical part controls",
      "before": "\"\"\"Finite NON_NATIVE controls for exact source roles and original complete JSON bytes.\"\"\"\nfrom pathlib import Path\n",
      "after": "\"\"\"Finite NON_NATIVE controls for exact source roles and original complete JSON bytes.\"\"\"\nfrom pathlib import Path\n\n\ndef proof_parts_reader_controls(C,inputs,spec,out,report):\n    \"\"\"Actual bound reader and real temporary files; no image admission or process execution.\"\"\"\n    rows=report[\"complete_proof_parts_reader_control_results\"]\n    common_path=\"tests/public_tensor_cumsum_typed_training3997_v1/common.py\"\n    common_pin=spec[\"production_files\"][common_path]\n    parts=inputs.module(C.relative(C.ROOT,common_path),common_pin,\"proof_parts_control_typed_common\")\n    gate_pin=spec[\"mse_modules\"][\"supervisor\"]\n    gate=inputs.module(C.relative(C.ROOT,gate_pin[\"path\"]),gate_pin,\"proof_parts_control_actual_mse_gate\")\n    root=Path(out)/\"proof-parts-reader-controls\";root.mkdir()\n    def record(label,operation,refusal=False):\n        row=dict(name=label,classification=\"NON_NATIVE_REAL_FILE_IO\",\n                 refusal_expected=refusal,passed=False)\n        rows.append(row)\n        try:\n            row[\"complete_return\"]=operation(row)\n        except (ValueError,TypeError,KeyError,OSError) as error:\n            row[\"complete_error\"]=C.error(error)\n            C.need(refusal,\"unexpected actual parts-reader rejection: \"+label)\n            row[\"passed\"]=True\n        else:\n            C.need(not refusal,\"required actual parts-reader rejection did not occur: \"+label)\n            row[\"passed\"]=True\n    def fixture(label,value,row):\n        directory=root/label;directory.mkdir()\n        progress={}\n        row[\"complete_storage_progress\"]=progress\n        receipt=parts.write_complete_json_parts(directory/\"new-image-before.json\",value,progress)\n        row[\"complete_receipt\"]=receipt\n        return directory,receipt,C.Inputs()\n    small=dict(metadata=dict(shape=(2,),strides=(1,)),words=[\"0000000000000000\",\"8000000000000000\"])\n    original=C.encode(small)\n    def complete_small(row):\n        directory,receipt,observed=fixture(\"complete-small\",small,row)\n        C.need(gate.verify_typed126_image_parts(C,observed,spec,directory,\n            \"new-image-before.json\",receipt,small) is True,\n            \"the actual predecessor helper accepts all complete original proof bytes\")\n        C.need(type(small[\"metadata\"][\"shape\"]) is tuple and C.encode(small)==original,\n            \"tuple-bearing caller proof stays unchanged\")\n        return dict(complete_input_facts=observed.recheck(),\n                    complete_original_json_utf8=original.decode(\"utf-8\",\"strict\"))\n    record(\"actual-bound-reader-retains-entire-tuple-bearing-proof\",complete_small)\n    def complete_large(row):\n        value=dict(payload=\"p\"*((1<<24)+37),words=[\"8000000000000000\"])\n        directory,receipt,observed=fixture(\"complete-large\",value,row)\n        C.need(gate.verify_typed126_image_parts(C,observed,spec,directory,\n            \"new-image-before.json\",receipt,value) is True,\n            \"the actual predecessor helper accepts an over-cap complete proof via bounded parts\")\n        members=row[\"complete_storage_progress\"][\"complete_parts\"]\n        C.need(len(members)==17 and all(part[\"file\"][\"path\"] in observed.rows for part in members)\n            and str(directory/\"new-image-before.json\") in observed.rows,\n            \"all seventeen complete physical members and their manifest enter original input custody\")\n        return dict(logical_identity=C.identity(C.encode(value)),\n                    complete_input_facts=observed.recheck(),physical_parts=len(members))\n    record(\"actual-bound-reader-over16MiB-seventeen-parts\",complete_large)\n    def old_receipt(row):\n        directory=root/\"old-single-file\";directory.mkdir()\n        fact=C.write(directory/\"new-image-before.json\",small)\n        row[\"complete_original_single_file_receipt\"]=fact\n        return gate.verify_typed126_image_parts(C,C.Inputs(),spec,directory,\n            \"new-image-before.json\",fact,small)\n    record(\"ordinary-file-receipt-cannot-masquerade-as-parts\",old_receipt,True)\n    def digest_only(row):\n        directory,receipt,observed=fixture(\"digest-only\",small,row)\n        bad={key:receipt[key] for key in (\"schema\",\"logical_identity\")}\n        row[\"complete_changed_receipt\"]=bad\n        return gate.verify_typed126_image_parts(C,observed,spec,directory,\n            \"new-image-before.json\",bad,small)\n    record(\"logical-digest-without-complete-physical-parts-refused\",digest_only,True)\n    def different_proof(row):\n        directory,receipt,observed=fixture(\"different-proof\",small,row)\n        changed=dict(small,words=[\"8000000000000000\",\"8000000000000000\"])\n        row[\"complete_expected_json_utf8\"]=C.encode(changed).decode(\"utf-8\",\"strict\")\n        return gate.verify_typed126_image_parts(C,observed,spec,directory,\n            \"new-image-before.json\",receipt,changed)\n    record(\"any-original-proof-word-difference-refused\",different_proof,True)\n    def conflicting_source(row):\n        directory,receipt,observed=fixture(\"conflicting-source\",small,row)\n        wrong=C.decode(C.encode(spec))\n        wrong[\"production_files\"][common_path][\"sha256\"]=\"0\"*64\n        row[\"complete_wrong_common_pin\"]=wrong[\"production_files\"][common_path]\n        return gate.verify_typed126_image_parts(C,observed,wrong,directory,\n            \"new-image-before.json\",receipt,small)\n    record(\"conflicting-producer-reader-source-identity-refused\",conflicting_source,True)\n    def changed_after_read(row):\n        directory,receipt,observed=fixture(\"changed-after-read\",small,row)\n        C.need(gate.verify_typed126_image_parts(C,observed,spec,directory,\n            \"new-image-before.json\",receipt,small) is True,\"initial complete reader acceptance\")\n        row[\"complete_input_facts_before\"]=observed.recheck()\n        part=Path(row[\"complete_storage_progress\"][\"complete_parts\"][0][\"file\"][\"path\"])\n        raw=part.read_bytes();part.write_bytes(raw+b\" \")\n        row[\"complete_changed_member\"]=C.whole(part)[1]\n        return observed.recheck()\n    record(\"later-part-change-rejected-by-original-input-recheck\",changed_after_read,True)\n    C.need(len(rows)==7 and all(row[\"passed\"] for row in rows),\n        \"seven independently counted real bound-reader SOURCE controls\")\n    report[\"complete_proof_parts_reader_controls\"]=len(rows)\n\n",
      "occurrences": 1
    }
  ],
  "original/source_checker": [
    {
      "label": "caller-retained separate proof reader control rows",
      "before": "                original_populations_executed=False,complete_inputs={})",
      "after": "                original_populations_executed=False,complete_inputs={},\n                complete_proof_parts_reader_control_results=[])",
      "occurrences": 1
    },
    {
      "label": "run the seven reader controls after the original nine source controls without replacing them",
      "before": "            and result[\"actual_subprocesses\"]==0 and not forbidden,\"finite exact-source controls only\")\n",
      "after": "            and result[\"actual_subprocesses\"]==0 and not forbidden,\"finite exact-source controls only\")\n        controls.proof_parts_reader_controls(C,inputs,spec,out,report)\n        C.need(report[\"complete_proof_parts_reader_controls\"]==7,\n               \"separate complete typed126 proof-reader controls\")\n",
      "occurrences": 1
    }
  ]
};

function buildCompleteProofPartsChain(input,bodies,U) {
  const checks=[];
  const need=(ok,label)=>{if(!ok)throw Error(label);checks.push({label,passed:true});};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const encode=value=>JSON.stringify(value,null,2)+"\n";
  const count=(text,needle)=>text.split(needle).length-1;
  const pinEqual=(body,pin,label)=>{const id=U.identity(body);for(const k of ["blob_sha","bytes","sha256"])need(id[k]===pin[k],label+" "+k);return id;};
  const definition=(raw,name)=>{
    const lines=raw.split("\n");const at=lines.findIndex(x=>x.startsWith("def "+name+"("));
    need(at>=0,"actual function present "+name);
    let end=at+1;
    while(end<lines.length && (!lines[end].trim() || /^\s/.test(lines[end])))end++;
    while(end>at+1 && !lines[end-1].trim())end--;
    return lines.slice(at,end).join("\n")+"\n";
  };
  const replay=row=>{
    pinEqual(row.before.complete_utf8,row.before,"complete before "+row.after.path);
    pinEqual(row.after.complete_utf8,row.after,"complete after "+row.after.path);
    let text=row.before.complete_utf8;
    for(const e of row.literal_edits){need(count(text,e.before)===e.occurrences,"forward cardinality "+row.after.path);text=text.split(e.before).join(e.after);}
    need(text===row.after.complete_utf8,"whole forward "+row.after.path);
    for(const e of [...row.literal_edits].reverse()){need(count(text,e.after)===e.occurrences,"inverse cardinality "+row.after.path);text=text.split(e.after).join(e.before);}
    need(text===row.before.complete_utf8,"whole inverse "+row.after.path);
  };
  need(input.schema==="heptatorch.complete-proof-parts-chain.successor-input.v1","exact input schema");
  need(input.baseline_commit==="376237b820b06934d1a8a59d9527d748a85aefbe"
      && input.source_publication_commit==="c52e2e1a55dc26df7d2c602d773eb749d81df249","actual fixed R5 source baseline");
  need(input.actual_CPython===false&&input.actual_native===false&&input.actual_Torch===false,"no invented execution");
  need(Object.keys(input.source_files).length===21 && same(Object.keys(input.source_files).sort(),Object.keys(bodies).sort()),"all and only21 complete fixed inputs");
  for(const [role,pin]of Object.entries(input.source_files)){need(typeof bodies[role]==="string","whole input present "+role);pinEqual(bodies[role],pin,"input "+role);}
  const production=[];
  for(const p of input.production_after){
    const role=p.role;need(Object.prototype.hasOwnProperty.call(CHAIN_EDITS,role),"explicit changed source role "+role);
    const original=bodies[role];let body=original;
    const literal_edits=CHAIN_EDITS[role];
    for(const e of literal_edits){need(count(body,e.before)===e.occurrences,"source edit exact occurrence "+role+" "+e.label);body=body.split(e.before).join(e.after);}
    pinEqual(body,p,"fixed full after "+role);
    const row={role,before:{...input.source_files[role],complete_utf8:original},
      after:{...p,complete_utf8:body},literal_edits,whole_forward:true,whole_inverse:true};
    replay(row);production.push(row);
  }
  need(production.length===6,"six source-only successors");
  const byRole=Object.fromEntries(production.map(row=>[row.role,row]));
  const byPath=Object.fromEntries(production.map(row=>[row.after.path,row]));
  const partStart=bodies.sealed_parts_common.indexOf("COMPLETE_JSON_PARTS_SCHEMA=");
  const partEnd=bodies.sealed_parts_common.indexOf("def declaration(",partStart);
  need(partStart>0&&partEnd>partStart,"sealed complete helper boundaries");
  const helper=bodies.sealed_parts_common.slice(partStart,partEnd);
  need(byRole["typed/common"].after.complete_utf8.includes(helper),"typed126 uses both sealed complete parts helpers byte-for-byte");
  const controlStart=bodies.sealed_parts_checker.indexOf("def complete_json_parts_controls(");
  const controlEnd=bodies.sealed_parts_checker.indexOf("def check(",controlStart);
  need(controlStart>0&&controlEnd>controlStart,"sealed eighteen-control boundaries");
  const controls=bodies.sealed_parts_checker.slice(controlStart,controlEnd);
  need(byRole["typed/check_source"].after.complete_utf8.includes(controls),"typed126 uses the same full eighteen actual file controls");
  for(const name of ["write","save","bounded_save","sources","module","dependencies","recorded_inputs"]){
    need(definition(bodies["typed/common"],name)===definition(byRole["typed/common"].after.complete_utf8,name),"original typed common function unchanged "+name);
  }
  for(const name of ["read_reference_custody","read_fact","main"]){
    need(definition(bodies["original/mse_run"],name)===definition(byRole["original/mse_run"].after.complete_utf8,name),"original MSE population/process function unchanged "+name);
  }
  need(definition(bodies["original/source_controls"],"run")===definition(byRole["original/source_controls"].after.complete_utf8,"run"),"the complete original nine controls unchanged");
  need(definition(bodies["original/source_checker"],"replay_complete_derivations")===definition(byRole["original/source_checker"].after.complete_utf8,"replay_complete_derivations"),"the complete original strict inverse replayer unchanged");
  for(const role of ["original/execution_common","installation_common"]){
    need(definition(bodies[role],"write")==="def write(path, value):\n    return write_bytes(path, encode(value))\n","actual original unbounded complete writer "+role);
    need(definition(bodies[role],"write_bytes").includes('with path.open("xb") as stream:'),"original fresh complete byte writer retained "+role);
  }
  for(const role of ["original/training_run","R19/supervisor","scalar/supervisor","Saved/supervisor","view/supervisor"]){
    need(bodies[role].includes("complete_new_image_admission_after=after"),"unchanged full after proof retained "+role);
    need(bodies[role].includes('C.write(out/"report.json",report)'),"unchanged complete report writer "+role);
    need(!Object.prototype.hasOwnProperty.call(CHAIN_EDITS,role),"no needless source successor "+role);
  }
  for(const role of ["R19/supervisor","scalar/supervisor"]){
    need(bodies[role].includes("rows=gate.prior_populations(C,inputs,parent,roots[0],roots[1],proof)"),"actual unchanged six-argument predecessor reader call "+role);
  }
  need(bodies.execution_context.includes('return C, spec, inputs, E')
    &&bodies.execution_context.includes('cp = E["basis_files"]["installation_common"]'),"scalar/Saved/view use exact original installation common");
  const E=JSON.parse(bodies.execution_declaration),T=JSON.parse(bodies.typed_declaration);
  const typedPath=input.source_files["typed/common"].path;
  need(same(E.production_files[typedPath],T.production_files[typedPath]),"actual old producer and predecessor common identities match");
  need(same(E.cumsum126_gate.contract,input.source_files.typed_declaration),"the actual current E binds full T");
  need(T.original_limits.record_bytes===1<<24,"original16MiB declared member limit unchanged");
  need(T.combined_population.cases===126&&T.combined_population.total_comparisons===252
    &&T.combined_population.fresh_supervised_processes===10,"all typed126 populations and process counts retained");
  need(T.python_compile_population.length===25&&E.python_compile_population.length===22,"existing25/22 compile populations retained");
  for(const row of production){need(E.python_compile_population.includes(row.after.path),"changed source already in actual E compile list "+row.role);}
  for(const role of ["typed/common","typed/run","typed/check_source"]){
    const path=byRole[role].after.path;
    need(T.python_compile_population.includes(path),"changed typed source already in original compile list "+role);
    need(!Object.values(T.module_roles).some(pin=>pin.path===path),"no invented change to an absent typed module role "+role);
  }
  const reader=byRole["original/mse_run"].after.complete_utf8;
  need(reader.includes("def prior_populations(C,inputs,spec,original135,typed126,proof):"),"unchanged public prior_populations signature");
  need(count(reader,'verify_typed126_image_parts(C,inputs,spec,roots[1],"new-image-')===2,"only before and after full typed proof reads use parts");
  need(reader.includes('parts.verify_complete_json_parts(manifest_path,receipt,expected)')&&count(reader,'parts.verify_complete_json_parts(manifest_path,receipt,expected)')===2,"full physical parts verification before and after original custody binding");
  need(reader.includes('inputs.read(fact["path"],fact["identity"])'),"all complete physical parts join original input recheck");
  need(reader.includes('typed["production_files"][common_path]==pin'),"exact actual producer/reader source identity without role relaxation");
  const composed=[];
  for(let index=0;index<2;index++){
    const pin=input.source_files["parent_derivation_"+index],value=JSON.parse(bodies["parent_derivation_"+index]);
    let changed=0;
    for(const row of value[pin.rows_field]){
      replay(row);
      const newRow=byPath[row.after.path];if(!newRow)continue;
      need(row.after.complete_utf8===newRow.before.complete_utf8,"historical full after is this exact baseline "+newRow.role);
      row.literal_edits.push(...newRow.literal_edits);
      row.after={...row.after,...newRow.after};delete row.after.role;
      replay(row);changed++;
    }
    for(const field of ["physical_production","production"])if(value[field])for(let i=0;i<value[field].length;i++){
      const old=value[field][i],newRow=byPath[old.path];if(newRow){
        const p=newRow.after;value[field][i]={...old,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
        if("complete_utf8"in old)value[field][i].complete_utf8=p.complete_utf8;
      }
    }
    value.complete_proof_parts_successor={source_only:true,actual_CPython:false,actual_native:false,actual_Torch:false,
      previous_complete_derivation:pin,baseline_commit:input.baseline_commit,current_appended_rows:changed,
      original_populations_changed:false,original_single_member_cap_bytes:1<<24};
    const role=index===0?"composed_original_five":"composed_typed_five";
    const wanted=input.composed_derivations.find(p=>p.role===role);
    const body=encode(value);pinEqual(body,wanted,"complete composed source inverse "+role);
    need(changed===(index===0?1:2),"minimal composed changed rows "+role);
    composed.push({...wanted,complete_utf8:body});
  }
  const extra=production.filter(r=>["typed/check_source","original/source_controls","original/source_checker"].includes(r.role));
  const delta={schema:"heptatorch.public3997.complete-proof-parts-SOURCE-entry-derivation.v1",
    classification:"SOURCE_ONLY",actual_CPython:false,actual_native:false,actual_Torch:false,
    baseline_commit:input.baseline_commit,complete_source_rows:extra,
    preserved:{original_controls:9,additional_bound_reader_file_controls:7,
      typed_original_populations_and_controls_unchanged:true,additional_typed_file_controls:18,all_numeric_populations_unchanged:true}};
  const deltaPin=input.composed_derivations.find(p=>p.role==="source_entry_derivation"),deltaRaw=encode(delta);
  pinEqual(deltaRaw,deltaPin,"complete SOURCE entry inverse");
  composed.push({...deltaPin,complete_utf8:deltaRaw});
  need(extra.length===3&&E.complete_derived_source_paths.length===10,"old ten derivation paths plus three necessary SOURCE entries");
  const allPaths=[...E.complete_derived_source_paths,...extra.map(row=>row.after.path)];
  need(new Set(allPaths).size===13,"exact complete thirteen-path source inverse census");
  need(reader.includes('actual_comparisons"]==32')&&reader.includes('actual_comparisons"]==270')
    &&reader.includes('actual_comparisons"]==252'),"all original270/252/32 gates remain required");
  need(byRole["typed/run"].after.complete_utf8.includes('report["actual_comparisons"]==252')
    &&byRole["typed/run"].after.complete_utf8.includes('source["complete_json_parts_controls"]==18'),"typed126 old terminal and separately counted file controls");
  need(byRole["original/source_checker"].after.complete_utf8.includes('result["assertions"]==9')
    &&byRole["original/source_checker"].after.complete_utf8.includes('report["complete_proof_parts_reader_controls"]==7'),"original nine and new seven controls remain separate");
  need(same(Object.keys(CHAIN_EDITS).sort(),production.map(r=>r.role).sort()),"no unlisted production mutation");
  return {schema:"heptatorch.complete-proof-parts-chain.complete-generation-return.v1",
    classification:"SOURCE_ONLY",actual_CPython:false,actual_filesystem_controls:false,actual_native:false,actual_Torch:false,
    complete_source_checks:checks,checks:checks.length,complete_production_rows:production,
    complete_composed_derivations:composed,complete_derived_source_paths:allPaths,
    unchanged_typed_module_roles:T.module_roles,unchanged_typed_compile_population:T.python_compile_population,
    unchanged_execution_compile_population:E.python_compile_population,preserved_counts:input.expected_counts};
}
