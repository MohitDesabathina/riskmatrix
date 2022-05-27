import numpy as np
import pytest
from scipy.stats import norm,t
from engine import empirical,normal,sample,tail,coverage,mc,forecast,forecast_numpy,backtest,analyze


def test_quantile():
    assert empirical(np.arange(10.),.85)==pytest.approx((8.,(9+4)/1.5))
    assert empirical(np.ones(30),.95)==(1,1)
    assert empirical(np.arange(100.),.95)==pytest.approx((94.,97.))
    with pytest.raises(ValueError):tail(np.ones(100),.975)
    with pytest.raises(ValueError):empirical(np.array([np.nan]),.95)


