"""Private same-image helper test; normal public wire bodies remain unchanged.

The inherited factory and snapshot methods call this adapter's direct Owner.step,
not stdin/stdout. Reports never label these calls as production protocol coverage.
"""
import ctypes
from pathlib import Path
import struct


def session_class(wire, direct):
    """wire must be the whole pinned original16/public_wire.py module."""
    need = direct.need

    class Session(wire.Session):
        def __init__(self, mapped, directory, save):
            need(not mapped.closed and not mapped.blocked, "admitted live same-image mapping")
            self.mapped, self.out, self.save = mapped, Path(directory), save
            self.out.mkdir(parents=True,exist_ok=False)
            self.owner = (0,0)
            self.finished = self.dead = False
            self.identities, self.rows, self.snapshots = {}, [], 0
            self.mapped.owners += 1

        def issue(self, body, opcodes):
            need(not self.finished and not self.dead and self.owner is not None,
                 "single live original Owner with no outstanding transfer")
            need(type(body) is bytes and 32<=len(body)<=wire.MIB, "whole bounded original wire body")
            ordinal=len(self.rows)
            request_path=self.out/("%04d.request-body.bin"%ordinal)
            with request_path.open("xb") as stream:stream.write(body)
            source=ctypes.create_string_buffer(body,len(body))
            output=(ctypes.c_ubyte*wire.MIB)()
            owner=self.owner
            self.owner=None  # transferred exactly once to the original owning ABI
            try:
                returned,n = self.mapped.call("step",[
                    (ctypes.addressof(source),len(body)),(ctypes.addressof(output),wire.MIB),
                    owner,(0,0)])
                need(type(returned) is tuple and len(returned)==2 and returned[0]>0
                     and returned[1]>0 and 32<=n<=wire.MIB,
                     "complete original Owner transfer and u32 response extent")
                self.owner=returned
                raw=bytes(output[:n])
                response_path=self.out/("%04d.response-body.bin"%ordinal)
                with response_path.open("xb") as stream:stream.write(raw)
                rows=wire.parse(raw)
                need([r["opcode"] for r in rows]==opcodes, "all actual original public-body replies")
                record={"ordinal":ordinal,"entry":"step","request":wire.pin(body),"response":wire.pin(raw),
                        "opcodes":opcodes,"Owner_before":list(owner),"Owner_after":list(returned),
                        "original_process_entry_executed":False,"private_Owner_step_called":True}
                self.rows.append(record)
                self.save(self.out/("%04d.public-body-call.json"%ordinal),record)
                return rows
            except BaseException:
                self.dead=True
                raise

        def borrowed(self, name, arguments):
            need(not self.finished and not self.dead and self.owner is not None
                 and self.owner[0]>0 and self.owner[1]>0, "exclusive borrow of actual initialized native Owner")
            original=self.owner
            try:
                result=self.mapped.call(name,[original,*arguments])
                need(self.owner==original, "borrow did not transfer or replace native Owner")
                return result
            except BaseException:
                self.dead=True
                raise

        def helper(self, token, operation, dimension):
            need(operation in (20,21) and dimension in (0,(1<<64)-1),
                 "fixed finite scalar helper inputs")
            need(self.borrowed("state_header",[])[0]==0
                 and self.borrowed("getw",[0])[0]==0, "original clean initialized native state")
            internal=self.borrowed("public_node",[token])[0]
            need(internal>0, "real published input translated by original native public_node")
            before=self.borrowed("getw",[8])[0]
            output=self.borrowed(direct.HELPER,[operation,internal,dimension])[0]
            need(output>0 and self.borrowed("getw",[0])[0]==0, "actual unchanged helper returned clean native node")
            handle=self.borrowed("publish_tensor",[output])[0]
            need(handle>0, "original native public handle publication")
            self.borrowed("finish_command",[before])
            need(self.borrowed("getw",[0])[0]==0 and self.borrowed("state_header",[])[0]==0,
                 "original finish_command/collection leaves complete state valid")
            return handle

        def finish(self):
            need(not self.finished and not self.dead and self.owner is not None,
                 "one successful original Owner close")
            owner=self.owner
            self.owner=None
            try:
                need(self.mapped.call("close",[owner])==(), "original native close complete zero-result ABI")
            except BaseException:
                self.dead=True
                raise
            self.finished=True
            self.mapped.owners-=1
            terminal={"schema":"heptatorch.exp.same-image-private-Owner-terminal.v1",
                "status":"PASS_ORIGINAL_OWNER_CLOSED_AFTER_PRIVATE_HELPER",
                "image":self.mapped.admission["image"],"original_close_called_once":True,
                "Owner_final":None,"public_body_calls":len(self.rows),"snapshots":self.snapshots,
                "private_helper_test":True,"production_process_entry_executed":False,
                "production_entry_coverage":False,"new_HIA_image_created":False,
                "source_or_image_modified":False,"global_or_native_qualification":False}
            self.save(self.out/"terminal.json",terminal)
            return terminal

    return Session


def finite_cases(Session, direct, mapped, output, save):
    """28 scalar op21 tests and 28 op20 controls, no Torch or software exp fallback."""
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    words=(0x00000000,0x80000000,0x00000001,0x80000001,0x00800000,0x80800000,
           0x3f000000,0xbf000000,0x3f800000,0xbf800000,0x40800000,0xc0800000,
           0x7f7fffff,0xff7fffff)
    rows=[]
    for ordinal,(word,dimension,operation) in enumerate(
            (w,d,op) for w in words for d in (0,(1<<64)-1) for op in (21,20)):
        session=Session(mapped,output/("case-%04d"%ordinal),save)
        value=struct.unpack("<f",struct.pack("<I",word))[0]
        handle=session.create({"shape":[],"values":[value],"dtype":0,"requires":False})
        before=session.tensor(handle)
        result=session.helper(handle,operation,dimension)
        actual=session.tensor(result)
        after=session.tensor(handle)
        expected=0 if operation==21 else 0x3f800000
        direct_word=struct.unpack("<I",bytes.fromhex(actual["logical_hex"]))[0]
        direct.need(before==after and actual["shape"]==[] and actual["numel"]==1
                    and actual["dtype"]==0 and actual["element_size"]==4
                    and actual["requires_grad"] is False and direct_word==expected,
                    "entire input remains unchanged and exact finite scalar helper result")
        terminal=session.finish()
        row={"ordinal":ordinal,"input_word":word,"operation":operation,"raw_dimension":dimension,
             "original_input_before":before,"actual_output":actual,"original_input_after":after,
             "expected_word":expected,"actual_word":direct_word,"terminal":terminal,
             "expf_callsite_expected_by_complete_source":operation==21,
             "runtime_branch_instrumentation_used":False,"production_entry_coverage":False}
        rows.append(row)
        save(output/("case-%04d.complete.json"%ordinal),row)
    return {"schema":"heptatorch.exp.same-image-helper-finite-results.v1","status":"PASS_FINITE_PRIVATE_HELPER_ONLY",
        "complete_cases":rows,"cases":56,"op21_cases":28,"op20_controls":28,
        "image":mapped.admission["image"],"native_private_helper_executed":True,
        "production_process_entry_executed":False,"production_entry_coverage":False,
        "new_HIA_image_created":False,"source_or_image_modified":False,
        "Torch_executed_here":False,"all_17_sites_qualified":False,"overall_qualification":"HOLD"}
