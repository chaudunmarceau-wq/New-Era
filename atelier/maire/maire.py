# Le maire adjoint, en buste : illustration vectorielle en couches (corps, tête, yeux fermés, bouche ouverte)
import sys, asyncio
W, H = 640, 700
DEFS = '''
<defs>
<linearGradient id="peau" x1="0.15" y1="0" x2="0.9" y2="1"><stop offset="0" stop-color="#FFDDBD"/><stop offset=".5" stop-color="#F6C39C"/><stop offset="1" stop-color="#DE9A72"/></linearGradient>
<linearGradient id="cou" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C27F5C"/><stop offset=".6" stop-color="#E0A27B"/><stop offset="1" stop-color="#E8AF88"/></linearGradient>
<linearGradient id="chev" x1="0.1" y1="0" x2="0.9" y2="1"><stop offset="0" stop-color="#8A5A38"/><stop offset=".45" stop-color="#64402A"/><stop offset="1" stop-color="#432A1E"/></linearGradient>
<linearGradient id="temp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7B6353" stop-opacity="0"/><stop offset=".55" stop-color="#9A8C81"/><stop offset="1" stop-color="#85756A"/></linearGradient>
<linearGradient id="barbe" x1="0.2" y1="0" x2="0.8" y2="1"><stop offset="0" stop-color="#8C6248"/><stop offset=".6" stop-color="#6A4531"/><stop offset="1" stop-color="#523426"/></linearGradient>
<linearGradient id="veste" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4C6FA8"/><stop offset=".45" stop-color="#33507F"/><stop offset="1" stop-color="#20345A"/></linearGradient>
<linearGradient id="revers" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5A7EB8"/><stop offset="1" stop-color="#2B4470"/></linearGradient>
<linearGradient id="chemise" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#DCE3EE"/></linearGradient>
<linearGradient id="crav" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6FB287"/><stop offset="1" stop-color="#2F7352"/></linearGradient>
<radialGradient id="iris" cx=".45" cy=".65" r=".6"><stop offset="0" stop-color="#9ACB8B"/><stop offset=".55" stop-color="#4E8F63"/><stop offset="1" stop-color="#234B38"/></radialGradient>
<radialGradient id="joue" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#EF7F66" stop-opacity=".55"/><stop offset="1" stop-color="#EF7F66" stop-opacity="0"/></radialGradient>
<filter id="f4" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
<filter id="f8" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="f2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.6"/></filter>
<clipPath id="cv"><path d="M320 238"/></clipPath>
</defs>'''
VISAGE = 'M222 214 C216 150 262 112 326 112 C392 112 432 152 428 216 C427 250 425 282 416 312 C404 352 372 388 330 390 C288 390 252 352 238 312 C228 282 224 250 222 214 Z'
CORPS = '''
<!-- veste -->
<path id="V" d="M60 720 C58 610 74 536 120 500 C166 470 224 456 262 428 L300 400 L364 400 L398 426 C440 456 498 468 540 500 C586 538 600 612 600 720 Z" fill="url(#veste)"/>
<clipPath id="cj"><path d="M60 720 C58 610 74 536 120 500 C166 470 224 456 262 428 L300 400 L364 400 L398 426 C440 456 498 468 540 500 C586 538 600 612 600 720 Z"/></clipPath>
<g clip-path="url(#cj)">
<path d="M60 720 C58 610 74 536 120 500 C150 482 190 470 220 456 C150 500 118 560 112 720 Z" fill="#7FA3D8" opacity=".38" filter="url(#f8)"/>
<path d="M600 720 C600 612 586 538 540 500 C520 488 500 480 480 474 C530 530 540 620 536 720 Z" fill="#101E3C" opacity=".5" filter="url(#f8)"/>
<path d="M168 720 C160 660 162 612 172 572" stroke="#182A4C" stroke-width="7" fill="none" opacity=".6" stroke-linecap="round"/>
<path d="M500 720 C506 660 504 612 492 572" stroke="#14233F" stroke-width="7" fill="none" opacity=".65" stroke-linecap="round"/>
</g>
<!-- cou -->
<path d="M272 330 L268 430 C290 470 366 470 390 430 L384 330 Z" fill="url(#cou)"/>
<path d="M270 372 C300 414 360 412 388 366 L390 402 C360 436 300 436 270 404 Z" fill="#A9654A" opacity=".55" filter="url(#f4)"/>
<!-- chemise -->
<path d="M264 424 C280 470 306 520 332 720 L344 720 C356 560 380 480 396 422 C372 456 300 462 264 424 Z" fill="url(#chemise)"/>
<path d="M262 420 L268 560 L300 720 L364 720 L394 560 L398 420 L332 470 Z" fill="url(#chemise)"/>
<!-- cravate -->
<path d="M312 474 L352 474 L362 500 L346 520 L372 720 L292 720 L320 520 L302 500 Z" fill="url(#crav)"/>
<path d="M302 500 L332 508 L362 500 L346 520 L320 520 Z" fill="#235B40" opacity=".55"/>
<path d="M322 528 L300 720 L314 720 L332 530 Z" fill="#A6DDB6" opacity=".35"/>
<g stroke="#D9F0DC" stroke-width="5" opacity=".5"><path d="M314 566 L352 548"/><path d="M308 606 L357 584"/><path d="M302 648 L362 622"/><path d="M296 690 L367 662"/></g>
<!-- col -->
<path d="M262 422 C258 414 260 404 268 398 C282 430 306 452 332 470 L300 506 C282 484 268 454 262 422 Z" fill="#FFFFFF"/>
<path d="M400 420 C404 412 402 402 392 396 C380 430 358 452 332 470 L362 506 C382 482 394 454 400 420 Z" fill="#EDF1F8"/>
<path d="M300 506 L332 470 L362 506" stroke="#B9C5D8" stroke-width="3" fill="none" stroke-linejoin="round"/>
<!-- revers -->
<path d="M264 410 C214 446 200 470 196 492 L230 520 L212 542 C232 610 262 670 290 720 L306 720 C296 640 282 560 262 500 C256 474 256 440 264 410 Z" fill="url(#revers)"/>
<path d="M397 408 C446 444 462 468 466 490 L434 518 L452 540 C434 610 404 670 372 720 L356 720 C368 640 382 560 400 500 C407 474 406 438 397 408 Z" fill="#2E4877"/>
<path d="M196 492 L230 520 L212 542 C232 610 262 670 290 720" stroke="#162747" stroke-width="4" fill="none" opacity=".55" stroke-linejoin="round"/>
<path d="M466 490 L434 518 L452 540 C434 610 404 670 372 720" stroke="#0F1C38" stroke-width="4" fill="none" opacity=".6" stroke-linejoin="round"/>
<path d="M258 424 C254 448 254 474 262 500 C282 560 296 640 306 720" stroke="#9FBCE6" stroke-width="3" fill="none" opacity=".55"/>
<!-- echarpe tricolore -->
<g clip-path="url(#cj2)">
<path d="M30 382 L150 474 C250 552 400 640 520 748" stroke="#0C1730" stroke-width="104" fill="none" opacity=".28" filter="url(#f8)"/>
<path d="M46 368 L166 460 C270 536 420 622 548 728" stroke="#2D58B4" stroke-width="32" fill="none"/>
<path d="M28 394 L148 486 C250 562 398 648 524 754" stroke="#FFFDF6" stroke-width="32" fill="none"/>
<path d="M10 420 L130 512 C230 588 378 674 502 780" stroke="#D8443B" stroke-width="32" fill="none"/>
<path d="M58 354 L178 446 C282 522 432 608 560 714" stroke="#8FB0EE" stroke-width="4" fill="none" opacity=".7"/>
<path d="M-2 436 L118 528 C218 604 366 690 490 796" stroke="#8E2420" stroke-width="5" fill="none" opacity=".6"/>
<path d="M262 534 C240 556 222 576 204 596" stroke="#0C1730" stroke-width="10" opacity=".14" filter="url(#f4)"/>
<path d="M396 612 C374 634 358 656 344 676" stroke="#0C1730" stroke-width="12" opacity=".16" filter="url(#f4)"/>
</g>
<clipPath id="cj2"><path d="M60 720 C58 610 74 536 120 500 C166 470 224 456 262 428 L300 400 L364 400 L398 426 C440 456 498 468 540 500 C586 538 600 612 600 720 Z"/></clipPath>
<!-- pochette -->
<path d="M452 588 L468 566 L482 584 L496 570 L502 592 Z" fill="#FFFDF6"/><path d="M448 590 L506 596" stroke="#101D3A" stroke-width="5" opacity=".7" stroke-linecap="round"/>
'''
def yeux(ferme=False):
    s = ''
    for cx, sg in ((283, -1), (375, 1)):
        cy = 236
        if ferme:
            s += f'<path d="M{cx-27} {cy-22} h54 v44 h-54 Z" fill="#F7C8A2"/>' if False else ''
            s += f'<ellipse cx="{cx}" cy="{cy}" rx="28" ry="20" fill="#F3BE97"/><ellipse cx="{cx}" cy="{cy-5}" rx="25" ry="13" fill="#F9CDA9"/>'
            s += f'<path d="M{cx-26} {cy+2} C{cx-14} {cy+15} {cx+14} {cy+15} {cx+26} {cy+2}" stroke="#3B2118" stroke-width="6" fill="none" stroke-linecap="round"/>'
        else:
            F = f'M{cx-26} {cy+4} C{cx-20} {cy-20} {cx+18} {cy-22} {cx+26} {cy+2} C{cx+18} {cy+17} {cx-18} {cy+18} {cx-26} {cy+4} Z'
            i = f'o{cx}'
            s += f'<clipPath id="{i}"><path d="{F}"/></clipPath><path d="{F}" fill="#FFFDF8"/>'
            s += f'<g clip-path="url(#{i})"><circle cx="{cx+3}" cy="{cy-1}" r="16.5" fill="url(#iris)"/><circle cx="{cx+3}" cy="{cy-1}" r="16.5" fill="none" stroke="#1C3A2B" stroke-width="2.6"/><circle cx="{cx+3}" cy="{cy-1}" r="7.6" fill="#14140F"/>'
            s += f'<path d="M{cx-30} {cy-26} h60 v15 C{cx+16} {cy-14} {cx-16} {cy-14} {cx-30} {cy-4} Z" fill="#6B4A44" opacity=".34"/></g>'
            s += f'<circle cx="{cx+9}" cy="{cy-8}" r="5" fill="#fff"/><circle cx="{cx-4}" cy="{cy+6}" r="2.6" fill="#fff" opacity=".8"/>'
            s += f'<path d="M{cx-27} {cy+4} C{cx-20} {cy-21} {cx+18} {cy-23} {cx+27} {cy+2}" stroke="#3B2118" stroke-width="5.4" fill="none" stroke-linecap="round"/>'
            s += f'<path d="M{cx-20} {cy+13} C{cx-10} {cy+18} {cx+10} {cy+18} {cx+20} {cy+12}" stroke="#B26E52" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".8"/>'
            s += f'<path d="M{cx-23} {cy-16} C{cx-12} {cy-29} {cx+12} {cy-30} {cx+23} {cy-18}" stroke="#BC7A5A" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".7"/>'
    return s
def bouche(ouverte=False):
    if ouverte:
        F = 'M292 322 C310 330 350 330 370 320 C368 352 350 366 331 366 C311 366 295 352 292 322 Z'
        return f'<clipPath id="bo"><path d="{F}"/></clipPath><path d="{F}" fill="#7A2A26"/><g clip-path="url(#bo)"><path d="M288 314 C310 330 352 330 374 312 L372 332 C350 341 312 341 290 334 Z" fill="#FFFDF6"/><ellipse cx="332" cy="366" rx="24" ry="13" fill="#DE6E62"/></g><path d="M287 320 C308 331 352 331 375 317" stroke="#5A2A20" stroke-width="4.4" fill="none" stroke-linecap="round"/>'
    F = 'M290 323 C310 332 352 332 372 320 C362 346 346 352 331 352 C315 352 300 346 290 323 Z'
    return f'<clipPath id="bf"><path d="{F}"/></clipPath><path d="{F}" fill="#8A322B"/><g clip-path="url(#bf)"><path d="M284 314 C310 330 352 330 378 312 L374 338 C350 346 312 346 290 340 Z" fill="#FFFDF6"/></g><path d="M284 320 C308 333 354 333 378 317" stroke="#5A2A20" stroke-width="4.4" fill="none" stroke-linecap="round"/><path d="M312 359 C324 364 340 364 350 358" stroke="#C8705A" stroke-width="4" fill="none" stroke-linecap="round" opacity=".8"/>'
TETE1 = f'''
<!-- oreilles -->
<path d="M226 232 C204 214 194 236 200 262 C205 286 222 298 234 288 Z" fill="#EDB18A"/><path d="M222 240 C210 236 206 250 212 266 C215 274 221 278 226 276" stroke="#C67F5E" stroke-width="4.5" fill="none" stroke-linecap="round"/>
<path d="M426 232 C446 214 456 236 450 262 C445 286 430 298 418 288 Z" fill="#DC976F"/><path d="M430 240 C441 236 445 250 439 266 C436 274 431 278 427 276" stroke="#B26B4C" stroke-width="4.5" fill="none" stroke-linecap="round"/>
<!-- visage -->
<path d="{VISAGE}" fill="url(#peau)"/>
<clipPath id="cv2"><path d="{VISAGE}"/></clipPath>
<g clip-path="url(#cv2)">
<path d="M436 120 C404 190 420 300 356 396 L450 400 Z" fill="#C97F5B" opacity=".42" filter="url(#f8)"/>
<path d="M214 196 C240 176 300 170 330 172 C370 172 410 178 436 200 L436 110 L210 110 Z" fill="#B8714E" opacity=".45" filter="url(#f8)"/>
<ellipse cx="258" cy="284" rx="32" ry="24" fill="url(#joue)"/><ellipse cx="398" cy="282" rx="30" ry="24" fill="url(#joue)"/>
<ellipse cx="256" cy="262" rx="18" ry="9" fill="#FFF0DC" opacity=".55" filter="url(#f4)"/>
<!-- barbe courte -->
<path d="M216 236 C228 262 234 290 248 306 C262 316 276 306 292 300 C310 294 322 298 331 302 C340 298 354 293 370 299 C386 305 398 314 408 304 C420 288 424 262 434 236 L446 420 L206 420 Z" fill="url(#barbe)"/>
<path d="M286 330 C300 318 362 318 376 328 C372 352 352 368 331 368 C310 368 292 352 286 330 Z" fill="#E9AD86" opacity=".0"/>
<path d="M216 236 C228 262 234 290 248 306 C262 316 276 306 292 300" stroke="#B98263" stroke-width="7" fill="none" opacity=".5" filter="url(#f4)"/>
<path d="M226 270 C228 330 268 380 320 392 L216 400 Z" fill="#B18A6E" opacity=".38" filter="url(#f8)"/>
<path d="M434 270 C424 340 384 384 340 396 L446 404 Z" fill="#35201A" opacity=".45" filter="url(#f8)"/>
<g stroke="#A47C62" stroke-width="2.6" stroke-linecap="round" opacity=".55" fill="none"><path d="M250 324 l5 13"/><path d="M262 342 l7 12"/><path d="M280 358 l7 10"/><path d="M302 372 l4 9"/><path d="M272 322 l5 11"/><path d="M240 300 l4 13"/></g>
<g stroke="#3F271D" stroke-width="2.6" stroke-linecap="round" opacity=".5" fill="none"><path d="M410 322 l-5 13"/><path d="M398 344 l-7 12"/><path d="M378 360 l-7 10"/><path d="M356 374 l-4 8"/><path d="M390 322 l-5 11"/><path d="M330 374 l0 9"/></g>

</g>
<!-- nez -->
<path d="M330 214 C326 242 316 262 311 274 C306 288 316 296 331 297 C347 296 357 288 352 274 C348 262 338 240 337 214 Z" fill="#F9CBA6" opacity=".75" filter="url(#f2)"/>
<path d="M345 250 C348 260 351 266 353 274 C357 287 348 295 334 297" stroke="#C67D5A" stroke-width="4" fill="none" stroke-linecap="round"/>
<path d="M310 280 C308 289 314 295 322 294" stroke="#C67D5A" stroke-width="4" fill="none" stroke-linecap="round"/>
<path d="M322 295 C328 291 336 291 342 295" stroke="#9C553B" stroke-width="4" fill="none" stroke-linecap="round"/>
<ellipse cx="329" cy="272" rx="8" ry="6" fill="#FFF1DF" opacity=".85" filter="url(#f2)"/>
'''
SOURCILS = '''
<path d="M246 204 C262 186 292 184 314 198 C316 203 313 207 308 206 C290 199 268 200 252 210 C247 212 243 209 246 204 Z" fill="#573624"/>
<path d="M412 202 C396 184 368 182 346 197 C343 202 346 206 351 205 C368 198 390 198 406 208 C411 210 415 207 412 202 Z" fill="#4A2D1F"/>
<path d="M242 252 l-9 5 M243 260 l-7 8" stroke="#C98763" stroke-width="2.6" stroke-linecap="round" opacity=".7"/>
<path d="M414 250 l8 5 M413 258 l6 8" stroke="#B26B4C" stroke-width="2.6" stroke-linecap="round" opacity=".7"/>
'''
CHEV = '''
<!-- tempes grises -->
<path d="M208 150 C202 194 206 230 217 254 C227 256 231 246 230 232 C229 208 240 186 262 150 Z" fill="#5F3E2B"/><path d="M208 160 C202 200 207 232 217 254 C227 256 231 246 230 232 C229 208 238 190 252 162 Z" fill="url(#temp)"/>
<path d="M444 140 C450 194 446 230 433 254 C423 256 419 246 421 232 C423 206 412 184 388 140 Z" fill="#432A1E"/><path d="M445 158 C449 200 445 232 433 254 C423 256 419 246 421 232 C423 208 414 188 400 160 Z" fill="url(#temp)" opacity=".8"/>
<!-- masse -->
<path d="M208 188 C190 128 222 66 292 54 C318 38 392 44 424 80 C458 108 458 154 440 190 C434 170 424 158 408 150 C372 160 312 152 284 134 C270 156 232 160 208 188 Z" fill="url(#chev)"/>
<path d="M284 134 C300 112 330 98 372 96 C404 96 430 110 446 134 C424 116 386 112 352 120 C326 126 304 134 284 134 Z" fill="#7A4E32"/>
<g fill="none" stroke-linecap="round">
<path d="M228 142 C232 102 262 76 306 68" stroke="#B98359" stroke-width="10" opacity=".55"/>
<path d="M246 146 C254 114 284 90 330 82" stroke="#A87148" stroke-width="7" opacity=".55"/>
<path d="M300 126 C330 104 372 98 410 112" stroke="#C08A5E" stroke-width="7" opacity=".6"/>
<path d="M312 136 C342 124 384 118 420 134" stroke="#3E261A" stroke-width="5" opacity=".5"/>
<path d="M218 172 C222 150 238 132 262 122" stroke="#3E261A" stroke-width="5" opacity=".45"/>
<path d="M340 62 C384 62 420 82 436 116" stroke="#8E6040" stroke-width="7" opacity=".5"/>
<path d="M284 132 C276 118 280 100 296 84" stroke="#3E261A" stroke-width="5" opacity=".5"/>
</g>

'''
def svg(*parts): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{DEFS}{"".join(parts)}</svg>'
tete = lambda ferme, ouv: TETE1 + yeux(ferme) + bouche(ouv) + SOURCILS + CHEV
COUCHES = {'corps': svg(CORPS), 'tete': svg(tete(False, False)), 'yeux': svg(yeux(True)), 'bouche': svg(bouche(True)), 'tout': svg(CORPS, tete(False, False)), 'tout2': svg(CORPS, tete(True, True))}
async def rendre(ech=2):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=ech)
        for k, s in COUCHES.items():
            await pg.set_content('<style>*{margin:0}body{background:transparent}</style>' + s); await pg.screenshot(path=k + '.png', omit_background=True)
        await b.close()
if __name__ == '__main__':
    asyncio.run(rendre())
    from PIL import Image
    c = Image.new('RGB', (W * 2, H), '#7FA96A')
    for i, k in enumerate(('tout', 'tout2')):
        im = Image.open(k + '.png').resize((W, H), Image.LANCZOS); c.paste(im, (i * W, 0), im)
    c.save('apercu.png')
