function [beta,r0,r2] = ntc_fit(T_c,R)
T=T_c+273.15; T0=mean(T);
model=@(p,temp) p(2).*exp(p(1)*(1./temp-1/T0));
p=lsqcurvefit(model,[4000,median(R)],T,R);
beta=p(1); r0=p(2);
pred=model(p,T); r2=1-sum((R-pred).^2)/sum((R-mean(R)).^2);
plot(T_c,R,'o',T_c,pred,'-');
xlabel('Temperature (C)'); ylabel('Resistance (ohm)');
end
