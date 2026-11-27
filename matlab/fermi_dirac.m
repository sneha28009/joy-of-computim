function f = fermi_dirac(E_ev, EF_ev, T)
k=1.380649e-23;e=1.602176634e-19;
kT_ev=k*T/e;
f=1./(1+exp((E_ev-EF_ev)/kT_ev));
plot(E_ev,f,'LineWidth',2);
xlabel('Energy (eV)'); ylabel('Occupancy');
end
