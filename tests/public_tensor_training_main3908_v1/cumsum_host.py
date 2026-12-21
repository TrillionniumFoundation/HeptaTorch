"""Original six cumsum host controls, adapted only to the unified source-common import."""
import traceback


def host_controls(C,api,runtime,other,report):
    rows=[];report["host_controls"]=rows;report["host_control_cleanup_errors"]=[]
    report["host_control_frames"]=dict(main_first=runtime._eventlog.snapshot()["started"],
        foreign_first=other._eventlog.snapshot()["started"])
    x=y=foreign=closed=None;primary=None
    def reject(name,expected,fn):
        before=runtime._eventlog.snapshot()["started"]
        row=dict(name=name,status="ENTERED_OUTCOME_PENDING",first_frame=before)
        rows.append(row)
        try:fn()
        except BaseException as e:
            row.update(exception=C.error(e),last_frame=runtime._eventlog.snapshot()["started"])
            C.need(type(e) is expected,"exact public host refusal type "+name)
            C.need(row["last_frame"]==before,"host rejection performs no native request")
            row.update(status="OBSERVED_EXACT_HOST_REFUSAL",native_requests=0)
            return
        row.update(status="FAIL_MISSING_REFUSAL",last_frame=runtime._eventlog.snapshot()["started"])
        raise ValueError("missing public host rejection "+name)
    try:
        x=runtime.tensor([1.0],shape=[1],dtype=runtime.dtypes.float32,requires_grad=True)
        reject("bool-axis",TypeError,lambda:x.cumsum(True))
        reject("string-axis",TypeError,lambda:x.cumsum("0"))
        reject("axis-overflow-positive",OverflowError,lambda:x.cumsum(1<<63))
        reject("axis-overflow-negative",OverflowError,lambda:x.cumsum(-(1<<63)-1))
        closed=runtime.tensor([0.0],shape=[1],dtype=runtime.dtypes.float32)
        closed.close()
        reject("closed-source",RuntimeError,lambda:closed.cumsum(0))
        y=x.cumsum(0)
        foreign=other.tensor([1.0],shape=[1],dtype=other.dtypes.float32)
        reject("foreign-Owner-seed",ValueError,lambda:y.backward(foreign))
        return rows
    except BaseException as e:
        primary=e;report["host_control_failure"]=C.error(e);raise
    finally:
        for label,obj in (("foreign",foreign),("result",y),("closed",closed),("source",x)):
            if obj is not None:
                try:obj.close()
                except BaseException as e:
                    report["host_control_cleanup_errors"].append(dict(object=label,error=C.error(e)))
        report["host_control_frames"].update(main_last=runtime._eventlog.snapshot()["started"],
            foreign_last=other._eventlog.snapshot()["started"])
        if report["host_control_cleanup_errors"] and primary is None:
            raise RuntimeError("complete host-control cleanup failure retained")

