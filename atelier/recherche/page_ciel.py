# La page « Le ciel des recherches » : le ciel du jeu, sorti tel quel de index.html
import sys, re, json
s=open(sys.argv[1],encoding='utf-8').read()
def entre(a,b,i0=0):
    i=s.index(a,i0); return s[i:s.index(b,i)]
L=s.index("const Labo = {")
D=entre("  D(){ return this._D","  etat(){ const g = Budget.etat(); if(!g.labo)",L)
E0=s.index("  ecran(){\n",L); E1=s.index("lire};\n  }\n};",E0)+len("lire};\n  }\n"); EC=s[E0:E1]
i=s.index("e.id = 'labo'"); j=s.rindex("st.textContent = ",0,i)+len("st.textContent = "); css=json.JSONDecoder().raw_decode(s[j:])[0]
k=s.index("e.innerHTML = ",i)+len("e.innerHTML = "); html=json.JSONDecoder().raw_decode(s[k:])[0]
ix=json.load(open('/home/claude/v217/index.json')); R=-(-len(ix)//13)
page=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>Le ciel des recherches</title>
<meta name="claude:search" content="L'arbre de recherche du jeu de ville New Era, tel qu'il est dans le jeu : huit branches, un dessin par recherche, avec effets, prix et durée. On se déplace au doigt, on zoome, on touche une recherche pour lire sa fiche.">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&display=swap">
<style>:root{{color-scheme:dark}}html,body{{margin:0;height:100%;overflow:hidden;background:#0F2B27;-webkit-tap-highlight-color:transparent}}i.ds{{display:inline-block;flex:none;background-image:url(planche.webp);background-repeat:no-repeat}}
{css}
#labo #lb-ret{{display:none}}</style></head><body><div id="labo" class="show">{html}</div>
<script>{{
const Dessin={{IX:{json.dumps(ix,separators=(',',':'))},PL:new Image(),ic(k,z){{const n=this.IX[k];if(n==null)return'';const v=parseFloat(z),f=x=>x*v+'px';return `<i class="ds" style="width:${{f(1)}};height:${{f(1)}};background-size:${{f(13)}} ${{f({R})}};background-position:${{f(-(n%13))}} ${{f(-Math.floor(n/13))}}"></i>`}}}};Dessin.PL.src='planche.webp';
const Admin={{on:false}},SaveSystem={{saveCurrent(){{}}}},etatL={{fait:[],vus:[],cours:null}};
const Labo={{_D:null,
{D}
  etat(){{return etatL}},ouvert(){{return true}},fait(i){{return etatL.fait.includes(i)}},prix(o){{return o.p*1000}},avance(){{return 0}},quand(){{return ''}},annuler(){{}},fermer(){{}},
  // ici, pour regarder : la recherche est trouvée tout de suite
  lancer(id){{etatL.fait.push(id);setTimeout(()=>document.dispatchEvent(new Event('visibilitychange')),0);return true}},
{EC}}};
const C=Labo.ecran();C.ouvrir();
}}</script></body></html>
'''
open(sys.argv[2],'w',encoding='utf-8').write(page); print(len(page))
