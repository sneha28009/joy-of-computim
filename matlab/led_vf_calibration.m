function [slope, intercept, r2] = led_vf_calibration(T, Vf)
p=polyfit(T,Vf,1); intercept=p(2); slope=p(1);
pred=polyval(p,T); ssr=sum((Vf-pred).^2); sst=sum((Vf-mean(Vf)).^2);
r2=1-ssr/sst;
plot(T,Vf,'o',T,pred,'-');
xlabel('Temperature (C)'); ylabel('Forward voltage (V)');
end
