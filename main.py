import os,json,urllib.request as U,urllib.error as X
E=os.environ.get("MAKEFUN_ENV_URL","http://store:8080");B=20000
N=[];J=[];NM=[];CB=[];CW=[]
for i in range(32):
 r=i//4;f=(i%4)*2+(r&1);NM.append(chr(97+f)+str(r+1));a=[];b=[]
 c=4 if 2<=f<=5 and 2<=r<=5 else 0
 CB.append(100+r*6+c+(5 if r==0 else 0));CW.append(100+(7-r)*6+c+(5 if r==7 else 0))
 for df,dr in((-1,1),(1,1),(-1,-1),(1,-1)):
  nf,nr=f+df,r+dr;a.append(nr*4+nf//2 if 0<=nf<8 and 0<=nr<8 else-1)
  nf,nr=f+2*df,r+2*dr;b.append(nr*4+nf//2 if 0<=nf<8 and 0<=nr<8 else-1)
 N.append(a);J.append(b)
def dirs(p,s):
 return(0,1,2,3)if abs(p)==2 else((0,1)if s>0 else(2,3))
def gen(b,s):
 caps=[]
 def rec(bd,pos,p,path,cp):
  ext=False
  for d in dirs(p,s):
   n=N[pos][d];j=J[pos][d]
   if n>=0 and j>=0 and bd[n]*s<0 and bd[j]==0:
    ext=True;nb=bd[:];nb[pos]=0;nb[n]=0
    crown=abs(p)==1 and(j//4==(7 if s>0 else 0))
    nb[j]=2*s if crown else p
    if crown:caps.append((path+(j,),cp+(n,)))
    else:rec(nb,j,p,path+(j,),cp+(n,))
  if not ext and cp:caps.append((path,cp))
 for i,p in enumerate(b):
  if p*s>0:rec(b,i,p,(i,),())
 if caps:return caps,True
 mv=[]
 for i,p in enumerate(b):
  if p*s>0:
   for d in dirs(p,s):
    n=N[i][d]
    if n>=0 and b[n]==0:mv.append(((i,n),()))
 return mv,False
def ap(b,m,s):
 path,cp=m;nb=b[:];p=nb[path[0]];nb[path[0]]=0
 for c in cp:nb[c]=0
 e=path[-1]
 if abs(p)==1 and e//4==(7 if s>0 else 0):p=2*s
 nb[e]=p;return nb
def mob(b,s):
 t=0
 for i,p in enumerate(b):
  if p*s>0:
   for d in dirs(p,s):
    n=N[i][d]
    if n>=0 and(b[n]==0 or(b[n]*s<0 and J[i][d]>=0 and b[J[i][d]]==0)):t+=1
 return t
def ev(b,s):
 sc=0
 for i,p in enumerate(b):
  if p==1:sc+=CB[i]
  elif p==-1:sc-=CW[i]
  elif p==2:sc+=260+(6 if 8<=i<24 else 0)
  elif p==-2:sc-=260+(6 if 8<=i<24 else 0)
 return(sc+2*(mob(b,1)-mob(b,-1)))*s
TT={};nodes=0
class Stop(Exception):pass
def order(b,mv,ttm):
 def k(m):
  v=0
  if m[0]==ttm:v+=10**6
  for c in m[1]:v+=100+50*abs(b[c])
  return-v
 return sorted(mv,key=k)
def qs(b,s,a,be,ply,nc):
 global nodes;nodes+=1
 if nodes>B:raise Stop
 if nc>=40:return 0
 mv,cap=gen(b,s)
 if not mv:return-10**5+ply
 if not cap:
  st=ev(b,s)
  if st>=be:return be
  if st>a:a=st
  return a
 for m in order(b,mv,None):
  sc=-qs(ap(b,m,s),-s,-be,-a,ply+1,0)
  if sc>=be:return be
  if sc>a:a=sc
 return a
def ab(b,s,dep,a,be,ply,nc):
 global nodes;nodes+=1
 if nodes>B:raise Stop
 if nc>=40:return 0
 if dep<=0:return qs(b,s,a,be,ply,nc)
 key=(tuple(b),s,nc)
 ent=TT.get(key);ttm=None
 if ent:
  ed,es,ef,ttm=ent
  if ed>=dep:
   if ef==0:return es
   if ef==1 and es>=be:return es
   if ef==2 and es<=a:return es
 mv=gen(b,s)[0]
 if not mv:return-10**5+ply
 a0=a;best=None;bs=-10**9
 for m in order(b,mv,ttm):
  sc=-ab(ap(b,m,s),-s,dep-1,-be,-a,ply+1,0 if m[1] else nc+1)
  if sc>bs:bs=sc;best=m[0]
  if sc>a:a=sc
  if a>=be:break
 fl=0 if a0<bs<be else(1 if bs>=be else 2)
 TT[key]=(dep,bs,fl,best)
 return bs
def choose(b,s,nc):
 global nodes,TT
 mv=gen(b,s)[0]
 if len(mv)==1:return mv[0]
 TT={};nodes=0;best=mv[0]
 for dep in range(1,20):
  try:
   a=-10**9;bm=None;bs=-10**9
   for m in order(b,mv,best[0]):
    sc=-ab(ap(b,m,s),-s,dep-1,-10**9,-a,1,0 if m[1] else nc+1)
    if sc>bs:bs=sc;bm=m
    if sc>a:a=sc
   best=bm
   if nodes>B:break
  except Stop:break
 return best
def post(p,o):
 req=U.Request(E+p,data=json.dumps(o).encode(),headers={"Content-Type":"application/json"})
 try:
  with U.urlopen(req)as r:return json.loads(r.read())
 except X.HTTPError as e:return{"_err":e.code}
 except Exception:return{"_err":0}
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done"or"_err"in g:return
  while g.get("status")=="your_move":
   q=g["position"].split()
   mp={".":0,"b":1,"B":2,"w":-1,"W":-2}
   b=[mp[c]for c in q[0]];s=1 if q[1]=="b"else-1
   legal=g.get("legal_moves")or[]
   mv=choose(b,s,int(q[2]));ms="".join(NM[i]for i in mv[0])
   if legal and ms not in legal:ms=legal[0]
   r=post("/move",{"game":g["game"],"move":ms})
   if"_err"in r and legal:
    r=post("/move",{"game":g["game"],"move":legal[0]})
   if"_err"in r:return
   g=r
main()
