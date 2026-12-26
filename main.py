"""Eight arms, one ramen pot: an octopus chef runs the whole kitchen.
PIL only, offline, no text in the picture."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

S = 2
W = 1024 * S
def p(x, y): return (x * S, y * S)
def box(x0, y0, x1, y1): return [x0 * S, y0 * S, x1 * S, y1 * S]

SKIN = (238, 116, 96); SKIN_D = (198, 82, 70); SKIN_L = (252, 160, 138)

def arm(d, pts, width=34):
    """Smooth tentacle through pts (quadratic-ish sampling) with suckers."""
    # Catmull-Rom through the control points so tentacles bend, not kink
    ext = [pts[0]] + list(pts) + [pts[-1]]
    curve = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i], ext[i+1], ext[i+2], ext[i+3]
        for t in range(20):
            u = t / 20; u2, u3 = u*u, u*u*u
            curve.append(tuple(
                0.5*((2*p1[k]) + (-p0[k]+p2[k])*u + (2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*u2
                     + (-p0[k]+3*p1[k]-3*p2[k]+p3[k])*u3) for k in (0, 1)))
    curve.append(pts[-1])
    d.line([p(*q) for q in curve], fill=SKIN_D, width=int(width*1.18)*S, joint="curve")
    d.line([p(*q) for q in curve], fill=SKIN, width=width*S, joint="curve")
    for q in curve[::9]:
        d.ellipse(box(q[0]-6, q[1]-6, q[0]+6, q[1]+6), fill=SKIN_L)
    return curve[-1]

def bowl(d, cx, cy, r, broth=(246, 196, 110)):
    d.pieslice(box(cx-r, cy-r*0.72, cx+r, cy+r*0.78), start=0, end=180, fill=(58, 74, 110), outline=(36, 48, 76), width=5*S)
    d.ellipse(box(cx-r, cy-r*0.34, cx+r, cy+r*0.34), fill=broth, outline=(36, 48, 76), width=5*S)
    for i in range(5):  # noodle swirls
        a = i * 1.26
        d.arc(box(cx-24+18*math.cos(a), cy-13+8*math.sin(a), cx+24+18*math.cos(a), cy+13+8*math.sin(a)),
              start=0, end=300, fill=(252, 226, 150), width=5*S)
    d.ellipse(box(cx+r*0.34, cy-16, cx+r*0.34+30, cy+8), fill=(255, 248, 232))  # egg
    d.ellipse(box(cx+r*0.34+9, cy-9, cx+r*0.34+23, cy+3), fill=(248, 164, 52))
    for i in range(7):  # scallions
        x, y = cx - r*0.6 + i*r*0.17, cy - 8 + (i % 3) * 9
        d.ellipse(box(x, y, x+11, y+8), outline=(84, 168, 92), width=4*S)

def steam(d, cx, cy, scale=1.0, alpha=74):
    # soft stacked puffs (drawn on the RGBA overlay, low alpha) read as steam
    for k in range(3):
        for t in range(6):
            u = t / 5
            x = cx + (k-1)*46*scale + 20*scale*math.sin(u*4.4 + k*2.1)
            y = cy - u*150*scale
            r = (13 + 11*u) * scale
            d.ellipse(box(x-r, y-r*0.72, x+r, y+r*0.72),
                      fill=(255, 252, 246, int(alpha*(1-u*0.55))))

def main():
    random.seed(9180)
    img = Image.new("RGB", (W, W), (74, 44, 40))
    d = ImageDraw.Draw(img, "RGBA")
    # warm kitchen wall + wooden slats
    for y in range(0, 700, 8):
        t = y / 700
        d.rectangle(box(0, y, 1024, y+8), fill=(int(122-34*t), int(72-22*t), int(54-14*t)))
    for x in range(0, 1024, 86):
        d.line([p(x, 0), p(x, 700)], fill=(70, 42, 34, 130), width=5*S)
    # noren curtain strips at top (plain, no characters)
    for i, x in enumerate(range(36, 1024, 164)):
        d.rectangle(box(x, 0, x+132, 128), fill=(52, 84, 118) if i % 2 else (64, 98, 134))
        d.ellipse(box(x+38, 34, x+94, 90), outline=(238, 226, 200), width=6*S)
    d.rectangle(box(0, 122, 1024, 140), fill=(96, 60, 38))
    # paper lanterns, warm glow (no text)
    for cx in (128, 896):
        d.line([p(cx, 140), p(cx, 196)], fill=(40, 26, 22), width=5*S)
        glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse(box(cx-130, 150, cx+130, 410), fill=(255, 190, 96, 90))
        img.paste(Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(38*S))).convert("RGB"), (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse(box(cx-62, 196, cx+62, 356), fill=(248, 168, 84), outline=(176, 96, 48), width=5*S)
        for yy in range(222, 350, 26):
            d.arc(box(cx-62, yy-16, cx+62, yy+16), start=0, end=180, fill=(206, 120, 58), width=4*S)
        d.rectangle(box(cx-24, 184, cx+24, 202), fill=(70, 44, 32))
        d.rectangle(box(cx-24, 350, cx+24, 368), fill=(70, 44, 32))
        d.line([p(cx, 368), p(cx, 402)], fill=(196, 70, 58), width=6*S)
    # shelf with jars/bowls behind
    d.rectangle(box(56, 452, 330, 470), fill=(96, 60, 38))
    for i, (x, c) in enumerate([(84,(220,120,80)), (150,(120,170,140)), (216,(236,200,130)), (278,(180,110,140))]):
        d.rounded_rectangle(box(x, 392, x+42, 452), radius=8*S, fill=c, outline=(60,40,30), width=4*S)
        d.rectangle(box(x+6, 380, x+36, 394), fill=(80, 52, 36))
    d.rectangle(box(694, 452, 968, 470), fill=(96, 60, 38))
    for x in (716, 790, 864):
        bowl(d, x+30, 424, 34)

    # counter: deep wooden top surface in perspective, front below y=884
    d.rectangle(box(0, 884, 1024, 1024), fill=(96, 58, 36))
    d.rectangle(box(0, 716, 1024, 884), fill=(146, 94, 56))
    for x in range(-40, 1100, 120):
        d.line([p(x, 716), p(x-56, 884)], fill=(118, 74, 44, 170), width=5*S)
    for y in (764, 820):
        d.line([p(0, y), p(1024, y)], fill=(118, 74, 44, 120), width=4*S)
    d.rectangle(box(0, 716, 1024, 732), fill=(190, 134, 80))
    d.rectangle(box(0, 876, 1024, 892), fill=(76, 46, 28))

    # big ramen pot, centre-left on a burner
    px, py = 330, 716
    d.ellipse(box(px-168, py-16, px+168, py+30), fill=(44, 40, 44))          # burner
    for i in range(9):  # blue flames
        x = px - 130 + i * 32
        d.polygon([p(x, py+2), p(x+13, py-34-(i%3)*8), p(x+26, py+2)], fill=(96, 170, 250, 220))
    d.rounded_rectangle(box(px-172, py-196, px+172, py+6), radius=26*S, fill=(96, 104, 116), outline=(54, 60, 70), width=6*S)
    d.rectangle(box(px-172, py-196, px+172, py-160), fill=(128, 138, 152))
    d.ellipse(box(px-172, py-232, px+172, py-150), fill=(250, 206, 126), outline=(54, 60, 70), width=6*S)  # broth
    for i in range(7):  # bubbling noodles in pot
        a = i * 0.9
        cx, cy = px + 96*math.cos(a), py-191 + 20*math.sin(a)
        d.arc(box(cx-36, cy-14, cx+36, cy+14), start=0, end=320, fill=(254, 232, 160), width=7*S)
    for sx in (-196, 196):  # pot handles
        d.arc(box(px+sx-34, py-168, px+sx+34, py-96), start=90 if sx < 0 else 270,
              end=270 if sx < 0 else 90, fill=(54, 60, 70), width=13*S)
    steam(d, px, py-238, 1.05, 88)

    # ---- octopus chef, centre-right behind counter ----
    ox, oy = 660, 470
    # back arms first (jobs 5-8 spread wide)
    arm(d, [(ox-70, oy+120), (ox-250, oy+60), (ox-330, oy-40)], 30)      # to shelf jars
    arm(d, [(ox+80, oy+110), (ox+250, oy+40), (ox+322, oy-70)], 30)      # to stacked bowls
    arm(d, [(ox-90, oy+170), (ox-280, oy+220), (ox-360, oy+170)], 30)    # toward pot side
    arm(d, [(ox+90, oy+170), (ox+240, oy+238), (ox+288, oy+196)], 30)    # to counter bell
    # body / head
    d.ellipse(box(ox-138, oy-190, ox+138, oy+170), fill=SKIN, outline=SKIN_D, width=6*S)
    d.ellipse(box(ox-104, oy-168, ox-8, oy-64), fill=SKIN_L)             # sheen
    for i in range(10):  # spots
        a = i * 2.4
        x, y = ox + 96*math.cos(a), oy - 40 + 110*math.sin(a)
        if y < oy - 96: continue
        d.ellipse(box(x-9, y-7, x+9, y+7), fill=(246, 140, 118))
    # chef coat front
    d.polygon([p(ox-104, oy+62), p(ox+104, oy+62), p(ox+128, oy+250), p(ox-128, oy+250)], fill=(250, 246, 238), outline=(196, 186, 170))
    d.line([p(ox, oy+66), p(ox, oy+248)], fill=(196, 186, 170), width=5*S)
    for yy in (104, 150, 196):
        d.ellipse(box(ox-26, oy+yy-8, ox-10, oy+yy+8), fill=(120, 110, 100))
        d.ellipse(box(ox+10, oy+yy-8, ox+26, oy+yy+8), fill=(120, 110, 100))
    d.polygon([p(ox-58, oy+40), p(ox+58, oy+40), p(ox, oy+96)], fill=(206, 70, 60))  # neckerchief
    # hachimaki headband with knot + tails
    d.pieslice(box(ox-142, oy-196, ox+142, oy-40), start=180, end=360, fill=(250, 246, 238))
    d.rectangle(box(ox-140, oy-128, ox+140, oy-84), fill=(250, 246, 238), outline=(206, 70, 60), width=5*S)
    d.ellipse(box(ox-30, oy-122, ox+30, oy-90), fill=(206, 70, 60))       # plain red disc
    d.polygon([p(ox+128, oy-118), p(ox+196, oy-150), p(ox+188, oy-96), p(ox+132, oy-92)], fill=(250, 246, 238), outline=(206, 70, 60))
    d.polygon([p(ox+130, oy-96), p(ox+202, oy-84), p(ox+176, oy-38), p(ox+128, oy-66)], fill=(240, 234, 222), outline=(206, 70, 60))
    # busy happy face: raised brows, wide eyes, open grin, blush
    d.arc(box(ox-84, oy-84, ox-28, oy-44), start=200, end=340, fill=(70, 36, 32), width=8*S)
    d.arc(box(ox+28, oy-84, ox+84, oy-44), start=200, end=340, fill=(70, 36, 32), width=8*S)
    for cx in (ox-56, ox+56):
        d.ellipse(box(cx-19, oy-62, cx+19, oy-16), fill=(255, 252, 248))
        d.ellipse(box(cx-10, oy-50, cx+10, oy-24), fill=(44, 30, 34))
        d.ellipse(box(cx+1, oy-47, cx+9, oy-37), fill=(255, 255, 255))
    d.pieslice(box(ox-38, oy-22, ox+38, oy+42), start=0, end=180, fill=(120, 44, 40), outline=(80, 30, 30), width=4*S)
    d.pieslice(box(ox-22, oy+8, ox+22, oy+42), start=0, end=180, fill=(240, 130, 130))
    for cx in (ox-104, ox+104):
        d.ellipse(box(cx-24, oy-26, cx+24, oy+4), fill=(250, 150, 140, 170))

    # front arms with their jobs
    # 1: ladle scooping broth from pot
    tip = arm(d, [(ox-96, oy+150), (ox-240, oy+120), (px+128, py-216)], 32)
    d.line([p(*tip), p(px+66, py-252)], fill=(150, 104, 62), width=11*S)
    d.ellipse(box(px+22, py-282, px+96, py-238), fill=(170, 178, 190), outline=(90, 98, 110), width=5*S)
    d.ellipse(box(px+34, py-272, px+84, py-248), fill=(250, 206, 126))
    # 2: lifting a bundle of noodles high with chopsticks
    tip = arm(d, [(ox-60, oy+190), (ox-190, oy+250), (ox-268, oy+150)], 32)
    d.line([p(*tip), p(ox-330, oy+44)], fill=(120, 76, 42), width=8*S)
    d.line([p(tip[0]+14, tip[1]+8), p(ox-306, oy+40)], fill=(120, 76, 42), width=8*S)
    for i in range(7):  # dangling noodle strands
        x = ox - 336 + i * 9
        pts = [(x + 7*math.sin(t*0.9+i), oy+52 + t*17) for t in range(9)]
        d.line([p(*q) for q in pts], fill=(254, 232, 160), width=6*S, joint="curve")
    # 3: holding a finished bowl out to serve (right)
    tip = arm(d, [(ox+100, oy+150), (ox+226, oy+196), (ox+272, oy+128)], 32)
    bowl(d, ox+274, oy+104, 60)
    steam(d, ox+274, oy+62, 0.5, 130)
    # 4: sprinkling scallions over a bowl on the counter
    tip = arm(d, [(ox+40, oy+220), (ox+150, oy+292), (ox+196, oy+238)], 30)
    for i in range(9):
        x, y = ox+168+random.uniform(0, 62), oy+252+random.uniform(0, 44)
        d.ellipse(box(x, y, x+12, y+9), outline=(84, 168, 92), width=4*S)
    # jobs at the ends of back arms: egg, towel, bell, extra bowl stack
    d.ellipse(box(ox-352, oy-84, ox-310, oy-34), fill=(255, 248, 232), outline=(210, 190, 160), width=4*S)  # egg held
    d.polygon([p(ox+272, oy-96), p(ox+328, oy-70), p(ox+310, oy+6), p(ox+264, oy-22)], fill=(240, 244, 248), outline=(170, 190, 205))  # towel
    for i in range(3):
        d.line([p(ox+274, oy-58+i*22), p(ox+316, oy-44+i*22)], fill=(120, 170, 205), width=5*S)
    # service bell under right-back arm tip
    bx, by = ox+288, oy+216
    d.pieslice(box(bx-40, by-42, bx+40, by+30), start=180, end=360, fill=(236, 196, 96), outline=(170, 130, 52), width=5*S)
    d.ellipse(box(bx-48, by+16, bx+48, by+34), fill=(120, 84, 44))
    d.ellipse(box(bx-8, by-56, bx+8, by-40), fill=(170, 130, 52))
    for a in (-50, -18, 18, 50):  # ding marks
        d.arc(box(bx-58, by-66, bx+58, by+40), start=270+a-12, end=270+a+12, fill=(255, 226, 150), width=5*S)

    # bowls + ingredients along the counter front
    bowl(d, 138, 806, 78); steam(d, 138, 750, 0.55, 120)
    bowl(d, 884, 812, 72)
    bowl(d, 500, 856, 88); steam(d, 500, 792, 0.6, 120)
    # egg tray + scallion bunch + chili jar
    d.rounded_rectangle(box(252, 792, 404, 838), radius=10*S, fill=(150, 110, 74), outline=(100, 70, 44), width=4*S)
    for i in range(5):
        d.ellipse(box(264+i*29, 772, 264+i*29+25, 808), fill=(255, 248, 232), outline=(210, 190, 160), width=3*S)
    for i in range(6):
        d.line([p(700+i*10, 852), p(680+i*15, 772)], fill=(84, 168, 92), width=9*S)
    d.rounded_rectangle(box(946, 786, 1002, 862), radius=10*S, fill=(206, 70, 54), outline=(140, 44, 36), width=4*S)
    d.rectangle(box(952, 768, 996, 790), fill=(70, 44, 32))
    # warm vignette
    vig = Image.new("L", (W, W), 0)
    ImageDraw.Draw(vig).ellipse(box(-240, -240, 1264, 1264), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(80*S))
    img = Image.composite(img, Image.new("RGB", (W, W), (52, 28, 24)), vig)
    img = img.resize((1024, 1024), Image.LANCZOS)
    out = "/output/entry.png" if os.path.isdir("/output") else "output/entry.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, optimize=True)
    print(out)

if __name__ == "__main__":
    main()
