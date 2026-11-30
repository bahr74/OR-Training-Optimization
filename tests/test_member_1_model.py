"""Independent analytical and adaptive-integrator checks of the shared simulator."""
import numpy as np
import pytest
from scipy.integrate import solve_ivp
from src.model import simulate, athlete_parameters

SETTINGS={'method':'exact','control':'left','time_unit':'day','load_unit':'percent','state_unit':'arbitrary'}
ZERO={'fitness':0.,'fatigue':0.,'performance_offset':0.}


@pytest.mark.parametrize('athlete',['athlete_1','athlete_2'])
@pytest.mark.parametrize('control',['left','right','linear'])
@pytest.mark.parametrize('load,initial',[(0.,ZERO),(0.,{'fitness':500.,'fatigue':300.,'performance_offset':7.}),
                                       (45.,{'fitness':30.,'fatigue':10.,'performance_offset':12.})])
def test_known_solutions(athlete,control,load,initial):
    t=np.array([0.,.001,.2,1.,7.,31.,128.]); pars=athlete_parameters(athlete)
    result=simulate(t,np.full_like(t,load),pars,initial,{**SETTINGS,'control':control})
    for field,tau,k in [('fitness',pars['tau1'],pars['k1']),('fatigue',pars['tau2'],pars['k2'])]:
        # Whole-horizon closed form, independently derived by integrating factor.
        expected=initial[field]*np.exp(-t/tau)+k*load*tau*(1-np.exp(-t/tau))
        np.testing.assert_allclose(result[field],expected,rtol=0,atol=1e-9)
    np.testing.assert_allclose(result['performance'],initial['performance_offset']+result['fitness']-result['fatigue'],rtol=0,atol=1e-12)


@pytest.mark.parametrize('athlete',['athlete_1','athlete_2'])
@pytest.mark.parametrize('control',['left','right','linear'])
def test_independent_ode_solver(athlete,control):
    t=np.array([0.,.2,1.,3.,3.1,17.]);load=np.array([10.,80.,20.,0.,60.,30.])
    pars=athlete_parameters(athlete)
    result=simulate(t,load,pars,ZERO,{**SETTINGS,'control':control})
    for name,tau,k in [('fitness',pars['tau1'],pars['k1']),('fatigue',pars['tau2'],pars['k2'])]:
        expected=[0.]
        for i in range(len(t)-1):
            def rhs(time,value):
                q=load[i] if control=='left' else load[i+1]
                if control=='linear': q=load[i]+(load[i+1]-load[i])*(time-t[i])/(t[i+1]-t[i])
                return -value/tau+k*q
            expected.append(solve_ivp(rhs,(t[i],t[i+1]),[expected[-1]],method='DOP853',rtol=1e-12,atol=1e-12).y[0,-1])
        np.testing.assert_allclose(result[name],expected,rtol=1e-11,atol=1e-9)


def test_linear_refinement_preserves_same_control():
    pars=athlete_parameters('athlete_1')
    coarse=simulate([0.,8.,16.],[10.,26.,42.],pars,ZERO,{**SETTINGS,'control':'linear'})
    fine=simulate(np.linspace(0,16,65),10+2*np.linspace(0,16,65),pars,ZERO,{**SETTINGS,'control':'linear'})
    for field in ['fitness','fatigue','performance']:
        np.testing.assert_allclose(coarse[field],fine[field][::32],rtol=0,atol=1e-9)


def test_tiny_interval_linear_limit():
    r=simulate([0,1e-12],[20,80],athlete_parameters('athlete_1'),ZERO,{**SETTINGS,'control':'linear'})
    assert r['fitness'][-1]==pytest.approx(50e-12,rel=1e-12)


def test_interval_endpoints_and_input_immutability():
    t=np.array([0.,1.]);q=np.array([0.,100.]); pars=athlete_parameters('athlete_1')
    left=simulate(t,q,pars,ZERO,SETTINGS)
    right=simulate(t,q,pars,ZERO,{**SETTINGS,'control':'right'})
    assert left['fitness'][-1]==0
    assert right['fitness'][-1]>0
    right['time'][0]=5; right['training_load'][0]=5
    np.testing.assert_array_equal(t,[0,1]);np.testing.assert_array_equal(q,[0,100])
    assert pars==athlete_parameters('athlete_1')


@pytest.mark.parametrize('key,value',[('tau1',0),('tau2',-1),('k1',np.nan),('k2',np.inf),('tau1',[25]),('k1',1+2j),('k1',True)])
def test_bad_parameters(key,value):
    pars=athlete_parameters('athlete_1');pars[key]=value
    with pytest.raises(ValueError): simulate([0,1],[10,10],pars,ZERO,SETTINGS)


@pytest.mark.parametrize('t,q',[([],[]),([0],[10]),([[0,1]],[10,10]),([0,1],[[10,10]]),
                               ([1,0],[10,10]),([0,0],[10,10]),([0,np.inf],[10,10]),
                               ([0,1],[10,np.nan]),([0,1],[10]),([0,1],[-1,10]),
                               ([0,1],[10,101]),([0,1],[10+1j,20]),([0,'1'],[10,10])])
def test_invalid_arrays(t,q):
    with pytest.raises(ValueError): simulate(t,q,athlete_parameters('athlete_1'),ZERO,SETTINGS)


@pytest.mark.parametrize('key,value',[('time_unit','hour'),('load_unit','fraction'),('state_unit','kg'),
                                    ('method','euler'),('control','unknown')])
def test_invalid_settings(key,value):
    with pytest.raises(ValueError): simulate([0,1],[0,0],athlete_parameters('athlete_1'),ZERO,{**SETTINGS,key:value})


def test_missing_fields_and_initial_validation():
    pars=athlete_parameters('athlete_1')
    for p,s,n in [(dict(tau1=25),ZERO,SETTINGS),(pars,{},SETTINGS),(pars,{**ZERO,'fatigue':np.nan},SETTINGS),(pars,ZERO,{})]:
        with pytest.raises(ValueError):simulate([0,1],[0,0],p,s,n)
    with pytest.raises(ValueError):athlete_parameters('unknown')


def test_general_initial_performance_intercept():
    r=simulate([5,6],[0,0],athlete_parameters('athlete_2'),{'fitness':30,'fatigue':10,'performance_offset':100},SETTINGS)
    assert r['performance'][0]==120
