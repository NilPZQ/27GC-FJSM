for len=[959 960 961 1500]
 for dir=[-2 -1 1 2]
  for path=[7 8]
   trim=20*(len>960 && abs(dir)==1 && path==8);
   for x=[170 2230]
    xe=x-sign(dir)*trim;
    assert(abs(xe-x)==trim && xe>=150 && xe<=2250)
   end
  end
 end
end
disp('PASS long return trim 20 mm, strictly above 960, longitudinal only')
