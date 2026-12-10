import re, json, sys, html, os, glob
LIST, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def clean(b):
    b=re.split(r'<script',b,1)[0]
    t=re.sub(r'<br\s*/?>|</p>|</div>|</li>|</h\d>','\n',b); t=re.sub(r'<[^>]+>','',t)
    return re.sub(r'[ \t\xa0]+',' ',re.sub(r'\n\s*\n+','\n',html.unescape(t))).strip()
res=[]
for it in json.load(open(LIST)):
    pid=it["url"].rsplit("/",1)[-1]; fn=f"{D}/{pid}.html"
    if not os.path.exists(fn): continue
    h=open(fn,encoding='utf-8').read()
    m=re.search(r'article:published_time" content="([^"]+)"',h); date=m.group(1) if m else ""
    i=h.find(f'class="document_{pid}_'); body=h[i:i+60000] if i>=0 else ""
    body=body[body.find('>')+1:]
    ev={}
    for tr in re.finditer(r'<th[^>]*scope="row">(.*?)</th>\s*<td[^>]*>(.*?)</td>',h,re.S):
        k=clean(re.sub(r'<i.*?</i>','',tr.group(1),flags=re.S)); a=re.search(r'href="([^"]+)"',tr.group(2))
        ev[k]=html.unescape(a.group(1)) if a else clean(tr.group(2))
    cat=re.search(r'title="Category">([^<]*)<',h); views=re.search(r'조회 수 <b>(\d+)',h); likes=re.search(r'추천 수 <b>(\d+)',h); ncm=re.search(r'댓글 <b>(\d+)',h)
    bcut=re.split(r'<script',body,1)[0]
    imgs=["https:"+u if u.startswith("//") else u for u in re.findall(r'<img[^>]+src="([^"]+)"',bcut)]
    links=[html.unescape(u) for u in re.findall(r'<a[^>]+href="(https?[^"]+)"',bcut)]
    cm=[]
    for c in re.finditer(r'<span class="date[^"]*"[^>]*>([^<]*)</span>.*?class="comment_\d+_\d+ rhymix_content xe_content[^"]*"[^>]*>(.*?)</div><!--AfterComment',h,re.S):
        t=clean(c.group(2))
        if t: cm.append((c.group(1).strip()+' ' if len(c.group(1))<30 else '')+t[:300])
    m=re.search(r'vm_b_count"[^>]*>\s*(\d+)',h)
    rec=re.search(r'추천\s*</span>\s*<span[^>]*>\s*(\d+)',h)
    res.append({**it,"id":pid,"date":date,"body":clean(body)[:4000],"imgs":imgs[:8],"links":links[:15],"comments":cm[:60],"bought":int(m.group(1)) if m else None,"extra":ev,"cat":cat.group(1) if cat else "","views":int(views.group(1)) if views else 0,"likes":int(likes.group(1)) if likes else 0,"ncomments":int(ncm.group(1)) if ncm else 0})
json.dump(res,open(OUT,"w"),ensure_ascii=False,indent=1); print(len(res))
