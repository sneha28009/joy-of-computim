function u = planck_blackbody(wavelength_nm, T)
lambda = wavelength_nm*1e-9;
h=6.62607015e-34;c=299792458;k=1.380649e-23;
x=h*c./(lambda*k*T);
u=(8*pi*h*c./lambda.^5)./expm1(x);
plot(wavelength_nm,u,'LineWidth',2);
xlabel('Wavelength (nm)'); ylabel('Spectral energy density');
end
