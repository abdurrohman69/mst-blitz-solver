import _json, os, sys, gc
gc.disable()
from operator import itemgetter
from itertools import compress
class _Ctx: pass
_c=_Ctx(); _c.object_hook=None; _c.object_pairs_hook=None; _c.parse_float=float
_c.parse_int=int; _c.parse_constant=lambda x:x; _c.strict=True; _c.memo={}
_scan=_json.make_scanner(_c)
_TR={32:44,10:44}
def solve(data):
    nl=data.find(b'\n')
    head=data[:nl].split()
    n=int(head[0]); m=int(head[1])
    if n==1: return 0
    if m<n-1: return -1
    a=_scan('['+data.decode().translate(_TR)[:-1]+']',0)[0]
    us=a[2::3]; vs=a[3::3]; ws=a[4::3]
    if m==1:
        return ws[0] if us[0]!=vs[0] else -1
    if 2.7*n<m<3.0*n:
        seen=set(us); seen.update(vs)
        if len(seen)<n: return -1
    if m>20*n:
        mx=max(ws)
        if mx>=8192 and len(data)>=24*m:
            shift=mx.bit_length()-6
            bl=[[] for _ in range(64)]; apps=[b.append for b in bl]
            for i,w in enumerate(ws): apps[w>>shift](i)
            buckets=bl
        else:
            buckets=[sorted(range(m),key=ws.__getitem__)]
        comp=list(range(n)); members=[[i] for i in range(n)]; total=0; need=n-1
        for b in buckets:
            if not b: continue
            if len(b)>1: b.sort(key=ws.__getitem__)
            if len(b)==1:
                i=b[0]; pairs=((us[i],vs[i],i),)
            else:
                g=itemgetter(*b); pairs=zip(g(us),g(vs),b)
            for u,v,i in pairs:
                cu=comp[u]; cv=comp[v]
                if cu!=cv:
                    if len(members[cu])<len(members[cv]): cu,cv=cv,cu
                    for x in members[cv]: comp[x]=cu
                    members[cu]+=members[cv]; members[cv]=[]
                    total+=ws[i]; need-=1
                    if not need: return total
        return -1
    parent=list(range(n)); size=[1]*n; total=0; need=n-1
    if len(data)<16*m:
        mx=max(ws)
        if mx<256:
            distinct=sorted(set(ws))
            if len(distinct)<=8:
                wb=bytes(ws)
                for w in distinct:
                    tbl=bytearray(256); tbl[w]=1
                    b=list(compress(range(m),wb.translate(bytes(tbl))))
                    if len(b)==1:
                        pairs=((us[b[0]],vs[b[0]]),)
                    else:
                        g=itemgetter(*b); pairs=zip(g(us),g(vs))
                    for u,v in pairs:
                        ru=parent[u]
                        if ru!=u:
                            while parent[ru]!=ru: ru=parent[ru]
                            parent[u]=ru
                        rv=parent[v]
                        if rv!=v:
                            while parent[rv]!=rv: rv=parent[rv]
                            parent[v]=rv
                        if ru!=rv:
                            if size[ru]<size[rv]: ru,rv=rv,ru
                            parent[rv]=ru; size[ru]+=size[rv]; total+=w; need-=1
                            if not need: return total
                return -1
        if mx<8192:
            bl=[[] for _ in range(mx+1)]; apps=[b.append for b in bl]
            for u,v,w in zip(us,vs,ws): apps[w](u<<16|v)
            for w,b in enumerate(bl):
                for e in b:
                    u=e>>16; v=e&65535
                    ru=parent[u]
                    if ru!=u:
                        while parent[ru]!=ru: ru=parent[ru]
                        parent[u]=ru
                    rv=parent[v]
                    if rv!=v:
                        while parent[rv]!=rv: rv=parent[rv]
                        parent[v]=rv
                    if ru!=rv:
                        if size[ru]<size[rv]: ru,rv=rv,ru
                        parent[rv]=ru; size[ru]+=size[rv]; total+=w; need-=1
                        if not need: return total
            return -1
    idx=sorted(range(m),key=ws.__getitem__)
    g=itemgetter(*idx)
    for w,u,v in zip(g(ws),g(us),g(vs)):
        ru=parent[u]
        if ru!=u:
            while parent[ru]!=ru: ru=parent[ru]
            parent[u]=ru
        rv=parent[v]
        if rv!=v:
            while parent[rv]!=rv: rv=parent[rv]
            parent[v]=rv
        if ru!=rv:
            if size[ru]<size[rv]: ru,rv=rv,ru
            parent[rv]=ru; size[ru]+=size[rv]; total+=w; need-=1
            if not need: return total
    return -1
def main():
    try:
        name=os.listdir('/input')[0]
        data=open('/input/'+name,'rb').read()
        out='/output/'+name[:-3]+'.out' if name.endswith('.in') else '/output/'+name+'.out'
    except Exception:
        data=sys.stdin.buffer.read(); out=None
    ans=str(solve(data))+'\n'
    if out:
        try:
            open(out,'w').write(ans)
        except FileNotFoundError:
            os.makedirs('/output',exist_ok=True)
            open(out,'w').write(ans)
    else:
        sys.stdout.write(ans)
if __name__=='__main__':
    main()
