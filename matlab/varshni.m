function eg = varshni(T, eg0, alpha, beta)
eg = eg0 - alpha.*T.^2./(T + beta);
plot(T, eg, 'LineWidth', 2);
xlabel('Temperature (K)'); ylabel('Bandgap (eV)');
end
