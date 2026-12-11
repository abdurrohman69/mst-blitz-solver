"""Exact minimum spanning tree total, built for speed in pure stdlib Python.

Reads one graph (n m, then m lines u v w) from /input/<id>.in and writes the
MST total weight, or -1 when disconnected, to /output/<id>.out. Outside the
harness it falls back to stdin/stdout.

Design, from profiling the shapes in the rules (dense, many equal weights,
chain, star, disconnected, loops/repeated edges, zeros and giants):
- Parse the whole file in one C pass: the CPython JSON scanner over the text
  with spaces/newlines translated to commas. Importing _json directly avoids
  the full json package's import cost, which counts against CPU time.
- Edges are packed into single integers (w<<32 | u<<16 | v) so sorting is a
  fast integer sort, never tuple comparison.
- A 64-bucket radix pass on the top bits of the weight range cuts the sort
  work; when weights are tiny (<8192) edges are bucketed by exact weight and
  no sort happens at all. When the average bytes per edge is small (weights
  spread over many digit lengths, where top-bit buckets skew badly) a plain
  packed sort is used instead.
- Kruskal with union-by-size and path halving, stopping as soon as n-1 edges
  are taken. Very dense graphs use small-to-large component labels, which
  answer "same component?" in one array lookup.
- Cheap exact shortcuts: n==1 -> 0, m<n-1 -> -1 before parsing the body,
  and an isolated-vertex check on sparse shapes.
Weights are exact Python integers throughout (answers can pass 2**63).
"""
import _json, os, sys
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
    if 2.7*n<m<3.0*n:
        seen=set(us); seen.update(vs)
        if len(seen)<n: return -1
    mx=max(ws)
    parent=list(range(n)); size=[1]*n; total=0; need=n-1
    if mx<8192:
        buckets=[[] for _ in range(mx+1)]
        apps=[b.append for b in buckets]
        for u,v,w in zip(us,vs,ws): apps[w](u<<16|v)
        for w,b in enumerate(buckets):
            for e in b:
                ru=e>>16; rv=e&65535
                while parent[ru]!=ru: parent[ru]=parent[parent[ru]]; ru=parent[ru]
                while parent[rv]!=rv: parent[rv]=parent[parent[rv]]; rv=parent[rv]
                if ru!=rv:
                    if size[ru]<size[rv]: ru,rv=rv,ru
                    parent[rv]=ru; size[ru]+=size[rv]; total+=w; need-=1
                    if not need: return total
        return -1
    if len(data)<24*m:
        edges=[w<<32|u<<16|v for u,v,w in zip(us,vs,ws)]; edges.sort(); buckets=[edges]
    else:
        shift=mx.bit_length()-6
        buckets=[[] for _ in range(64)]
        apps=[b.append for b in buckets]
        for u,v,w in zip(us,vs,ws): apps[w>>shift](w<<32|u<<16|v)
    if m>20*n:
        comp=list(range(n)); members=[[i] for i in range(n)]
        for b in buckets:
            b.sort()
            for e in b:
                cu=comp[e>>16&65535]; cv=comp[e&65535]
                if cu!=cv:
                    if len(members[cu])<len(members[cv]): cu,cv=cv,cu
                    for x in members[cv]: comp[x]=cu
                    members[cu]+=members[cv]; members[cv]=[]
                    total+=e>>32; need-=1
                    if not need: return total
        return -1
    for b in buckets:
        b.sort()
        for e in b:
            ru=e>>16&65535; rv=e&65535
            while parent[ru]!=ru: parent[ru]=parent[parent[ru]]; ru=parent[ru]
            while parent[rv]!=rv: parent[rv]=parent[parent[rv]]; rv=parent[rv]
            if ru!=rv:
                if size[ru]<size[rv]: ru,rv=rv,ru
                parent[rv]=ru; size[ru]+=size[rv]; total+=e>>32; need-=1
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
