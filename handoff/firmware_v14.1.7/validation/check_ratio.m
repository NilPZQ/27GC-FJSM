old=single([73 143 78 56 85 133 85 85]);
for pair=single([73 143;100 30;90 140;110 60;90 175;100 15;10 80;170 100])'
 h=pair(1); o=pair(2); k=(o-h)/70;
 y=h+(old-73)*k;
 assert(y(1)==h && y(2)==o && all(abs((y-h)/k+73-old)<0.0001))
 assert(all(sign(y(2)-y(4))==sign(k)))
 if h==10 || h==170
  assert(y(4)<0 || y(4)>180)
 else
  assert(all(y>=0 & y<=180))
 end
end
disp('PASS linear mapping, both directions, ratios below/above 1 and extrapolation')
