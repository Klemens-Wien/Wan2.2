import os, subprocess, urllib.request, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

S = "/tmp/claude-0/s/573646001613/scratchpad"
OUT = "/home/user/Wan2.2/shop_videos"
W, H = 1080, 1920
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
def inter(w): return f"/usr/share/fonts/opentype/inter/Inter-{w}.otf"
CDN = "https://cdn.shopify.com/s/files/1/1078/5741/2436/files/"

PRODUCTS = [
 dict(slug="duftkerze-sojawachs", title="Duftkerze aus Sojawachs", price="14,90 €",
  imgs=["S7c64454e36bb4196b6567095908719b34.webp","S9951994a611c46df8d95f1ab1f08295bE.webp","S7a006564cdf24c45be8a3a6932edd904b.webp","S758aa92399844d1a856793b3311691e3U.webp"],
  lines=["Streichholz an.\nLicht aus.\nDurchatmen.","Handgegossen\naus Sojawachs","Zehn Düfte –\nvon Lavendel bis Weißer Tee","Ab 2 Artikeln\n15 % sparen"]),
 dict(slug="lotus-raeucherbrunnen", title="Lotus-Räucherbrunnen", price="19,90 €",
  imgs=["S1d78e0c4505d4580a7ba68b64d18ef60p.webp","S7a3ea731279444dba77ac1357292c677G.webp","Se659e3496018435e9582938fe663811bi.webp","S2b94d8d4ab3f4cfc96bd28aca99dc11cH.webp"],
  lines=["Rauch, der fließt\nwie ein Wasserfall","Über die Blätter\nder Lotusblüte","Glasierte Keramik\nin Tiefschwarz","Licht dimmen.\nFünf Minuten zusehen."]),
 dict(slug="raumduft-duftstaebchen", title="Raumduft mit Duftstäbchen", price="17,90 €",
  imgs=["S2a960a3bba7b491bac8d5e5f22a47bbbf.webp","Sffe2e3f435dc478f89b28f51e2c154fej.webp","S0d4ab41055374ef4b3f560e72f645b83K.webp","S9f2e991d447d4056b49ee4f21c6cbd33m.webp"],
  lines=["Ein stiller Begleiter\nfür dein Zuhause","Ohne Strom.\nOhne Flamme.","Jasmin · Lavendel\nGrand Hotel · Orient","Schwarzer Glasflakon\nmit Duftblüten"]),
 dict(slug="gua-sha-set", title="Gua-Sha-Set, 4-teilig", price="17,90 €",
  imgs=["S37028a48cf3d421cb0d595c351253f38P.webp","S5fcc0d6f30f24e57adadc7bd21f298e6x.webp","Sbb175a02e05b4dd7b9d1f254a14735d3D.webp","S3c2b904d8d80452fbf41e2bfa7ee2894h.webp"],
  lines=["Dein tägliches\nGesichtsritual","Roller, Stein\n& Kühlelemente","Gekühlt angewendet\nerfrischt es die Haut","Von der Mitte\nsanft nach außen"]),
]

def fetch(name):
    p = f"{S}/imgs/{name}"
    if not os.path.exists(p):
        req = urllib.request.Request(CDN+name, headers={"User-Agent":"Mozilla/5.0"})
        data=urllib.request.urlopen(req, timeout=60).read(); open(p,"wb").write(data)
    return Image.open(p).convert("RGB")

def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0,0,*img.size], r, fill=255)
    return m

def ctext(d, y, text, font, fill, spacing=18):
    bb = d.multiline_textbbox((0,0), text, font=font, spacing=spacing, align="center")
    d.multiline_text(((W-(bb[2]-bb[0]))//2, y), text, font=font, fill=fill, spacing=spacing, align="center")
    return y + bb[3]-bb[1]

def slide(img, line, final=None):
    bg = img.copy().resize((H, H)).crop(((H-W)//2, 0, (H-W)//2+W, H)).filter(ImageFilter.GaussianBlur(60))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    c = Image.new("RGB",(W,H)); c.paste(bg)
    d = ImageDraw.Draw(c, "RGBA")
    d.text((W//2, 120), "VERMONT", font=ImageFont.truetype(inter("Medium"), 34), fill=(255,255,255,200), anchor="mm")
    s = 920
    p = img.copy(); p.thumbnail((s, s)); 
    x, y = (W-p.width)//2, 330 + (s-p.height)//2
    sh = Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([x+10,y+24,x+p.width+10,y+p.height+24],40,fill=(0,0,0,150))
    c.paste(Image.new("RGB",(W,H)), (0,0), sh.filter(ImageFilter.GaussianBlur(30)).split()[3])
    c.paste(p, (x, y), rounded(p, 40))
    d = ImageDraw.Draw(c, "RGBA")
    if final:
        t, price = final
        y0 = ctext(d, 1340, t, ImageFont.truetype(SERIF, 64), (255,255,255))
        d.text((W//2, y0+90), price, font=ImageFont.truetype(inter("SemiBold"), 80), fill=(240,220,180), anchor="mm")
        d.rounded_rectangle([W//2-260, y0+190, W//2+260, y0+300], 55, fill=(240,220,180))
        d.text((W//2, y0+245), "Jetzt im Shop", font=ImageFont.truetype(inter("SemiBold"), 46), fill=(30,25,20), anchor="mm")
    else:
        ctext(d, 1400, line, ImageFont.truetype(SERIF, 70), (255,255,255), spacing=24)
    return c

DUR, FADE, FPS = 3.6, 0.6, 30
for pr in PRODUCTS:
    imgs = [fetch(n) for n in pr["imgs"]]
    paths = []
    for i, (im, ln) in enumerate(zip(imgs, pr["lines"])):
        f = f"{S}/work/{pr['slug']}_{i}.png"; slide(im, ln).save(f); paths.append(f)
    f = f"{S}/work/{pr['slug']}_end.png"; slide(imgs[0], None, (pr["title"], pr["price"])).save(f); paths.append(f)
    durs = [DUR]*(len(paths)-1) + [DUR+0.8]
    inputs, filt = [], []
    for i,(p,dur) in enumerate(zip(paths,durs)):
        n = int(dur*FPS)
        zin = i % 2 == 0
        z = f"'1+0.07*on/{n}'" if zin else f"'1.07-0.07*on/{n}'"
        inputs += ["-loop","1","-t",str(dur),"-i",p]
        filt.append(f"[{i}:v]scale=2160:3840,zoompan=z={z}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p[v{i}]")
    last, off = "v0", 0
    for i in range(1,len(paths)):
        off += durs[i-1]-FADE
        filt.append(f"[{last}][v{i}]xfade=transition=fade:duration={FADE}:offset={off:.2f}[x{i}]"); last=f"x{i}"
    total = sum(durs)-FADE*(len(paths)-1)
    filt.append(f"[{last}]fade=t=in:st=0:d=0.4,fade=t=out:st={total-0.5:.2f}:d=0.5[out]")
    out = f"{OUT}/{pr['slug']}.mp4"
    cmd = ["ffmpeg","-y","-loglevel","error",*inputs,"-f","lavfi","-t",str(total),"-i","anullsrc=r=44100:cl=stereo",
           "-filter_complex",";".join(filt),"-map","[out]","-map",f"{len(paths)}:a","-c:v","libx264","-preset","medium","-crf","20",
           "-c:a","aac","-shortest","-movflags","+faststart",out]
    subprocess.run(cmd, check=True); print("ok", out, round(total,1), "s")
