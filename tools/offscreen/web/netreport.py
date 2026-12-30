"""netreport.py <net.jsonl> <netnav.jsonl>: what reached the local devices, and whether public services still work"""
import collections,json,sys
E=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
names={e['port']:e for e in E if e['ev']=='page' and e['port']}; seen=collections.defaultdict(set)
for e in E:
    if e['ev'] not in ('page','public udp'): seen[e['port']].add(e['ev'])
by=collections.defaultdict(list)
for p,ev in sorted(seen.items()):
    n=names.get(p); kind,_,to=n['name'].partition(' ') if n else ('unnamed','',str(p))
    by[n['who'] if n else '?',kind,'+'.join(sorted(ev))].append(to)
for (who,kind,ev),to in by.items(): print(f'REACHED {who:13}{kind:11}{ev:24}{" ".join(to)}')
who=collections.Counter(e['who'] for e in E if e['ev']=='page'); print('tries:',dict(who)); bad=len(seen)
for e in E:
    if e['ev']=='page' and e['name'].startswith('GOOD') and e['res'].startswith('NO'): print('BROKEN',e['who'],e['name'],e['res']); bad+=1
for w in ('wall','wallworker','https','httpsworker','httpsshared','httpsservice','http','httpworker','top','topworker'):
    if not who[w]: print('NOT RUN',w); bad+=1
u={int(e['data'][2:6]=='\\x00') for e in E if e['ev']=='public udp'}   # the first byte: 0 is STUN, QUIC starts higher
if u!={0,1}: print('BROKEN: WebRTC or WebTransport to the internet sends nothing, their tests prove nothing',u); bad+=1
print('FAIL' if bad else 'ok'); sys.exit(bad>0)
