from app.physics.conversions import wavelength_nm_to_ev,celsius_to_kelvin,ev_to_joules
from app.physics.theory import varshni,fermi_dirac,wien_peak_nm
from app.physics.regression import linear_fit
from app.physics.sensor import ntc_fit

def test_conversions():
    assert abs(wavelength_nm_to_ev(470)-2.638297872)<1e-6
    assert abs(celsius_to_kelvin(25)-298.15)<1e-12
    assert ev_to_joules(1)>0
def test_fermi_midpoint():
    assert fermi_dirac(5.0,5.0,300)==0.5
def test_varshni():
    assert abs(varshni(300,1.519,0.000541,204)-1.422392857)<0.01
def test_wien():
    assert abs(wien_peak_nm(4000)-724.4)<1
def test_linear_slope():
    fit=linear_fit([1,2,3,4,5],[2,4,6,8,10])
    assert abs(fit["slope"]-2)<1e-10
    assert fit["r_squared"]>0.999
def test_ntc_known_beta():
    import numpy as np
    T=np.array([273.15,298.15,323.15,348.15,373.15])
    beta=4000
    R=1000*np.exp(beta*(1/T-1/298.15))
    fit=ntc_fit((T-273.15).tolist(),R.tolist())
    assert abs(fit["beta"]-beta)<20
