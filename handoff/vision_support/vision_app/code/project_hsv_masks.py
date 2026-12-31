"""Exact configured HSV masks via range-bit tables; never caches image results."""
import cv2
import numpy as np
_key=None
_tables=None
def masks_from_split(h,s,v,document):
    global _key,_tables
    key=tuple((int(c['color_id']),tuple((tuple(r['lower']),tuple(r['upper'])) for r in c['ranges'])) for c in document['colors'])
    if sum(len(r) for _,r in key)>8:return None
    if key!=_key:
        tables=[np.zeros(256,np.uint8) for _ in range(3)];colors={};index=0
        for color,ranges in key:
            bits=0
            for lo,hi in ranges:
                bit=1<<index;index+=1;bits|=bit
                for channel in range(3):tables[channel][lo[channel]:hi[channel]+1]|=bit
            colors[color]=bits
        _key=key;_tables=(tables,colors)
    tables,colors=_tables
    matched=cv2.bitwise_and(cv2.bitwise_and(cv2.LUT(h,tables[0]),cv2.LUT(s,tables[1])),cv2.LUT(v,tables[2]))
    masks={color:cv2.compare(cv2.bitwise_and(matched,int(bits)),0,cv2.CMP_NE) for color,bits in colors.items()}
    return masks,cv2.compare(matched,0,cv2.CMP_NE)
