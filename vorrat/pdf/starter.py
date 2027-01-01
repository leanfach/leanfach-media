from PIL import Image, ImageDraw
import sys
sys.path.insert(0, '/home/claude/feiertage')
from make import font, wrap, BG, INK, RED, GREY, logo
W, H = 1240, 1754
WHITE=(255,255,255); LINE=(215,208,198); GREEN=(46,139,87)
V='/home/claude/leanfach-media/vorrat/'
N=10; pages=[]; LINKS={}
def link(i,box,url): LINKS.setdefault(i,[]).append((box,url))
def base(i):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    im.paste(logo.resize((110,110)),(80,70))
    f=font(26,'SemiBold'); t=f'Lean-Starterpaket für Zuhause · Seite {i}/{N}'
    d.text((W-80-d.textlength(t,font=f),112),t,font=f,fill=GREY)
    f2=font(24,'SemiBold'); s='leanfach.de · @leanfach'
    x=(W-d.textlength(s,font=f2))/2; d.text((x,H-80),s,font=f2,fill=GREY)
    link(i,(x,H-86,x+d.textlength('leanfach.de',font=f2),H-50),'https://leanfach.de')
    return im,d
def lines(d,y,text,f,c,gap=1.35,x=100,maxw=1040):
    for ln in wrap(d,text,f,maxw): d.text((x,y),ln,font=f,fill=c); y+=int(f.size*gap)
    return y
def label(d,y,t):
    f=font(30,'ExtraBold'); d.rounded_rectangle((100,y,100+d.textlength(t,font=f)+40,y+56),12,fill=RED)
    d.text((120,y+10),t,font=f,fill=BG); return y+86
def head(d,y,a,b=''):
    y=lines(d,y,a,font(58),INK,1.15)
    if b: y=lines(d,y+4,b,font(58),RED,1.15)
    return y
def body(d,y,t): return lines(d,y+26,t,font(32,'Medium'),INK,1.45)
def pic(im,y,name,w=1040):
    p=Image.open(V+name).convert('RGB'); h=int(p.height*w/p.width); p=p.resize((w,h),Image.LANCZOS)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w,h),24,fill=255)
    im.paste(p,((W-w)//2,y),m); return y+h
def steps(d,y,items,num=True):
    for k,t in enumerate(items):
        f=font(30,'Medium'); ls=wrap(d,t,f,920); h=max(70,len(ls)*44+26)
        d.rounded_rectangle((100,y,W-100,y+h),14,fill=WHITE,outline=LINE,width=2)
        d.ellipse((120,y+h/2-22,164,y+h/2+22),fill=RED if num else GREEN)
        if num:
            s=str(k+1); fs=font(26,'ExtraBold')
            d.text((142-d.textlength(s,font=fs)/2,y+h/2-16),s,font=fs,fill=BG)
        else:
            cy=y+h/2; d.line([(131,cy),(139,cy+9),(154,cy-9)],fill=BG,width=5,joint='curve')
        yy=y+(h-len(ls)*44)/2
        for ln in ls: d.text((190,yy),ln,font=f,fill=INK); yy+=44
        y+=h+16
    return y
def auftrag(d,y,t):
    f=font(30,'Medium'); ls=wrap(d,t,f,960); h=len(ls)*44+90
    d.rounded_rectangle((100,y,W-100,y+h),16,fill=(250,228,230))
    d.text((130,y+20),'Dein Auftrag',font=font(28,'ExtraBold'),fill=RED)
    yy=y+64
    for ln in ls: d.text((130,yy),ln,font=f,fill=INK); yy+=44
    # checkbox
    d.rounded_rectangle((W-170,y+18,W-130,y+58),6,outline=RED,width=3)
    return y+h
def day(i,tag,meth,a,b,intro,name,items,task,pw=720):
    im,d=base(i); y=label(d,250,f'{tag} · {meth}'); y=head(d,y,a,b); y=body(d,y,intro)
    if name: y=pic(im,y+24,name,pw)+20
    else: y+=30
    y=steps(d,y,items); e=auftrag(d,y+14,task); assert e<H-120,(i,e); pages.append(im)

# 1 Cover
im,d=base(1)
y=head(d,300,'Lean-Starterpaket','für Zuhause.')
y=body(d,y,'7 Tage. 7 Methoden aus der Industrie. Jeden Tag nur 10 Minuten. Danach suchst du weniger, wirfst weniger weg und hast mehr Ruhe im Kopf.')
y=lines(d,y+14,'Tipp: Druck es aus und häng es an den Kühlschrank. Was man sieht, macht man auch.',font(28,'Medium'),GREY,1.4)
y=pic(im,y+50,'leanfach-vorrat-vorher-chaos.png')
lines(d,y+50,'Lean Einfach Erklärt.',font(40),RED)
pages.append(im)

# 2 So funktioniert es
im,d=base(2); y=label(d,250,'So nutzt du das Paket')
y=head(d,y,'Lean heißt nicht weniger von allem.','Sondern weniger Verschwendung.')
y=body(d,y,'Die Methoden kommen aus Fabriken wie denen von Toyota. Dort geht es darum, alles wegzulassen, was keinen Wert bringt. Zuhause ist das genauso: Suchen, Warten und doppelt Kaufen bringen dir nichts.')
y=body(d,y,'Hinter Leanfach steckt Wissen aus Wirtschaftsingenieurwesen und Lean Management, mit Zertifikat und Praxis aus Logistik und Industrie. Hier bekommst du davon genau die Teile, die zuhause wirklich helfen.')
y=body(d,y,'Die Regeln für die nächsten 7 Tage:')
y=steps(d,y+10,['Pro Tag genau eine Methode, nicht mehr.','Stell dir einen Timer auf 10 Minuten. Wenn er klingelt, hörst du auf.','Lieber klein und fertig als groß und halb. Das ist Kaizen.','Setz nach jedem Tag einen Haken in die Übersicht unten.'])
f=font(28,'SemiBold'); x=100; yy=y+30; w=(W-200-6*12)/7
for k,t in enumerate(['Mo','Di','Mi','Do','Fr','Sa','So']):
    xx=x+k*(w+12); d.rounded_rectangle((xx,yy,xx+w,yy+120),14,fill=WHITE,outline=LINE,width=2)
    d.text((xx+w/2-d.textlength(f'Tag {k+1}',font=f)/2,yy+14),f'Tag {k+1}',font=f,fill=GREY)
    d.rounded_rectangle((xx+w/2-20,yy+62,xx+w/2+20,yy+102),6,outline=RED,width=3)
pages.append(im)

# 3 Muda
im,d=base(3); y=label(d,250,'Tag 1 · Muda')
y=head(d,y,'Erst sehen,','wo deine Zeit verschwindet.')
y=body(d,y,'Muda heißt Verschwendung. In der Industrie unterscheidet man sieben Arten. Alle gibt es auch zuhause:')
items=[('Transport','Wäsche wandert dreimal durch die Wohnung, bevor sie im Schrank liegt.'),('Bestände','Vorräte, die hinten im Schrank ablaufen.'),('Bewegung','Suchen nach Schlüssel, Schere oder Ladekabel.'),('Warten','Du stehst neben der Waschmaschine und wartest aufs Piepen.'),('Überproduktion','Zu viel gekocht, der Rest landet im Müll.'),('Überbearbeitung','Das Hemd gebügelt, das dann unter dem Pulli verschwindet.'),('Fehler','Eine Zutat vergessen, also zweimal einkaufen.')]
yy=y+20
for k,(a,b) in enumerate(items):
    d.rounded_rectangle((100,yy,W-100,yy+112),14,fill=WHITE,outline=LINE,width=2)
    d.text((130,yy+16),f'{k+1}  {a}',font=font(30,'ExtraBold'),fill=RED)
    d.text((130,yy+62),b,font=font(26,'Medium'),fill=INK); yy+=124
auftrag(d,yy+10,'Geh mit offenen Augen durch deinen Tag und schreib drei Verschwendungen auf, die dich am meisten nerven.')
pages.append(im)

day(4,'Tag 2','5S','Ordnung, die bleibt.','Eine Schublade, fünf Schritte.','5S ist das Ordnungssystem der Industrie. Für 10 Minuten reicht eine Schublade. Den Schrank machst du später genauso.','leanfach-vorrat-kleiderschrank.png',['Sortieren: Raus, was du ein Jahr nicht benutzt hast. Unsicher? Vielleicht-Kiste mit Datum.','Systematisieren: Fester Platz für alles, Häufiges nach vorne.','Säubern: Kurz auswischen und Kaputtes entdecken.','Standardisieren: Fächer beschriften, damit alles zurückfindet.','Selbstdisziplin: Fester Termin, einmal pro Woche 10 Minuten.'],'Such dir eine Schublade oder ein Fach aus und geh die fünf Schritte durch. Zum Schluss ein Foto vom fertigen Zustand machen.',pw=430)
day(5,'Tag 3','FIFO','Was zuerst reinkommt,','kommt zuerst raus.','FIFO heißt First In, First Out. Im Lager sorgt es dafür, dass nichts liegen bleibt. Im Kühlschrank verhindert es, dass Essen hinten schlecht wird.','leanfach-vorrat-kuehlschrank.png',['Neue Einkäufe immer nach hinten stellen, Älteres nach vorne.','Ein Fach als „Zuerst essen“ markieren.','Angebrochenes sofort sichtbar in dieses Fach.'],'Räum deinen Kühlschrank einmal nach FIFO um und richte das „Zuerst essen“-Fach ein.')
day(6,'Tag 4','Poka-Yoke','Mach Fehler','unmöglich.','Poka-Yoke heißt etwa „Fehler vermeiden“. Statt dich mehr anzustrengen, baust du den Fehler weg. In Fabriken passen Teile zum Beispiel nur richtig herum in die Maschine.','leanfach-vorrat-poka-yoke-flur.png',['Eine feste Schale für Schlüssel und Geldbeutel direkt an der Haustür.','Ein fester Ladeplatz fürs Handy, an dem das Kabel immer bleibt.','Was du morgen brauchst, abends an die Tür oder auf die Tasche legen.','Eine kurze Checkliste an der Tür: Herd aus, Fenster zu, Schlüssel dabei.'],'Such dir den Fehler aus, der dir am häufigsten passiert, und richte heute einen festen Platz dafür ein.',pw=380)
day(7,'Tag 5','Kanban','Nachkaufen, bevor es','ausgeht.','Kanban heißt auf Japanisch etwa „Signalkarte“. In der Fabrik zeigt so eine Karte: Jetzt nachfüllen. Zuhause reicht eine Liste, die immer am selben Ort hängt.','leanfach-vorrat-kanban-zuhause.png',['Eine Einkaufsliste an einen festen Platz hängen, zum Beispiel an den Kühlschrank.','Regel: Wer das Letzte nimmt, schreibt es sofort auf.','Bei Vorräten die letzte Packung als Signal nutzen: Wird sie angebrochen, kommt sie auf die Liste.'],'Häng heute deine Liste auf und erklär die Regel allen, die mit dir wohnen.')
day(8,'Tag 6','Standardarbeit','Ein Platz für','jedes Papier.','Ein Standard ist der beste bekannte Ablauf, aufgeschrieben, damit man nicht jedes Mal neu nachdenkt. Bei Post und Papierkram spart das viel Sucherei.','leanfach-vorrat-papierkram.png',['Ein einziges Eingangsfach für alles, was neu reinkommt.','Einmal pro Woche leeren: erledigen, abheften oder wegwerfen.','Drei Ordner reichen für den Anfang: „Wohnen“, „Geld & Arbeit“ und „Sonstiges“.'],'Richte dein Eingangsfach ein und sortiere den Stapel, der gerade herumliegt.')
# 9 Kaizen Rueckblick
im,d=base(9); y=label(d,250,'Tag 7 · Kaizen')
y=head(d,y,'Jeden Tag ein bisschen','besser.')
y=body(d,y,'Kaizen heißt kontinuierliche Verbesserung. Kleine Schritte, die du wirklich machst, bringen mehr als große Pläne. Zum Abschluss schaust du ehrlich zurück, wie bei einem PDCA-Kreis: planen, machen, prüfen, anpassen.')
qs=['Welche Methode hat mir diese Woche am meisten gebracht?','Was hat nicht geklappt, und woran lag das?','Welchen einen Schritt mache ich nächste Woche weiter?']
yy=y+40
for k,q in enumerate(qs):
    d.text((100,yy),f'{k+1}. {q}',font=font(30,'ExtraBold'),fill=INK); yy+=60
    for r in range(3): d.line((100,yy+40,W-100,yy+40),fill=LINE,width=3); yy+=60
    yy+=30
auftrag(d,yy,'Beantworte die drei Fragen schriftlich. Es dauert keine 10 Minuten.')
pages.append(im)
# 10 Abschluss
im,d=base(10)
y=head(d,300,'Geschafft!','Und jetzt?')
y=body(d,y,'Du hast in einer Woche sieben Methoden ausprobiert, mit denen Fabriken auf der ganzen Welt arbeiten. Behalte die, die dir geholfen haben, und mach sie zur Gewohnheit.')
y=label(d,y+50,'Erzähl uns davon')
y=lines(d,y,'Antworte einfach auf unsere Willkommensmail und schreib uns, welche Methode bei dir am besten funktioniert hat. Wir lesen jede Antwort.',font(32,'Medium'),INK,1.45)
y=lines(d,y+20,'Kennst du jemanden, der ständig etwas sucht? Dann leite das Paket einfach weiter.',font(32,'Medium'),INK,1.45)
y=label(d,y+50,'Jede Woche neue Lean-Tipps')
bw=(W-200-3*24)/4; f=font(30,'ExtraBold')
for k,(t,u) in enumerate([('Instagram','https://www.instagram.com/leanfach'),('TikTok','https://www.tiktok.com/@leanfach'),('YouTube','https://www.youtube.com/@leanfach'),('leanfach.de','https://leanfach.de')]):
    x=100+k*(bw+24); d.rounded_rectangle((x,y,x+bw,y+90),45,fill=RED if k<3 else INK)
    d.text((x+bw/2-d.textlength(t,font=f)/2,y+27),t,font=f,fill=BG); link(10,(x,y,x+bw,y+90),u)
y=lines(d,y+130,'Einfach antippen, überall heißen wir @leanfach.',font(28,'Medium'),GREY,1.4)
lines(d,y+80,'Lean Einfach Erklärt.',font(52),RED)
pages.append(im)
out='/home/claude/pdf/leanfach-lean-starterpaket.pdf'
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import io
PW,PH=595.28,841.89; sc=PW/W
c=canvas.Canvas(out,pagesize=(PW,PH)); c.setTitle('Lean-Starterpaket für Zuhause'); c.setAuthor('Leanfach')
for k,p in enumerate(pages):
    b=io.BytesIO(); p.save(b,'JPEG',quality=90); b.seek(0)
    c.drawImage(ImageReader(b),0,0,PW,PH)
    for (x0,y0,x1,y1),u in LINKS.get(k+1,[]):
        c.linkURL(u,(x0*sc,PH-y1*sc,x1*sc,PH-y0*sc),relative=0)
    c.showPage()
c.save()
for k,p in enumerate(pages): p.save(f'/home/claude/pdf/p{k+1:02d}.png')
print('ok',len(pages))
