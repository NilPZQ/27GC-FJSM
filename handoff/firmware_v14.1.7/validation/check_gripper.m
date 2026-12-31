old=single([73 143 78 56 85 133 85 85]);
for d=[1 -1]
 for h=single(0:0.5:180)
  a=single(73)+d*(h-single(73));
  y=h+(old-73)*d;
  assert(y(1)==h && all((y-h)*d+73==old))
  ok=all(y>=0 & y<=180);
  assert(ok==((d==1 && h>=17 && h<=110)||(d==-1 && h>=70 && h<=163)))
  if ok
   us=500+floor(y*2000/180+single(.5));
   assert(all(us>=500 & us<=2500))
  end
 end
end
assert(isequal(100-(old-73),single([100 30 95 117 88 40 88 88])))
disp('PASS 722 home/direction pairs, 8 actions, pulse and input limits')
