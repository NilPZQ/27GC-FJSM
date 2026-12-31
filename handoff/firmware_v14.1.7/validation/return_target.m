origin=[2250 150;150 150]; targets=origin+[-20 20;20 20];
assert(isequal(targets,[2230 170;170 170]));
for h=[0 90 180]
 ext=abs([cosd(h) sind(h);sind(h) cosd(h)])*[283;253]/2;
 for z=1:2
 q=targets(z,:)';
 assert(all(q-ext>0 & q+ext<2400))
 m=150-abs(q-origin(z,:)')-ext;
 assert(min(m)==-11.5 && max(m)==3.5)
 fprintf('zone %d heading %d inner margins X %.1f Y %.1f mm\n',z,h,m)
 end
end
disp('PASS coordinates and map outer edges; full start-box containment FAIL expected')
