import subprocess,os
F={'phy':('ฟิสิกส์','#8c2a1e'),'mat':('คณิต','#234a78'),'bio':('ชีวะ','#3c6330'),'chem':('เคมี','#a01d6c'),'ast':('ดาราศาสตร์','#4b3372'),'eng':('วิศวกร','#7a5420'),'art':('ศิลปิน','#1d6663')}
G={'phy':'<path d="M5 4H19M12 4L17 15" /><circle cx="17.6" cy="16.6" r="2.6" fill="currentColor"/>','mat':'<circle cx="12" cy="4.6" r="1.7"/><path d="M11.3 6.2L6 20M12.7 6.2L18 20M8.2 14.5Q12 17 15.8 14.5"/>','bio':'<path d="M5 19C4 9 10 4 20 4C20 14 15 20 5 19ZM5 19L15 9"/>','chem':'<path d="M9 3H15M10 3V9L4.6 18.2Q3.6 20.6 6 20.8H18Q20.4 20.6 19.4 18.2L14 9V3M7.2 15H16.8"/><circle cx="11" cy="18" r=".9" fill="currentColor"/>','ast':'<path fill="currentColor" d="M12 2L13.8 10.2L22 12L13.8 13.8L12 22L10.2 13.8L2 12L10.2 10.2Z"/>',
'eng':'<circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="1.8"/><path stroke-width="2.8" stroke-linecap="butt" d="M12 2.5V6M12 18V21.5M2.5 12H6M18 12H21.5M5.3 5.3L7.8 7.8M16.2 16.2L18.7 18.7M18.7 5.3L16.2 7.8M7.8 16.2L5.3 18.7"/>',
'art':'<path d="M12 3.5C6.5 3.5 3 7.4 3 12S6.8 20.5 11.5 20.5C13.6 20.5 13.6 18.8 13 17.6C12.3 16 13.4 14.8 15 14.8H17.5C19.8 14.8 21 13.2 21 11.2C21 6.8 17 3.5 12 3.5Z"/><g fill="currentColor" stroke="none"><circle cx="7.6" cy="11.8" r="1.4"/><circle cx="10.4" cy="7.8" r="1.4"/><circle cx="15" cy="8.2" r="1.4"/></g>'}
sym=lambda f:f'<svg class="g" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{G[f]}</svg>'
corners=lambda:''.join(f'<svg class="c {k}" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.1"><path d="M1 19V1H19M4 15V4H15M4 10Q10 10 10 4"/><circle cx="4" cy="4" r="1.5" fill="currentColor"/></svg>' for k in('tl','tr','bl','br'))
CSS='''@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}html{-webkit-print-color-adjust:exact}
body{font-family:"Angsana New",serif;color:#2b1a10;background:#fff}.pg{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page}.pg:last-child{break-after:auto}
.grid{position:absolute;left:10.5mm;top:16.5mm;display:grid;grid-template-columns:repeat(3,63mm);grid-auto-rows:88mm}
.card{width:63mm;height:88mm;background:#efe3c4;padding:2.6mm;outline:.1mm solid #b9a67c}
.fr{position:relative;height:100%;border:.45mm solid var(--k);background:#faf3e2;overflow:hidden}.fr:after{content:"";position:absolute;inset:.75mm;border:.18mm solid var(--k);z-index:4;pointer-events:none}
.ph{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover}
.c{position:absolute;width:4.6mm;height:4.6mm;color:var(--k);z-index:5}.tl{display:none}.tr{display:none}.bl{left:1.1mm;bottom:1.1mm;transform:scaleY(-1)}.br{right:1.1mm;bottom:1.1mm;transform:scale(-1)}
.hp{position:absolute;left:2mm;top:2mm;z-index:6;display:flex;gap:.7mm;background:#faf3e2;border:.25mm solid #2b1a10;border-radius:2mm;padding:.7mm 1mm}.hp i{width:2.6mm;height:2.6mm;border-radius:50%;background:var(--k);border:.2mm solid #2b1a10}
.seal{position:absolute;right:2mm;top:2mm;z-index:6;width:8.6mm;height:8.6mm;border-radius:50%;background:var(--k);color:#f8efd8;border:.35mm solid #faf3e2;box-shadow:0 0 0 .25mm #2b1a10;display:grid;place-items:center}.g{width:5.6mm;height:5.6mm;display:block}
.pn{position:absolute;left:0;right:0;bottom:0;height:39mm;padding:5.2mm 2.4mm 1.3mm;display:flex;flex-direction:column;text-align:center;background:linear-gradient(#faf3e200 0,#faf3e2c4 4.5mm,#faf3e2f2 8.5mm,#faf3e2fb 100%)}
.lead .pn{height:41.5mm}.nm{flex:none;font-weight:bold;font-size:22pt;line-height:7mm;color:var(--k);text-shadow:0 0 1mm #faf3e2,0 0 .6mm #faf3e2}.sub{flex:none;font-size:10pt;line-height:3.5mm;color:#4a3626}
.band{flex:none;background:var(--k);color:#f8efd8;font-weight:bold;font-size:11.5pt;line-height:4.2mm;height:4.5mm;margin:.5mm 0 .3mm}
.tx{flex:1 1 0;min-height:0;font-size:12.6pt;line-height:3.95mm;text-align:left;padding:.4mm .6mm 0}.tx.one{display:flex;flex-direction:column;justify-content:center;text-align:center;font-size:14pt;line-height:4.5mm;text-wrap:balance}.tx p+p{margin-top:.35mm}.tx b{color:var(--k)}
.tx s{display:inline-block;width:2.6mm;height:2.6mm;margin-right:.7mm;background:var(--k);clip-path:polygon(50% 0,62% 36%,100% 38%,70% 60%,81% 97%,50% 76%,19% 97%,30% 60%,0 38%,38% 36%)}
footer{flex:none;font-size:10pt;font-style:italic;line-height:3.3mm;color:#6b5238;padding:0 4mm}
.two .fr{border-image:linear-gradient(90deg,var(--k) 50%,var(--q) 50%) 1}.two .fr:after{border-image:linear-gradient(90deg,var(--k) 50%,var(--q) 50%) 1}
.two .band{background:linear-gradient(90deg,var(--k) 50%,var(--q) 50%);display:grid;grid-template-columns:1fr 1fr}.two .nm i{font-style:normal;color:var(--q)}.two .br{color:var(--q)}
.two .seal{width:15.4mm;border-radius:4.3mm;background:linear-gradient(90deg,var(--k) 50%,var(--q) 50%);grid-template-columns:1fr 1fr}.two .hp i:last-child{background:var(--q)}.two .hp i:nth-child(2){background:linear-gradient(90deg,var(--k) 50%,var(--q) 50%)}
.m{position:absolute;background:#000}.note{position:absolute;bottom:4.5mm;width:100%;text-align:center;font-size:11pt;color:#777}'''
def build(cards,name,prof,title,css=''):
    m=''
    for i in range(4):
        x=10.5+63*i; y=16.5+88*i
        m+=f'<div class="m" style="left:{x}mm;top:10mm;width:.15mm;height:4.5mm"></div><div class="m" style="left:{x}mm;top:282.5mm;width:.15mm;height:4.5mm"></div><div class="m" style="top:{y}mm;left:4mm;height:.15mm;width:4.5mm"></div><div class="m" style="top:{y}mm;left:201.5mm;height:.15mm;width:4.5mm"></div>'
    n=-(-len(cards)//9); pg=''.join(f'<div class="pg"><div class="grid">{"".join(cards[i*9:i*9+9])}</div>{m}<div class="note">อัจฉริยะเดือด · {title} {i+1}/{n} · พิมพ์ที่ขนาด 100%</div></div>' for i in range(n))
    chk='<script>addEventListener("load",()=>{document.body.dataset.over=[...document.querySelectorAll(".card")].filter(c=>{let q=c.querySelector(".pn").getBoundingClientRect();if(c.querySelector("footer").getBoundingClientRect().bottom>q.bottom-3)return true;let t=c.querySelector(".tx"),r=t.getBoundingClientRect();return [...t.querySelectorAll("p")].some(p=>p.getBoundingClientRect().bottom>r.bottom+1||p.getBoundingClientRect().top<r.top-1)||[...c.querySelectorAll(".nm,.sub,footer")].some(e=>e.scrollWidth>e.clientWidth+1||e.getClientRects()[0].height>30)}).map(c=>c.querySelector(".nm").textContent).join(",")||"none"})</script>'
    open(f'_{name}.html','w',encoding='utf-8').write(f'<!doctype html><meta charset="utf-8"><style>{CSS}{css}</style><body>{pg}{chk}</body>')
    here=os.getcwd().replace('\\','/'); ch=[r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless=new','--disable-gpu',f'--user-data-dir={prof}']
    u=f'file:///{here}/_{name}.html'
    d=subprocess.run(ch+['--dump-dom',u],check=True,capture_output=True,timeout=60).stdout.decode('utf-8','replace'); print('overflow:',d.split('data-over="')[1].split('"')[0])
    subprocess.run(ch+['--no-pdf-header-footer',f'--print-to-pdf={here}/{name}.pdf',u],check=True,capture_output=True,timeout=90)
    import pymupdf
    d=pymupdf.open(f'{name}.pdf'); print(len(d),'pages',len(cards),'cards')
    for i,p in enumerate(d): p.get_pixmap(dpi=200).save(f'art/_{name}-{i+1}.png')
