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


def test_normal_and_euler():
    mu=np.array([.002,.001])
    cov=np.array([[.001,-.0001],[-.0001,.0004]])
    w=np.array([.6,.4])
    risk,margins,contribution=normal(mu,cov,w,.975)
    assert risk[0]==pytest.approx(norm.ppf(.975)*np.sqrt(w@cov@w)-w@mu)
    np.testing.assert_allclose(contribution.sum(axis=1),risk)
    for i,h in enumerate(np.eye(2)*1e-6):
        np.testing.assert_allclose((normal(mu,cov,w+h,.975)[0]-normal(mu,cov,w-h,.975)[0])/2e-6,margins[:,i],atol=1e-9)


def test_tail_and_simulation():
    q,es=mc(99,100000,0,1,.975)
    assert q==pytest.approx(t.ppf(.975,6)*np.sqrt(4/6),abs=.06)
    assert es>q
    (q,es),shape=tail(np.random.default_rng(33).exponential(size=50000),.975)
    assert q==pytest.approx(-np.log(.025),abs=.12)
    assert es==pytest.approx(q+1,abs=.15)
    assert abs(shape)<.12


def test_rolling():
    loss=sample(7)[:,1]
    a=forecast(loss,.975)
    np.testing.assert_allclose(a,forecast_numpy(loss,.975),atol=1e-12)
    loss[900:]=.01
    np.testing.assert_allclose(a[:401],forecast(loss,.975)[:401])
    with pytest.raises(ValueError):forecast(loss,.99,len(loss))


def test_likelihood():
    for hits in [np.zeros(100),np.ones(100)]:
        p=coverage(hits,.05)
        assert p["kupiec"]<.01 and p["independence"] is None
    hit=np.array([1]*10+[0]*90)
    stats=coverage(hit,.1)
    assert stats["kupiec"]==pytest.approx(1) and stats["independence"]<.01
    pred=np.tile([1.,2.],(100,1))
    assert backtest(hit*2,pred,.9)["residual"]==pytest.approx(0)
    assert backtest(hit*3,pred,.9)["residual"]<0


def test_joint_stress():
    a=analyze()
    assert all(es>=q for q,es in a["methods"].values())
    assert sum(a["weights"])==pytest.approx(1)
    assert a["stresses"]["Inflation"][0]==pytest.approx(.02)
    assert min(a["stratified"])>1
    assert a["test"]["n"]==1500
    with pytest.raises(ValueError):analyze(paths=2001)
