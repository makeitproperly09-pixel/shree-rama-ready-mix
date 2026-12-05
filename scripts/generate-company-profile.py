"""Rebuild the static company brochure and browser previews from published site content.
Requires Python reportlab, pypdf, Pillow, bun and pdftoppm. Run from the project root.
"""
import html, io, json, re, subprocess
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public/downloads'
PREVIEWS = OUT / 'company-profile'
TMP = Path('/tmp/company-profile'); TMP.mkdir(exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True); PREVIEWS.mkdir(exist_ok=True)

def read_array(path, name):
    source = (ROOT / path).read_text()
    match = re.search(r'(?:export )?const '+name+r' = (\[[\s\S]*?\](?: as const)?);', source, re.M)
    if not match: raise ValueError(f'Missing published content: {name}')
    return match.group(1)

site = (ROOT/'src/lib/site.ts').read_text()
site = re.sub(r'^import .*?;\n', 'const businessCardImage = "";\n', site, count=1)
arrays = {'facts':('about','facts'),'detailedGrades':('why-us','detailedGrades'), 'checks':('why-us','checks'), 'standards':('why-us','standards'), 'reasons':('why-us','reasons'), 'orderSteps':('why-us','steps'), 'guide':('index','guide'), 'sectors':('projects','sectors'), 'extras':('products','extras')}
code = site + '\n'
for name,(route,original) in arrays.items():
    val=read_array(f'src/routes/{route}.tsx',original)
    if name=='sectors':
        val=re.sub(r'img: (\w+)', lambda m:'img: '+json.dumps({'pour':'pour.jpg','slab':'slab.jpg','pumpFrame':'pump_frame.jpg','industrialFloor':'industrial_floor.jpg','concreteRoad':'concrete_road.jpg','truckDischarge':'truck_discharge.jpg'}[m.group(1)]), val)
    code+=f'const profile_{name} = {val};\n'
names=['contact','siteName','siteUrl','slogan','businessAddress','baseLocation','grades','specialties','services','mixDesign','mixGrades','supplyTerms','stats','locationUrl']
code+='console.log(JSON.stringify({'+','.join(names)+','+','.join(f'{n}:profile_{n}' for n in arrays)+'}));'
source=TMP/'profile-data.ts'; source.write_text(code)
data=json.loads(subprocess.check_output(['bun',str(source)],cwd=ROOT,text=True))

# Embedded Unicode fonts keep searchable text crisp at any zoom level.
for name, query in [('Body','DejaVu Sans'),('Bold','DejaVu Sans:bold')]:
    path=subprocess.check_output(['fc-match','-f','%{file}',query],text=True).strip()
    pdfmetrics.registerFont(TTFont(name,path))

INK=HexColor('#202B3B'); ACCENT=HexColor('#C97720'); SKY=HexColor('#EEF6FA'); MUTED=HexColor('#536273'); RULE=HexColor('#DCE5EB'); WHITE=HexColor('#FFFFFF')
W,H=A4; M=42; WIDTH=W-2*M
styles={
 'body':ParagraphStyle('body',fontName='Body',fontSize=10,leading=15,textColor=INK,spaceAfter=10),
 'small':ParagraphStyle('small',fontName='Body',fontSize=8.5,leading=12.5,textColor=MUTED),
 'h2':ParagraphStyle('h2',fontName='Bold',fontSize=15,leading=20,textColor=INK),
 'h1':ParagraphStyle('h1',fontName='Bold',fontSize=29,leading=35,textColor=INK),
 'galleryTitle':ParagraphStyle('galleryTitle',fontName='Bold',fontSize=12,leading=16,textColor=INK),
 'galleryText':ParagraphStyle('galleryText',fontName='Body',fontSize=9,leading=13,textColor=INK),
 'table':ParagraphStyle('table',fontName='Body',fontSize=8,leading=11,textColor=INK),
}
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
filename='Shree-Rama-Company-Profile.pdf'
c=canvas.Canvas(str(OUT/filename),pagesize=A4,pageCompression=1)
c.setTitle(data['siteName']+' | Company Profile'); c.setAuthor(data['siteName']); c.setSubject('Company, concrete grades, mix design, services, quality, project applications and contact details')
y=H-M; current=''; pages=[]

def paragraph(text,style='body',width=WIDTH,x=M):
    global y
    p=Paragraph(text,styles[style]); _,height=p.wrap(width,H)
    if y-height<65:
        newpage(current+' / continued')
    p.drawOn(c,x,y-height); y-=height+10

def para(text,style='body'): paragraph(html.escape(text),style)

def footer():
    c.setStrokeColor(RULE); c.line(M,46,W-M,46)
    c.setFillColor(MUTED); c.setFont('Body',7.5)
    c.drawString(M,30,'SHREE RAMA  /  COMPANY PROFILE')
    c.drawRightString(W-M,30,f'{len(pages):02d}')
    c.linkURL(data['siteUrl'],(M,20,W-M,40),relative=0)

def newpage(title,eyebrow='COMPANY PROFILE'):
    global y,current
    if pages: footer(); c.showPage()
    pages.append(title); current=title
    c.setFillColor(WHITE); c.rect(0,0,W,H,fill=1,stroke=0)
    c.drawImage(str(ROOT/'src/assets/shree-rama-navbar-logo.png'),M,H-83,width=142,height=51,mask='auto',preserveAspectRatio=True)
    c.setFillColor(MUTED); c.setFont('Body',8); c.drawRightString(W-M,H-51,'MAHABUBNAGAR DISTRICT · TELANGANA')
    c.setStrokeColor(RULE); c.line(M,H-97,W-M,H-97)
    y=H-128
    c.setFillColor(ACCENT); c.setFont('Bold',8); c.drawString(M,y,eyebrow); y-=16
    para(title,'h1'); y-=8

def section(title,text):
    global y
    p=Paragraph(html.escape(title),styles['h2']); _,hh=p.wrap(WIDTH,H)
    t=Paragraph(html.escape(text),styles['body']); _,th=t.wrap(WIDTH,H)
    if y-hh-th-26<65: newpage(current+' / continued')
    para(title,'h2'); para(text)

def picture(name,height,width=WIDTH,x=M):
    global y
    if y-height<65: newpage(current+' / continued')
    image=Image.open(ROOT/'src/assets'/name).convert('RGB')
    image=ImageOps.fit(image,(int(width*2.5),int(height*2.5)),method=Image.Resampling.LANCZOS)
    encoded=io.BytesIO(); image.save(encoded,format='JPEG',quality=92)
    image_source = str(ROOT/'src/assets'/name) if name == 'business_card.jpg' else ImageReader(encoded)
    c.drawImage(image_source,x,y-height,width=width,height=height)
    y-=height+18

def narrative(route,heading):
    text=(ROOT/f'src/routes/{route}.tsx').read_text()
    pat=r'<h2[^>]*>'+re.escape(heading)+r'</h2>\s*<p[^>]*>(.*?)</p>'
    m=re.search(pat,text,re.S)
    if not m: raise ValueError(heading)
    return html.unescape(re.sub('<[^>]+>','',m.group(1)))

newpage('Company profile')
# Cover uses live text, a clean brand masthead and the company's own fleet photograph.
y=H-224
paragraph('Shree Rama<br/>Ready Mix Concrete','h1')
para(data['slogan'],'body'); y-=2
picture('fleet_light.jpg',265)
para('COMPANY PROFILE','h2')
para('Engineered concrete. Carefully planned pours. Dependable supply for homes, businesses, industry and infrastructure across Mahabubnagar District and nearby areas.')
para('M10–M40 & customised grades  •  Concrete pumping  •  Dispatch & mix consultation','small')
para(data['contact']['hours']+'  |  '+data['contact']['phones'][0],'small')

newpage('Building stronger foundations','WHO WE ARE')
para(narrative('about','Shree Rama Ready Mix Concrete'))
para('Ready-mix removes the uncertainty of site mixing — no storage of cement and aggregates, less labour, less wastage and a stronger, more uniform structure.')
section('Our mission',narrative('about','Our Mission'))
section('Our vision',narrative('about','Our Vision'))
section('Our values','Quality first: every batch is controlled, tested and recorded. Integrity: honest quantities, correct grades and transparent billing. Partnership and responsibility: planning alongside contractors, responsible production, dust control and reduced site waste.')

newpage('What you can expect','ABOUT OUR COMPANY')
for title,*texts in data['facts']: section(title,' '.join(texts))

newpage('Standard concrete grades','PRODUCTS / M10–M25')
para('The number after M refers to the characteristic 28-day cube compressive strength in N/mm². These applications are general guidance, not structural design instructions. Your structural engineer should confirm the grade and durability requirements.')
for g in data['detailedGrades'][:4]: section(g['name']+' · '+g['use'],g['text'])
picture('pour.jpg',155)

newpage('Higher strength. Tailored mixes.','PRODUCTS / M30–M40 & CUSTOMISED')
for g in data['detailedGrades'][4:]: section(g['name']+' · '+g['use'],g['text'])
para('Share structural drawings, exposure conditions, quantity, pour schedule and pumping needs. For customised work, send the engineer’s specification so strength, workability, setting time and durability can be considered together before supply begins.','small')

newpage('Specialty concrete','PRODUCTS / APPLICATION-SPECIFIC MIXES')
for s in data['specialties']: section(s['title'],s['text'])
para('Mixes are designed around the approved project specification and placement requirements. Speak to our team before ordering.','small')

newpage('Everything your pour needs','OUR SERVICES')
for s in data['services']: section(s['title'],s['text'])
para('Services with every order','h2')
for e in data['extras']: para('• '+e,'small')

newpage('Checked at every stage','QUALITY CONTROL & RECOGNISED STANDARDS')
for s in data['checks']: section(s['title'],s['text'])
for s in data['standards']: section(s['code']+' · '+s['title'],s['text'])
para('Standards described here are those stated on our website; no independent certification or accreditation is implied.','small')

newpage('Our mix for each grade','TECHNICAL REFERENCE / PUBLISHED MIX DESIGN')
para('Every quotation states the exact mix supplied. The following figures reproduce the company’s published quotation sheet. Material quantities and density are in kilograms per cubic metre; water/cement ratio is dimensionless and strength is in N/mm².')
rows=[[Paragraph('Material',styles['table'])]+[Paragraph(g,styles['table']) for g in data['mixGrades']]]
for r in data['mixDesign']: rows.append([Paragraph(html.escape(r['material']),styles['table'])]+r['values'])
t=Table(rows,colWidths=[166]+[(WIDTH-166)/5]*5,rowHeights=None,hAlign='LEFT')
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),SKY),('FONTNAME',(0,0),(-1,-1),'Body'),('FONTSIZE',(0,0),(-1,-1),8),('TEXTCOLOR',(0,0),(-1,-1),INK),('ALIGN',(1,0),(-1,-1),'RIGHT'),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),11),('BOTTOMPADDING',(0,0),(-1,-1),11),('LINEBELOW',(0,0),(-1,0),1,ACCENT),('LINEBELOW',(0,1),(-1,-1),.4,RULE),('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,SKY])]))
_,th=t.wrap(WIDTH,H); t.drawOn(c,M,y-th); y-=th+22
para('Technical note','h2')
para('Figures are reproduced as published, not recalculated. Final approved project mix designs, material properties, exposure requirements and test results should be confirmed with the company and your structural engineer. Published mix figures are available for M10–M30; request project-specific details for M35, M40 and customised mixes.','small')

newpage('Six reasons to choose Shree Rama','WHY BUILDERS CHOOSE US')
for i,s in enumerate(data['reasons'],1): section(f'{i:02d} / '+s['title'],s['text'])

newpage('Simple from order to pour','PLANNING / DELIVERY / SITE SUPPORT')
for i,s in enumerate(data['orderSteps'],1): section(f'{i:02d} / '+s['title'],s['text'])
section('Strength & durability','Share your engineer’s approved grade and exposure requirements. Cementitious content and water-to-cement ratio should suit the design, rather than being changed on site to make the concrete easier to place.')
section('Workability & placement','Slump requirements depend on the pour, reinforcement and whether concrete is pumped. Share placement method and access so the mix and pumping arrangements can be reviewed before dispatch.')

for start in [0,3]:
    newpage('Concrete for every kind of build','PROJECT APPLICATIONS / '+('01' if start==0 else '02'))
    for s in data['sectors'][start:start+3]:
        picture(s['img'],82)
        para(s['c']+' · '+s['t'],'galleryTitle')
        para(s['d']+' Typical grades: '+s['g']+'.','galleryText')
    para('Photographs are representative of the applications we supply.','small')

newpage('Understanding ready-mix concrete','A PRACTICAL GUIDE')
for title,*texts in data['guide'][:3]: section(title,' '.join(texts))
newpage('Preparing your site. Protecting your pour.','A PRACTICAL GUIDE / SITE READINESS')
for title,*texts in data['guide'][3:]: section(title,' '.join(texts))
section('What we need for a fast quote','Your name/company; site location; grade; quantity in cubic metres; preferred pour date and time; whether a pump is needed; number of floors and truck access; payment terms; and your phone number. We confirm rates privately in your quotation.')
para('Supply terms','h2')
for term in data['supplyTerms']: para('• '+term)
section('Around-the-clock support',data['contact']['hoursNote'])

newpage('What builders say','CLIENT FEEDBACK / COMPANY HIGHLIGHTS')
feedback=[('Residential builder','The concrete arrived exactly on schedule and the slab finish was excellent. Very professional team.'),('Site engineer, commercial complex','Consistent quality across every truck. Their pump support made our upper-floor pours easy.'),('Contractor, industrial shed','Clear communication, honest quantities and test reports whenever we needed them.')]
for who,quote in feedback: section(who,'“'+quote+'”')
para('Testimonials reproduced from the company website.','small')
section('Many projects completed','Our concrete stands in foundations, floor slabs, multi-storey frames and roads across the region. Each project has strengthened our experience in planning pours of every size and complexity.')
section('At a glance','M10–M40 and customised grades. 100% batch-tested mixes. On-time planned deliveries. Site support available 24×7. Individual house builders, contractors, developers and infrastructure projects receive the same care.')
picture('whyus_fleet.jpg',170)

newpage('Let’s plan your next pour','CONTACT / LOCATION / BUSINESS CARD')
picture('business_card.jpg',WIDTH*965/1630)
para('Call or WhatsApp','h2')
for phone in data['contact']['phones']:
    paragraph(f'<link href="tel:{phone.replace(" ","")}">{html.escape(phone)}</link>  ·  <link href="https://wa.me/{re.sub(chr(92)+"D","",phone)}">WhatsApp</link>')
paragraph(f'<link href="mailto:{data["contact"]["email"]}">{data["contact"]["email"]}</link>')
a=data['businessAddress']
section('Visit our plant',a['streetAddress']+', '+a['addressLocality']+', '+a['addressRegion']+' '+a['postalCode']+', India.')
paragraph(f'<link href="{html.escape(data["locationUrl"],quote=True)}">View plant on Google Maps →</link>')
paragraph(f'<link href="{data["siteUrl"]}">{data["siteUrl"].replace("https://","")}</link>','small')
para(data['contact']['hours']+'  |  GSTIN: '+data['contact']['gst'],'small')
footer(); c.save()

# Browser previews are pre-rendered page images: no PDF plug-in or iframe is required.
subprocess.run(['pdftoppm','-scale-to','1500','-png',str(OUT/filename),str(TMP/'page')],check=True,stdout=subprocess.DEVNULL)
from pypdf import PdfReader
reader=PdfReader(OUT/filename)
for i in range(1,len(reader.pages)+1):
    source=TMP/f'page-{i:02d}.png'
    if not source.exists(): source=TMP/f'page-{i}.png'
    image=Image.open(source).convert('RGB')
    image.save(PREVIEWS/f'page-{i:02d}.webp','WEBP',quality=88)
manifest={'pageCount':len(reader.pages),'pages':[{'number':i,'url':f'/downloads/company-profile/page-{i:02d}.webp'} for i in range(1,len(reader.pages)+1)]}
(ROOT/'src/lib/company-profile-pages.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'Generated {len(reader.pages)} pages, {(OUT/filename).stat().st_size:,} bytes')
print('\n'.join(f'{i+1:02d} {title}' for i,title in enumerate(pages)))
