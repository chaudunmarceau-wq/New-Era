# transforme le prototype (atelier/recherche/index.html) en module du jeu : données + écran
import re
src = open('/home/claude/arbre/index.html', encoding='utf-8').read()
a = src.index("<script>{\n") + len("<script>{\n"); b = src.index("}</script></body>")
js = src[a:b]
def rep(x, y, n=1):
    global js
    assert js.count(x) == n, (js.count(x), x[:120]); js = js.replace(x, y)
# ---------------------------------------------------------------- les effets, tels que le jeu les applique
rep("['Consommation −10 %'],80,2,['res']", "['Consommation −10 %','Bonheur +2 %'],80,2,['res']")
rep("['Électricité −3 %','Bonheur +1 %'],200,3,['int'],r)", "['Renouvelable +5 %','Électricité −3 %','Bonheur +1 %'],200,3,['int'],r)")
rep("['4 constructions offertes','Électricité −7 %','Bonheur −3 %']", "['4 constructions offertes','Renouvelable +15 %','Électricité −7 %','Bonheur −3 %']")
rep("['Production +50 %'],400", "['Renouvelable +10 %','Électricité −3 %'],400"); rep("['Production ×2'],600", "['Renouvelable +15 %','Électricité −5 %'],600")
rep("['Électricité −10 %'],700,4,[]", "['Renouvelable +15 %','Électricité −10 %'],700,4,[]"); rep("['Électricité −15 %','Bonheur +5 %'],1000", "['Renouvelable +40 %','Électricité −15 %','Bonheur +5 %'],1000")
rep("['Électricité −10 %','Production ×2']", "['Électricité −10 %','Bonheur +1 %']")
rep("'Construction −5 %'", "'Agrandir la ville −5 %'"); rep("'Construction −10 %'", "'Agrandir la ville −10 %'", 2)
rep("'Débloque 3 et 4 étages'", "'Nouveau : immeubles de 3 et 4 étages'"); rep("'Débloque 5 et 6 étages','Nouvelles maisons modernes'", "'Nouveau : immeubles de 5 et 6 étages','Nouveau : maisons à toit plat'")
rep("'Débloque les tours'", "'Construit : 2 tours'"); rep("'Débloque les gratte-ciel'", "'Construit : 2 gratte-ciel'"); rep("'Débloque les maisons en bois'", "'Nouveau : maisons en bois'")
rep("'Débloque les tours forêts'", "'Habitants +5 %'"); rep("'Débloque les colombages'", "'Nouveau : maisons à colombages'"); rep("'Débloque les immeubles en pierre'", "'Construit : 2 immeubles en pierre'"); rep("'Débloque les palais habités'", "'Construit : 2 palais habités'")
rep("['Débloque les bus','Air +3 %']", "['Air +3 %','Bonheur +1 %']"); rep("['Débloque le tram','Air +5 %']", "['Air +5 %','Bonheur +3 %']"); rep("['Débloque le métro','Bonheur +4 %']", "['Bonheur +5 %','Air +2 %']")
rep("'Débloque l\\'hôpital'", "'Construit : un hôpital'"); rep("'Débloque le théâtre'", "'Construit : un théâtre'"); rep("'Débloque la caserne'", "'Construit : une caserne'")
js = re.sub(r"'Recherches (\d+) % plus rapides'", r"'Prix des recherches −\1 %'", js)
rep("['Crues : dégâts −30 %']],['🧽'", "['Bonheur +3 %']],['🧽'"); rep("['Crues : dégâts −20 %','Bonheur +2 %']", "['Air +2 %','Bonheur +3 %']"); rep("['Crues : dégâts −30 %']", "['Bonheur +5 %']"); rep("'Débloque le quartier flottant'", "'Habitants +3 %'")
rep("['Débloque les fermes verticales','Impôts +4 %']", "['Impôts +4 %','Bonheur +1 %']")
rep("'Jamais à plus de cinq minutes à pied.',['Bonheur +4 %']", "'Jamais à plus de cinq minutes à pied.',['Construit : un parc','Bonheur +4 %']")
rep("'Déchets triés +5 %'", "'Tri +5 %'"); rep("'Déchets triés +10 %'", "'Tri +10 %'"); rep("'Centres : quantité +25 %'", "'Centres de déchets +25 %'"); rep("'Enfouissement 0 %'", "'Plus rien n\\'est enfoui'", 2)
rep("viennent regarder", "viennent regarder", 0) if False else None
rep("vient regarder les étoiles.',['Bonheur +2 %']", "vient regarder les étoiles.',['Construit : un observatoire','Bonheur +2 %']"); rep("mais quel spectacle.',['Bonheur +2 %']", "mais quel spectacle.',['Construit : une base de lancement','Bonheur +2 %']")
assert 'Débloque' not in js and 'Production' not in js and 'Crues' not in js, re.findall(r"'(?:Débloque|Production|Crues)[^']*'", js)
# (Marceau, 25/12 11 h 55) canaliser la rivière : dans le tronc commun, pour bâtir au-delà
i, j = js.index("['⛲','goutte','Fontaines à boire'"), js.index("['Eau −5 %']]],", js.index("'Pluie récupérée'")) + len("['Eau −5 %']]],")
js = js[:i] + "['🌧️','nuage','Pluie récupérée','Des cuves sous les toits, pour arroser et laver.',['Eau −5 %']],['🌉','pont','Rivière canalisée','Des quais en pierre et des ponts. La ville peut enfin passer sur l\\'autre rive.',['La ville s\\'étend de l\\'autre côté','Construit : des ponts'],300,3]]," + js[j:]
# hors énergie, il y a beaucoup de bulles à bonheur : on compte à peu près la moitié
i, j = js.index("const DATA={"), js.index("Object.entries(DATA)")
js = js[:i] + re.sub(r"'Bonheur \+(\d+) %'", lambda m: "'Bonheur +%d %%'" % ((int(m.group(1)) + 1) // 2), js[i:j]) + js[j:]
k = js.index("// ------------------------------------------------ la partie d'essai")
donnees, ecran = js[:k], js[k:]
h = donnees.index("const $=i=>"); fin = donnees.index("\n", h)
tete = donnees[h:fin]; donnees = donnees[:h] + "const R=Math.PI/180;" + donnees[fin:]
js = ecran
# ---------------------------------------------------------------- l'écran, branché sur la partie
rep("let S={fait:['res'],vus:[],cours:null,t:0};", "let S={fait:[],vus:[],cours:null,t:0},vivant=false;\nconst lire=()=>{const L=Labo.etat();S={fait:L.fait,vus:L.vus,cours:L.cours?L.cours.id:null,t:L.cours?Labo.avance()*V[L.cours.id].j:0}};")
rep("if(S.cours){S.t+=dt;const o=V[S.cours];if(S.t>=o.j){S.fait.push(o.id);S.cours=null;S.t=0;montrer()}if(!eclat)barre()}", "if(!vivant)return;if(now-dernier>1000){dernier=now;lire();if(!eclat)barre()}")
rep("let sel=null,avant=performance.now();", "let sel=null,avant=performance.now(),dernier=0;")
rep("document.addEventListener('visibilitychange',()=>{if(!document.hidden)setTimeout(montrer,400)});", "document.addEventListener('visibilitychange',()=>{if(!document.hidden&&vivant)setTimeout(montrer,400)});")
rep("S.vus.push(i);", "S.vus.push(i);SaveSystem.saveCurrent();"); rep("function montrer(){if(eclat||document.hidden)return;", "function montrer(){if(!vivant||eclat||document.hidden)return;")
rep("const eur=k=>k>=1000?(k/1000).toLocaleString('fr-FR')+' M€':k+' 000 €';", "const eur=n=>Math.round(n).toLocaleString('fr-FR')+' €';")
rep("$('es').textContent=o?`Encore ${Math.max(1,Math.ceil(o.j-S.t))} jour${Math.ceil(o.j-S.t)>1?'s':''}`:'Touche un médaillon qui brille';", "$('es').textContent=o?Labo.quand():Labo.ouvert()?'Touche un médaillon qui brille':'Il faut d\\'abord un centre de recherche';")
rep("'💶 '+eur(o.p)", "'💶 '+eur(Labo.prix(o))")
rep("b.disabled=e!=='pret'||!!S.cours;", "const an=e==='cours'&&Labo.etat().cours.du;b.disabled=!an&&(e!=='pret'||!!S.cours||!Labo.ouvert());b.className=an?'an':'';")
rep("e==='cours'?'En cours…'", "an?'Annuler (rien n\\'est encore payé)':e==='cours'?'En cours…'")
rep(":S.cours?'Une seule recherche à la fois':", ":!Labo.ouvert()?'Il faut un centre de recherche':S.cours?'Une seule recherche à la fois':")
rep("$('go').onclick=()=>{if(!sel||!pret(sel)||S.cours)return;S.cours=sel.id;S.t=0;barre();fiche(null)};", "$('go').onclick=()=>{if(!sel)return;if(S.cours===sel.id){Labo.annuler();lire();barre();fiche(null);return}if(!pret(sel)||S.cours)return;if(Labo.lancer(sel.id)){lire();barre();fiche(null)}};")
i = js.index("$('nuit').onclick="); j = js.index("\n", i); js = js[:i] + "$('ret').onclick=()=>Labo.fermer();" + js[j:]
rep("addEventListener('keydown',e=>{if(e.key==='Escape')fiche(null)});addEventListener('resize',taille);", "addEventListener('resize',()=>{if(vivant)taille()});")
i = js.index("function debut(d){"); js = js[:i] + "return{ouvrir(){vivant=true;lire();eclat=null;taille();fiche(null);cam.x=but.x=0;cam.y=but.y=-640;cam.z=but.z=zoom0();avant=performance.now();barre();requestAnimationFrame(image);setTimeout(montrer,700)},fermer(){vivant=false},peut:o=>pret(o),lire};"
js = re.sub(r"W=innerWidth;H=innerHeight;", "W=cv.clientWidth||innerWidth;H=cv.clientHeight||innerHeight;", js)
js = js.replace("e.clientX", "px(e)").replace("e.clientY", "py(e)")
js = js.replace("const doigts=new Map()", "const px=e=>e.clientX-cv.getBoundingClientRect().left,py=e=>e.clientY-cv.getBoundingClientRect().top;const doigts=new Map()")
tete = tete.replace("document.getElementById(i)", "document.getElementById('lb-'+i)")
ecran = tete + "\n" + js
# ---------------------------------------------------------------- habillage
css = "\n".join(re.findall(r"<style>(.*?)</style>", src, re.S)[1:])
css = "#labo{position:absolute;inset:0;z-index:90;display:none;background:#0F2B27;color:#FBF1DC;font:800 15px/1.35 Nunito,system-ui,sans-serif;-webkit-user-select:none;user-select:none;overflow:hidden;--ink:#4A2F1D;--cr:#FBF1DC;--cr2:#F1E1C0}\n#labo.show{display:block}\n#labo canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none;display:block}\n#labo *{box-sizing:border-box;min-width:0}\n#labo button{font:900 15px Nunito,system-ui,sans-serif;cursor:pointer;touch-action:manipulation}\n#labo .pap{background:linear-gradient(#FFF9EA,var(--cr2));color:var(--ink);border:2px solid #C9AE7C;border-radius:18px;box-shadow:0 4px 0 #B0925E,0 12px 26px rgba(4,20,18,.45)}\n" + css
css = css.replace("position:fixed", "position:absolute")
css = re.sub(r"(?m)^#demo.*\n|^@media \(max-width:480px\)\{#demo.*\n|^#fiche\.on~#demo.*\n", "", css)
css = re.sub(r"(?<![\w-])#(haut|enc|jauge|outils|fiche|ou|eff|prix|av|go|x)(?![\w-])", r"#labo #lb-\1", css)
css += "\n#labo #lb-ret{height:46px;border-radius:23px;border:2px solid #C9AE7C;background:linear-gradient(#FFF9EA,#F1E1C0);color:#4A2F1D;padding:0 16px;box-shadow:0 3px 0 #B0925E,0 6px 14px rgba(0,0,0,.35)}\n#labo #lb-go.an{background:linear-gradient(#EC8A66,#CE5F3E);border-color:#9C4228;box-shadow:0 4px 0 #87381F}"
html = ('<canvas id="lb-ciel" aria-label="Arbre des recherches"></canvas><div id="lb-haut"><button id="lb-ret">‹ Retour</button><div id="lb-enc" class="pap"><b id="lb-et"></b><small id="lb-es"></small><div id="lb-jauge"><i id="lb-ej"></i></div></div>'
        '<div id="lb-outils"><button id="lb-plus" aria-label="Zoomer">+</button><button id="lb-moins" aria-label="Dézoomer">−</button><button id="lb-tout" aria-label="Voir tout le ciel">⤢</button></div></div>'
        '<div id="lb-fiche" class="pap"><button id="lb-x" aria-label="Fermer">✕</button><div id="lb-ou"></div><h1 id="lb-nom"></h1><p id="lb-txt"></p><div id="lb-eff"></div><div id="lb-prix"></div><p id="lb-av"></p><button id="lb-go"></button></div>')
import json
MODULE = """
// ===================================================== Le ciel des recherches (v196) ==
// Au centre de recherche, la ville paie des recherches : de l'argent (à minuit) et des jours. Une seule à la fois,
// toutes branches confondues ; un chemin choisi ferme les autres pour toujours. Ce que dit chaque bulle
// (« Bonheur +3 % »…) est lu tel quel et appliqué par le budget : l'écran et le jeu ne peuvent pas se contredire.
const Labo = {
  _D: null, _E: null,
  D(){ return this._D || (this._D = (() => {
@@DONNEES@@
return { F, B, N, V, CH, CT, SP, pol, R };
  })()); },
  etat(){ const g = Budget.etat(); if(!g.labo) g.labo = { fait: [], vus: [], cours: null }; return g.labo; },
  ouvert(){ return Mesures.prise('centre_recherche'); },
  fait(id){ const g = game && game.gestion; return !!(g && g.labo && g.labo.fait.indexOf(id) >= 0); },
  // un nombre qui change dès qu'une recherche aboutit (pour les calculs gardés en mémoire)
  v(){ const g = game && game.gestion; return g && g.labo ? g.labo.fait.length : 0; },
  sommes(){
    const g = game && game.gestion, L = g && g.labo;
    if(!L || !L.fait.length) return {};
    if(this._s && this._s.de === L.fait && this._s.n === L.fait.length) return this._s.v;
    const v = {}, V = this.D().V;
    L.fait.forEach(id => { const o = V[id]; if(!o) return; o.e.forEach(t => { const m = /^(.+?) ([+−])(\\d+) %$/.exec(t); if(!m) { v[t] = 1; return; }
      const x = (m[2] === '−' ? -1 : 1) * m[3]; v[m[1]] = (v[m[1]] || 0) + x;
      // (une centrale à combustion salit vraiment l'air : ses effets comptent en points de pollution)
      if(m[1] === 'Air'){ if(o.ch === 'fos') v.fumees = (v.fumees || 0) - x * 2; else v.pur = (v.pur || 0) + x; } }); });
    this._s = { de: L.fait, n: L.fait.length, v };
    return v;
  },
  b(k){ return this.sommes()[k] || 0; },
  // un coût ou un volume, corrigé par les recherches (jamais moins que « bas »)
  k(nom, bas){ return Math.max(bas == null ? 0.2 : bas, 1 + this.b(nom) / 100); },
  prix(o){ return Math.round(o.p * this.k('Prix des recherches', 0.5)) * 1000; },
  lancer(id){
    const o = this.D().V[id], L = this.etat();
    if(!o || L.cours || !this.ouvert()) return false;
    const c = this.prix(o);
    if(!Budget.peutFinancer(c + Mesures.du())){ if(typeof Son !== 'undefined') Son.joue('refus'); UI.toast(Budget.pourquoiPas(c + Mesures.du())); return false; }
    const M1 = Jour.minuitApres(Date.now());
    L.cours = { id, du: c, debut: M1, fin: M1 + o.j * JOUR_MS };
    if(typeof Son !== 'undefined') Son.joue('pose');
    UI.toast(`${o.i} ${o.n} : ${fmtMoneyShort(c)} payés à minuit, puis ${o.j} jour${o.j > 1 ? 's' : ''} de recherche. Tu peux encore annuler aujourd'hui.`);
    SaveSystem.saveCurrent(); UI.refreshHud();
    return true;
  },
  annuler(){
    const L = this.etat(); if(!L.cours || !L.cours.du) return;
    L.cours = null; UI.toast("🔬 Recherche annulée, rien n'est payé."); if(typeof Son !== 'undefined') Son.joue('clic');
    SaveSystem.saveCurrent(); UI.refreshHud();
  },
  avance(){ const c = this.etat().cours; return c ? Math.max(0, Math.min(1, (Date.now() - c.debut) / (c.fin - c.debut))) : 0; },
  quand(){ const c = this.etat().cours; if(!c) return ''; if(c.du) return `Commence demain (${fmtMoneyShort(c.du)} payés à minuit)`;
    const n = Math.max(1, Math.ceil((c.fin - Date.now()) / JOUR_MS)); return n === 1 ? 'Terminée demain matin' : `Encore ${n} jours`; },
  // la nuit : on paie, et ce qui est trouvé s'applique
  nuit(M, payer){
    const L = this.etat(), c = L.cours, out = []; if(!c) return out;
    const o = this.D().V[c.id]; if(!o){ L.cours = null; return out; }
    if(c.du){ const du = c.du;
      if(payer(du)){ delete c.du; out.push(['🔬 ' + o.n, `${fmtMoneyShort(du)} payés · la recherche commence`]); }
      else { L.cours = null; out.push(['🔬 ' + o.n, 'recherche abandonnée : la caisse ne suffit plus']); }
      return out; }
    if(c.fin <= M + 60000){ L.fait.push(c.id); L.cours = null; out.push(['🔬 ' + o.n, 'trouvé ! ' + o.e.join(' · ')]);
      if(this.HABITS[c.id]) this.habiller(c.id); Housing.invalidate(); if(typeof Fond !== 'undefined' && Fond.vider) Fond.vider(); }
    return out;
  },
  // --- ce qu'on voit dans la ville ---
  BAT: { nat: [['solar', 2], ['eolienne', 1], ['centrale_geothermie', 2], ['rch_barrage', 2, 'eau']], nuc: [['centrale_nucleaire', 3, 'eau']], cmb: [['rch_combustion', 3]],
         san1: [['hopital', 4, 'ville']], sec2: [['caserne', 2, 'ville']], cul1: [['loisir_theatre', 2, 'ville']], jar1: [['loisir_parc', 2, 'ville']],
         ast1: [['rch_observatoire', 2]], exp1: [['rch_fusee', 3]], mod3: [['tour_carree', 2, 'ville'], ['tour_carree', 2, 'ville']], mod4: [['tour_ronde', 2, 'ville'], ['tour_ronde', 2, 'ville']],
         anc3: [['fr_haussmann', 2, 'ville'], ['fr_haussmann', 2, 'ville']], anc4: [['fr_haussmann', 2, 'ville'], ['fr_haussmann', 2, 'ville']] },
  // le style choisi change d'abord une partie des maisons du bourg (même nombre d'habitants)
  HABITS: { mod1: ['fr_bourg', 'fr_plate', 0.45], veg1: ['house', 'fr_chalet', 0.4], anc1: ['fr_etage', 'fr_colombage', 0.45] },
  hasard(b, n){ const x = Math.sin((b.id || 1) * 12.9898 + n * 78.233) * 43758.5453; return x - Math.floor(x); },
  habiller(id){ const [de, vers, part] = this.HABITS[id]; game.buildings.forEach(b => { if(b.type === de && !b.maMaison && this.hasard(b, 3) < part) b.type = vers; }); },
  // les maisons des prochains quartiers
  maison(t, rng){
    if(!this.v()) return t;
    if(/^immeuble/.test(t)){
      if(this.fait('mod1') && rng() < 0.5) return rng() < 0.5 ? 'immeuble_5' : 'immeuble_6';
      if(this.fait('con2') && rng() < 0.5) return rng() < 0.5 ? 'immeuble_3' : 'immeuble_4';
      return t; }
    const n = this.fait('mod1') ? 'fr_plate' : this.fait('veg1') ? 'fr_chalet' : this.fait('anc1') ? 'fr_colombage' : null;
    return n && rng() < 0.55 ? n : t;
  },
  // au bord de l'eau : la case libre la plus proche de la rivière, loin des maisons si possible
  auBordEau(type, n){
    const c = Services.centre(), H = Lampes.maisons(); let best = null, bs = 1e9;
    for(let du = -44; du <= 44; du++) for(let dv = -44; dv <= 44; dv++){
      const u0 = Math.round(c.u) + du, v0 = Math.round(c.v) + dv, uc = u0 + (n - 1) / 2, vc = v0 + (n - 1) / 2;
      if(u0 < 2 || v0 < 2 || u0 + n > CONFIG.mapSize - 2 || v0 + n > CONFIG.mapSize - 2) continue;
      const e = World.distToRiver(world.river, uc, vc) - riverHalf() - n / 2; if(e < 0.6 || e > 9) continue;
      const cases = []; for(let i = 0; i < n; i++) for(let j = 0; j < n; j++) cases.push([u0 + i, v0 + j]);
      if(!cases.every(([u, v]) => caseNue(u, v) && (this.fait('eau2') || Zone.recul(u, v) > 0))) continue;
      const g = H.filter(h => Math.hypot(h.u - uc, h.v - vc) < 4).length, sc = e * 6 + g * 3 + Math.hypot(uc - c.u, vc - c.v) * 0.35;
      if(sc < bs){ bs = sc; best = { u: uc, v: vc, cases }; }
    }
    if(!best) return null;
    this.libere(best.cases);
    const b = { id: game.nextId++, type, u: best.u, v: best.v, constructionEnd: null, service: 'labo', r: best.u - c.u < best.v - c.v ? 1 : 0 };
    game.buildings.push(b); Housing.invalidate(); return b;
  },
  libere(cases){
    cases.forEach(([u, v]) => { if(World.hasTrees(u, v)){ World.clearCell(u, v); (game.cleared = game.cleared || []).push(u + ',' + v); } World.clearDecor(u, v); });
    if(Array.isArray(game.terrains)){ const own = new Set(game.terrains); cases.forEach(([u, v]) => own.add(Terrain.lotDe(u, v))); game.terrains = [...own]; Terrain._t = null;
      if(Array.isArray(game.champs)) game.champs = game.champs.filter(x => !own.has(String(x).split('|')[0])); Champs._m = null; }
  },
  // à chaque chargement et chaque nuit : les bâtiments des recherches sont là, les toits ont leurs panneaux
  poser(){
    if(!this.v()) return false;
    const S = game.services, x = () => ({ service: 'labo' }); let fait = false;
    Object.entries(this.BAT).forEach(([id, L]) => { if(!this.fait(id)) return;
      L.forEach(([t, n, ou], i) => { const k = 'labo_' + id + i; if(S[k]) return;
        const p = ou === 'eau' ? this.auBordEau(t, n) || Services.poserCalme(t, n, 'labo', x()) : ou === 'ville' ? Services.poser(t, n, 3, 26, x()) || Services.poserCalme(t, n, 'labo', x()) : Services.poserCalme(t, n, 'labo', x());
        if(p){ S[k] = 1; fait = true; } }); });
    const part = this.fait('so1') ? 0.85 : this.fait('tre') ? 0.18 : 0;
    if(part) game.buildings.forEach(b => { if(!b.solar && defOf(b).kind === 'house' && this.hasard(b, 9) < part){ b.solar = true; fait = true; } });
    return fait;
  },
  // la rivière canalisée : une case de rue au-dessus de l'eau est un pont
  canal(){ return this.fait('eau2'); },
  pont(u, v){ return !!world && World.distToRiver(world.river, u, v) < world.river.halfWidth * 1.3 + 0.7; },
  // les lignes enterrées : plus un poteau, plus un pylône
  cache(b){ return (b.type === 'poteau' || b.type === 'pylone') && this.fait('lig'); },
  // --- l'écran ---
  visible: false,
  ouvrir(){
    if(!game) return;
    let e = document.getElementById('labo');
    if(!e){
      const st = document.createElement('style'); st.textContent = @@CSS@@; document.head.appendChild(st);
      e = document.createElement('div'); e.id = 'labo'; e.innerHTML = @@HTML@@;
      (document.getElementById('screen-game') || document.body).appendChild(e);
      ['pointerdown', 'pointermove', 'pointerup', 'touchstart', 'touchmove', 'wheel', 'click'].forEach(t => e.addEventListener(t, ev => ev.stopPropagation(), { passive: true }));
    }
    e.classList.add('show'); this.visible = true;
    if(!this._E) this._E = this.ecran();
    this._E.ouvrir(); if(typeof Son !== 'undefined') Son.joue('clic');
  },
  fermer(){ const e = document.getElementById('labo'); if(e) e.classList.remove('show'); this.visible = false; if(this._E) this._E.fermer(); if(typeof Son !== 'undefined') Son.joue('clic'); if(Mesures.ouvert()) Mesures.rendre(); },
  // la carte dans « Écoles et recherche »
  carte(){
    const L = this.etat(), o = L.cours && this.D().V[L.cours.id], n = L.fait.length, neuf = L.fait.some(i => L.vus.indexOf(i) < 0);
    const txt = !this.ouvert() ? "Il faut un centre de recherche."
      : o ? `En cours : ${o.i} ${o.n}. ${this.quand()}.` : neuf ? "Une recherche vient d'aboutir !" : "Choisis une recherche.";
    return `<div class="carte" style="grid-column:1/-1;background:linear-gradient(110deg,#123430,#1E5344);color:#F6EFDC"><div class="t" style="color:#FBF1DC!important">🔭 Le ciel des recherches${n ? ` <small style="opacity:.8">· ${n} trouvée${n > 1 ? 's' : ''}</small>` : ''}</div><div class="d" style="color:#D8E8DA">${txt}</div><div class="go" data-ciel="1" style="margin-top:4px">${neuf ? '✨ Voir ce qui est trouvé' : 'Ouvrir le ciel'}</div></div>`;
  },
  ecran(){
const { F, B, N, V, CH, CT, SP, pol } = this.D();
@@ECRAN@@
  }
};
CONFIG.buildings.rch_barrage = { fp:2, name:'Barrage', kind:'civic', cost:0, area:900, upkeep:0, buildTimeMs:0, radius:0.48, color:'#B9C0C6', height:26 };
CONFIG.buildings.rch_combustion = { fp:3, name:'Centrale à combustion', kind:'civic', cost:0, area:2000, upkeep:0, buildTimeMs:0, radius:0.48, color:'#A8553F', height:80 };
CONFIG.buildings.rch_observatoire = { fp:2, name:'Observatoire', kind:'civic', cost:0, area:500, upkeep:0, buildTimeMs:0, radius:0.48, color:'#F6EBD4', height:44 };
CONFIG.buildings.rch_fusee = { fp:3, name:'Base de lancement', kind:'civic', cost:0, area:1500, upkeep:0, buildTimeMs:0, radius:0.48, color:'#EEF0F2', height:80 };
"""
MODULE = MODULE.replace("@@DONNEES@@", donnees).replace("@@ECRAN@@", ecran).replace("@@CSS@@", json.dumps(css, ensure_ascii=False)).replace("@@HTML@@", json.dumps(html, ensure_ascii=False))
