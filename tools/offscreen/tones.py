import sys,numpy as np
for p in sys.argv[1:]:
    a=np.fromfile(p,dtype='<f4')[::2]; n=12000; out=[]
    for i in range(0,len(a)-n,n):
        w=a[i:i+n]; r=np.sqrt((w*w).mean())
        hz=0 if r<1e-3 else int(round(np.abs(np.fft.rfft(w*np.hanning(n))).argmax()*48000/n/100)*100)
        if out and out[-1][0]==hz: out[-1][1]+=.25
        else: out.append([hz,.25])
    print(p.split('/')[-1],' '.join(f'{h}:{t:g}s' for h,t in out))
