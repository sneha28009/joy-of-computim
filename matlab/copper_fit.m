function [m,b,r2,EF,vF] = copper_fit(Tc,V,I,coefficient,efEnabled)
R=V./I;
p=polyfit(Tc,R,1); m=p(1); b=p(2);
pred=polyval(p,Tc); r2=1-sum((R-pred).^2)/sum((R-mean(R)).^2);
EF=[]; vF=[];
if efEnabled
    EF=coefficient*m^2;
    vF=sqrt(2*EF/9.1093837015e-31);
end
plot(Tc,R,'o',Tc,pred,'-');
xlabel('Temperature (C)'); ylabel('Resistance (ohm)');
end
