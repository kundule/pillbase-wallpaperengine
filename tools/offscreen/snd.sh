for t in loop list once script; do for v in old new; do WAV=/tmp/$t.$v.raw bash $S/run1.sh $v $S/t_$t t_${t}_$v sound 17; done; done
python3 $S/tones.py /tmp/*.raw; cmp <(tail -c +1 /tmp/loop.old.raw | head -c 100) /dev/null 2>/dev/null
python3 - <<'P'
import numpy as np
a,b=[np.fromfile(f'/tmp/loop.{v}.raw',dtype='<f4') for v in('old','new')]
a,b=[x[np.argmax(np.abs(x)>0):] for x in(a,b)]; n=min(len(a),len(b)); print('loop samples compared',n,'largest difference',np.abs(a[:n]-b[:n]).max())
P
grep -hiE 'script|exception|error' $S/out/t_script_new.log | head -5
