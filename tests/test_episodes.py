import numpy as np
import pytest
from engine import coverage,backtest

@pytest.mark.parametrize("data,runs,longest",[
 ([1]*10,0,0),([2]*10,1,10),([2,2,1,0,3,1,0,2,3,4],3,3)])
def test_runs(data,runs,longest):
    out=backtest(data,np.tile([1,2],(10,1)),.95)
    assert (out["episodes"],out["longest"])==(runs,longest)
    assert out["count"]==len(out["exceptions"])
    assert [e["day"] for e in out["exceptions"]]==[i+1 for i,v in enumerate(data) if v>1]
    if runs==3:
        assert [e["run"] for e in out["exceptions"]]==[2,2,1,3,3,3]
    with pytest.raises(ValueError):
        coverage([0,1,.9],.05)
    with pytest.raises(ValueError):
        backtest(data,np.full((10,2),np.nan),.95)
