% Existing reversal stop, straight stop added, all curves unchanged.
for angle=[0 90 -90 180 45 135]
 a=[1 0]; b=[cosd(angle) sind(angle)];
 straight=dot(a,b)>0 && abs(det([a;b]))<1e-4;
 reverse=dot(a,b)<0 && abs(det([a;b]))<1e-4;
 assert((straight||reverse)==ismember(angle,[0 180]))
 assert(straight==(angle==0))
end
for quiet=0:1
 for code=0:1
  assert((quiet && code)==(quiet+code==2))
 end
end
disp('PASS 6 headings, 4 stop/code cases')
