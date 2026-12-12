import os,sys,json,urllib.request
k=os.environ['ANTHROPIC_API_KEY'].strip()
prompt=open(sys.argv[1]).read()
body={"model":"claude-fable-5-2","max_tokens":16000,"messages":[{"role":"user","content":prompt}]}
req=urllib.request.Request('https://api.anthropic.com/v1/messages',data=json.dumps(body).encode(),
  headers={'x-api-key':k,'anthropic-version':'2023-06-01','content-type':'application/json'})
try:
    r=json.load(urllib.request.urlopen(req,timeout=900))
except urllib.error.HTTPError as e:
    print('HTTP',e.code,e.read().decode()[:500]); sys.exit(1)
print(''.join(b.get('text','') for b in r['content'] if b['type']=='text'))
print(f"\n<!-- model={r['model']} stop={r['stop_reason']} usage={r['usage']} -->",file=sys.stderr)
