slot=[0 120 240];
p=500+round(slot*2000/270);
travel=[p(1:2)+round(60*2000/270),500+round(180*2000/270)];
for t=-300:600
 d=t/10;
 ok=all(slot+d>=0 & slot+d<=270);
 assert(ok==(t>=0 && t<=300))
 if ~ok, continue, end
 raw=[p travel]+round(d*2000/270);
 assert(all(raw>=500 & raw<=2500))
 assert(max(abs((raw-500)*270/2000-([slot 60 180 180]+d)))<=0.18)
 assert(all(diff(raw(1:3))==diff(p)))
end
disp('PASS 901 offsets, 301 feasible, three work / travel positions')
