function [rtheta, intercept] = thermal_resistance(Pdiss, deltaT)
p=polyfit(Pdiss,deltaT,1); rtheta=p(1); intercept=p(2);
plot(Pdiss,deltaT,'o',Pdiss,polyval(p,Pdiss),'-');
xlabel('Power dissipation (W)'); ylabel('Delta T (C)');
end
