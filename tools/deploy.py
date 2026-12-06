import os,sys,json,uuid,requests
SITE=sys.argv[1]; import subprocess; subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'gen_seo.py'),SITE],check=True); A='1da487b47af9cc9e119577166f5142e8'; P='bat-equipment'
CT={'.jpg':'image/jpeg','.png':'image/png','.gif':'image/gif','.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.ico':'image/x-icon','.webp':'image/webp','.mp4':'video/mp4','.txt':'text/plain; charset=utf-8','.xml':'application/xml','.json':'application/json; charset=utf-8'}
files={}
for root,ds,fs in os.walk(SITE):
    ds[:]=[d for d in ds if not d.startswith('.') and d!='tools']
    for f in fs:
        if f.startswith('.') or f.endswith('.md'): continue
        full=os.path.join(root,f); rel='/'+os.path.relpath(full,SITE)
        files[rel]=full
# worker modules
mods=[]; table=[]
for i,(rel,full) in enumerate(sorted(files.items())):
    name=f'a{i}.bin'; mods.append((name,open(full,'rb').read()))
    table.append((rel,name,CT.get(os.path.splitext(rel)[1].lower(),'application/octet-stream')))
imports='\n'.join(f'import m{i} from "./{n}";' for i,(r,n,c) in enumerate(table))
routes=',\n'.join(f'{json.dumps(r)}:[m{i},{json.dumps(c)}]' for i,(r,n,c) in enumerate(table))
js=f'''{imports}
const R={{{routes}}};
export default {{ async fetch(req) {{
  let p=decodeURIComponent(new URL(req.url).pathname);
  if(p.endsWith('/')) p+='index.html';
  const hit=R[p]||R[p+'/index.html']||R[p+'.html'];
  if(!hit) return new Response('Not found',{{status:404,headers:{{'cache-control':'no-store'}}}});
  const img=!hit[1].startsWith('text/')&&!hit[1].includes('xml')&&!hit[1].includes('json');
  const h={{'content-type':hit[1],'accept-ranges':'bytes','cache-control':img?'public, max-age=31536000, immutable':'public, max-age=0, must-revalidate'}};
  const body=hit[0], len=body.byteLength, r=req.headers.get('range');
  const m=r&&/bytes=([0-9]*)-([0-9]*)/.exec(r);
  if(m){{let a=m[1]===''?Math.max(0,len-parseInt(m[2])):parseInt(m[1]);let b=(m[1]!==''&&m[2]!=='')?Math.min(parseInt(m[2]),len-1):len-1;
    if(isNaN(a)||a>=len||a>b) return new Response(null,{{status:416,headers:{{'content-range':'bytes */'+len}}}});
    h['content-range']='bytes '+a+'-'+b+'/'+len; return new Response(body.slice(a,b+1),{{status:206,headers:h}});}}
  return new Response(body,{{headers:h}});
}} }};
'''
b=str(uuid.uuid4())
def part(name,fn,ct,data):
    return (f'--{b}\r\nContent-Disposition: form-data; name="{name}"; filename="{fn}"\r\nContent-Type: {ct}\r\n\r\n').encode()+data+b'\r\n'
meta=json.dumps({'main_module':'_worker.js'}).encode()
inner=(f'--{b}\r\nContent-Disposition: form-data; name="metadata"\r\n\r\n').encode()+meta+b'\r\n'
inner+=part('_worker.js','_worker.js','application/javascript+module',js.encode())
for n,d in mods: inner+=part(n,n,'application/octet-stream',d)
inner+=f'--{b}--\r\n'.encode()
bundle_ct=f'multipart/form-data; boundary={b}'
print('bundle MB',round(len(inner)/1e6,2),'files',len(files))
r=requests.post(f'https://api.cloudflare.com/client/v4/accounts/{A}/pages/projects/{P}/deployments',
  files={'manifest':(None,'{}'),'branch':(None,'main'),'_worker.bundle':('_worker.bundle',inner,bundle_ct)},
  headers={'Authorization':'Bearer proxy-injected'},timeout=300)
d=r.json(); print(r.status_code,d.get('success'),d.get('errors'))
res=d.get('result') or {}; print(res.get('id'),res.get('url'))
