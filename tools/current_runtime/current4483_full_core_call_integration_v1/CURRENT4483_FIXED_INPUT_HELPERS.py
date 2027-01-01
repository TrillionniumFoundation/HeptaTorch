# Current4483 adds explicit fixed inputs to the unchanged original five-model module.
CURRENT4483_UNIT = "heptatorch-current4483-source-full-v1.service"
CURRENT4483_ASSET_PIN = {"bytes":5058,"sha256":"7332e3b6a659bfca39d0c9f0b2cedd65ddacc75b14ad653fcf855f327c024fa4"}
CURRENT4483_THREE_FUNCTION = {"bytes":13995,"sha256":"7f112a67f37f486a954196a307675bc841662d92f800852f5c530fe9062e2d23"}
CURRENT4483_ORIGINAL_THREE_ACTUAL = {"bytes":13770,"sha256":"cdd4f0eebae7eb9fa0595af26ea94ccb9c8103043c2945d8ecaf1deedc7f1e53"}
CURRENT4483_INPUT_PINS = json.loads("{\"getter_controller\":{\"bytes\":81671,\"sha256\":\"abbccb6e9d70c883989773fb5ca91f878af9403ae8c66f1b4758a4b8cb868cd0\"},\"adjoint_controller\":{\"bytes\":47890,\"sha256\":\"6e176b6b900a2e00acab72a46d0c9ee99a88cc1ba2bebcaf305ead2e0baa05d3\"},\"owner_controller\":{\"bytes\":52325,\"sha256\":\"39f870246016ea03bb021a1d8e9c17da15a84265ed92de4255217e6b80f95e58\"},\"physical\":{\"bytes\":15674964,\"sha256\":\"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2\"},\"semantic\":{\"bytes\":15690136,\"sha256\":\"dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3\"},\"reference_physical\":{\"bytes\":15697409,\"sha256\":\"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6\"},\"reference_semantic\":{\"bytes\":15713632,\"sha256\":\"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c\"},\"current_owner_union\":{\"bytes\":6057644,\"sha256\":\"3f8a1b1f4089bb35f6154de2f4103f9bb7f7a70e3e43bbb915397c13837365de\"},\"reference_adjoint_result\":{\"bytes\":409304,\"sha256\":\"d151b7c51272577eb3e8badc4ad5d48e6c8a7b06e14436d2140b70d962a520dd\"},\"scope\":{\"bytes\":2891790,\"sha256\":\"c8a658421e6d88097a83f8f6ad61e887012dc927918cfa6a5c69275c5934f6fb\"},\"projection\":{\"bytes\":13158910,\"sha256\":\"5c046928a8b53252cf43c7aeaa24146ad89074946aa008ecb2141143c38fea98\"},\"certificate\":{\"bytes\":230857,\"sha256\":\"36ebac466d0557d3e63e8682616101a166b3479d223e4701dc4cab3018660cfe\"},\"certificate_controller\":{\"bytes\":31054,\"sha256\":\"01e7e7d46b1f463b06d86ab942d476f417e18e8ee837bace6e5d407d80c61614\"},\"certificate_inputs\":{\"bytes\":6191,\"sha256\":\"d1e7c26f52bbab8665904c1df06fc75ed634def01d0f122c2aa6e59ef9560a13\"},\"package_inventory\":{\"bytes\":32557,\"sha256\":\"e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747\"},\"profile\":{\"bytes\":22499,\"sha256\":\"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240\"}}")
def current4483_full_toplevel(raw,name):
 text=raw.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text)
 rows=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
 need(len(rows)==1,"one complete current Core top-level callable "+name)
 node=rows[0]
 need(node.col_offset==0,"top-level source starts at original column")
 return "".join(lines[node.lineno-1:node.end_lineno]).encode()

def current4483_read_assets(context,read):
 controls=context["current_controls"]
 need(type(controls)is dict and set(controls)=={"schema","manifest","source","core","source_unit"}
      and controls["schema"]=="heptatorch.current4483.full-source.core-control-binding.v1"
      and controls["source_unit"]==CURRENT4483_UNIT,
      "one explicit new full SOURCE control binding")
 need(ident(controls["manifest"])==CURRENT4483_ASSET_PIN,"complete frozen new five-group manifest")
 raw=read(controls["manifest"]["path"],controls["manifest"]);manifest=json.loads(raw)
 need(manifest["schema"]=="heptatorch.current4483.five-original-groups-fixed-inputs.v1"
      and manifest["source_unit"]==CURRENT4483_UNIT
      and manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
      and manifest["preparation_state"]=="PREPARED_INPUTS_ONLY"
      and manifest["full_SOURCE_admission"]is None and manifest["Core_gate_grant_issued"]is False,
      "new fixed inputs provide no Core authorization")
 need(ident(manifest["reference_manifest"])==CURRENT_MANIFEST
      and set(manifest["inputs"])==set(CURRENT4483_INPUT_PINS),"all original and new input roles")
 values={}
 for name,row in manifest["inputs"].items():
  need(ident(row)==CURRENT4483_INPUT_PINS[name],"exact whole fixed new source input "+name)
  values[name]=read(row["path"],row)
  need(type(values[name])is bytes and pin(values[name])==CURRENT4483_INPUT_PINS[name],"whole actual new source bytes "+name)
 need(manifest["physical_runtime"]==CURRENT4483_INPUT_PINS["physical"]
      and manifest["semantic_runtime"]==CURRENT4483_INPUT_PINS["semantic"],
      "both fixed new physical and semantic identities")
 inventory=json.loads(values["package_inventory"])
 need(inventory["schema"]=="heptatorch.final-compact-shared-complete112-binding.v1"
      and len(inventory["files"])==inventory["logical_file_count"]==112,
      "entire immutable current112 package inventory")
 rows={row["path"]:row for row in inventory["files"]}
 need(len(rows)==112,"all current112 paths unique")
 expected_groups={}
 for group,directory,count in GROUPS:
  expected_groups[group]={path[len(directory)+1:]:row for path,row in rows.items()if path.startswith(directory+"/")}
  need(len(expected_groups[group])==count,"all exact current source and client roles "+group)
 profile=json.loads(values["profile"])
 need(profile["source_counts"]==dict(functions=4483,blocks=44388,instructions=210013,units_planned=64)
      and profile["source_origin_index"]is None and profile["runtime_qualified"]is False,
      "original candidate profile remains unqualified and cannot substitute its origin gate")
 source_bridge={name:values[name]for name in("physical","semantic","scope","projection","certificate","certificate_controller","certificate_inputs")}
 source_bridge["usize_bits"]=64
 return dict(controls=controls,manifest=manifest,manifest_raw=raw,values=values,
             expected_groups=expected_groups,source_bridge=source_bridge)
