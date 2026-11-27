function [ev, joules, volts] = bandgap_calc(wavelength_nm)
lambda_m = wavelength_nm * 1e-9;
h = 6.62607015e-34; c = 299792458; e = 1.602176634e-19;
joules = h*c/lambda_m;
ev = joules/e;
volts = ev;
end
