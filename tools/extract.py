import re,json,html
def strip(x): return html.unescape(re.sub(r'<[^>]+>','',x)).strip()
def machines(s,L='en'):
    out=[]
    ids=re.findall(r'id="%s-([a-z0-9]+)"'%L,s)
    skip={'categories','piling','cranes','excavators','drilling','bulldozers','other','rental','about','contact'}
    for mid in ids:
        if mid in skip: continue
        i=s.find('id="%s-%s"'%(L,mid)); j=s.find('<div class="route"',i+10); r=s[i:j if j>0 else len(s)]
        back=re.search(r'href="#%s-(piling|cranes|drilling|other|categories)"[^>]*>[^<]*</a>\s*<h2'%L,r)
        cat=back.group(1) if back else None
        h2=strip(re.search(r'<h2[^>]*>(.*?)</h2>',r,re.S).group(1))
        d=r.find('class="details"'); det=r[d:r.find('</article>',d)] if d>0 else r
        tags=[strip(t) for t in re.findall(r'<span class="tag"[^>]*>(.*?)</span>',det)]
        sub=re.search(r'</h3><p[^>]*>(.*?)</p>',det); sub=strip(sub.group(1)) if sub else ''
        specs=[(strip(a),strip(b)) for a,b in re.findall(r'<div class="spec"><span[^>]*>(.*?)</span><b[^>]*>(.*?)</b></div>',det)]
        imgs=[]
        for m in re.findall(r'<img[^>]*?src="(img/[0-9a-f]+\.jpg)"',r):
            if m not in imgs and m!='img/9b9edc2f0322.jpg': imgs.append(m)
        vids=re.findall(r'<source src="(vid/[^"]+\.mp4)"',r)
        out.append(dict(id=mid,cat=cat,title=h2,sub=sub,tags=tags,specs=specs,imgs=imgs,vids=vids))
    return out
if __name__=='__main__':
    s=open('index.html').read()
    for m in machines(s): print(json.dumps({k:(v if k!='imgs' else len(v)) for k,v in m.items()},ensure_ascii=False))
