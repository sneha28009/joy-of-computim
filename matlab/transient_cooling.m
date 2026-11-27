function T = transient_cooling(t,tau,initialDelta,offset)
T=offset+initialDelta*exp(-t/tau);
plot(t,T,'LineWidth',2);
xlabel('Time (s)'); ylabel('Temperature (C)');
end
