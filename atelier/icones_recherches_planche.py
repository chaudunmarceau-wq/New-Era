import asyncio, json, math, sys, re
sys.path.insert(0,'/home/claude/v217')
import icones as Q
from playwright.async_api import async_playwright
ids=[x.split('|')[0] for x in open('/home/claude/v217/noeuds.txt').read().split('\n') if '|' in x]
print('manquent',[i for i in ids if i not in Q.I],'en trop',[k for k in Q.I if k not in ids and k[0]!='_' and k[1]!='_'])
K=[k for k in ids if k in Q.I]+[k for k in Q.I if k[0]=='_' or k[1]=='_']
C=13; Z=160
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); R=math.ceil(len(K)/C)
    pg=await b.new_page(viewport={'width':C*Z,'height':R*Z})
    H=lambda bg,lab:'<style>*{margin:0}body{'+bg+'width:%dpx}div{float:left;width:%dpx;height:%dpx;position:relative}b{position:absolute;left:4px;top:0;font:bold 20px sans-serif}</style>'%(C*Z,Z,Z)+''.join('<div>'+Q.svg(k)+(f'<b>{k}</b>' if lab else '')+'</div>' for k in K)
    await pg.set_content(H('background:#F3E4C4;',1)); await pg.screenshot(path='/tmp/ic.png')
    await pg.set_content(H('',0)); await pg.screenshot(path='/home/claude/v217/planche.png',omit_background=True); await b.close()
  json.dump({k:i for i,k in enumerate(K)},open('/home/claude/v217/index.json','w')); print(len(K),R)
asyncio.run(main())
