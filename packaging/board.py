"""Original isometric vector artwork for the offline home page."""
from pathlib import Path
s=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 414">
<defs>
<linearGradient id="board" x2="1" y2="1"><stop stop-color="#12ba8c"/><stop offset=".55" stop-color="#00856b"/><stop offset="1" stop-color="#005e53"/></linearGradient>
<linearGradient id="chip" x2=".9" y2="1"><stop stop-color="#365969"/><stop offset="1" stop-color="#0d2834"/></linearGradient>
<linearGradient id="metal" x2=".8" y2=".95"><stop stop-color="#f8fffa"/><stop offset="1" stop-color="#b5d4d1"/></linearGradient>
<filter id="blur" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="12"/></filter>
<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="7" cy="7" r="1" fill="#8bceba"/></pattern></defs>
<circle cx="279" cy="210" r="192" fill="#d3f9e8"/><circle cx="279" cy="210" r="186" fill="url(#dots)" opacity=".55"/>
<g stroke="#75c5ac" fill="none" stroke-width="1.4"><path d="M5 175h66l60 35h300l64-38h54M15 259h44l46-26h350l43 26h50M70 96h67l28 16h217l28-16h54"/><path d="M65 184H14m485 65h41M100 106h31m303 0h-24"/></g>''']
for x,y in [(6,175),(15,259),(548,259),(549,172),(70,96),(464,96)]:
    s.append(f'<circle cx="{x}" cy="{y}" r="4" fill="white" stroke="#00a476" stroke-width="2"/>')
s.append('<path d="M280 102l211 141-211 131L69 244Z" fill="#00644d" opacity=".34" filter="url(#blur)"/>')
def layer(h): s.append(f'<g transform="matrix(.77 .46 -.77 .46 280 {81-h})">')
def end(): s.append('</g>')
def box(x,y,w,d,h,depth,color,side='#164a48',radius=3):
    for z in range(h-depth,h+1):
        layer(z)
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{d}" rx="{radius}" fill="{color if z==h else side}"/>')
        end()
box(0,0,284,284,0,13,'url(#board)','#005349',17)
layer(1)
s.append('<rect x="7" y="7" width="270" height="270" rx="12" stroke="#82e9ba" stroke-width="1.3" fill="none"/>')
for i in range(4):
    s.append(f'<g transform="rotate({i*90} 142 142)">')
    s.append('<circle cx="21" cy="21" r="9" fill="#ffda77"/><circle cx="21" cy="21" r="5" fill="#103d3e"/>')
    for j in range(14):
        x=80+j*9
        y=43+(j%3)*8
        k=x+(j-7)*4
        color=['#75e9bc','#30c89d','#e8d895'][j%3]
        s.append(f'<path d="M{x} 97V{y}L{k} {y-16}V17" fill="none" stroke="{color}" stroke-width="1.5"/><circle cx="{k}" cy="17" r="2.6" fill="{color}"/>')
    s.append('</g>')
end()
for x,y in [(42,61),(32,135),(220,54),(221,181),(105,225),(172,223)]:
    box(x-4,y-4,29,44,3,3,'#adc4bd')
    box(x-6,y-1,33,38,6,3,'url(#chip)')
    for n in range(5):
        box(x+1,y+3+n*6,19,2,7,0,'#50727b')
for x,y in [(53,215),(69,215),(205,110),(222,110),(239,110),(113,41),(130,41),(148,41),(36,193),(247,172)]:
    box(x,y,11,19,6,5,'url(#metal)','#568583')
    box(x,y+4,11,11,7,1,'#f2c775','#c6974d')
for n in range(13):
    for x,y,w,d in [(81+n*10,67,5,150),(67,81+n*10,150,5)]:
        box(x,y,w,d,9,3,'#ffda84','#b28c56',1)
box(78,78,128,128,26,19,'url(#chip)','#102c34',10)
box(87,87,110,110,30,4,'url(#metal)','#76b3ae',8)
box(92,92,100,100,31,1,'url(#board)',radius=6)
layer(33)
s.append('<text x="142" y="164" font-family="Segoe UI" font-weight="800" font-size="66" text-anchor="middle" fill="white">AI</text>')
end()
s.append('''<g fill="none" stroke="#00a678" stroke-width="4" stroke-linecap="round"><path d="M91 126V84q0-8 8-8h46m269 0h46q8 0 8 8v42M91 301v25q0 8 8 8h46m269 0h46q8 0 8-8v-25"/></g>
<g transform="translate(403 83)"><circle r="35" fill="#53a996" opacity=".34" filter="url(#blur)"/><circle r="33" fill="white"/><path d="M-14 9C-25-15 4-9 17-20Q18 13-8 14L9-10Z" fill="#00ab79"/><path d="M-19 19L4-5" stroke="#008961" stroke-width="3" stroke-linecap="round"/></g></svg>''')
Path('static/board.svg').write_text(''.join(s),encoding='utf8')
