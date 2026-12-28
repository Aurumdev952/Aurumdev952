"""The cards. Each function returns one self-contained SVG. Without animation, each shows its final state."""
import json
import math
import random
from dataclasses import dataclass
from datetime import date, timedelta
from html import escape
from pathlib import Path

from .type import measure, text


@dataclass(frozen=True)
class Alloy:
    field: str
    light: str
    deep: str
    ink: str
    name: str


YELLOW = Alloy("#f0b90b", "#ffe48f", "#a86f00", "#16120a", "yellow gold")
ROSE = Alloy("#e8977a", "#ffd6c6", "#9c4a33", "#1a100c", "rose gold")
GREEN = Alloy("#c0cc4e", "#edf4a9", "#6f7c22", "#11140a", "green gold")

PAPER = "#f6efdf"
MUTED = "#b3a88f"


def svg(w, h, title, css, body, bg, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(title)}</title><style>{css}"
        "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f'<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="14"/></clipPath>{defs}</defs>'
        f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</g></svg>\n'
    )


def odometer(n, x, y, size, fill, weight=800, width=118):
    """A number whose digits roll up into place."""
    out, step = [], size * 1.1
    for i, ch in enumerate(f"{n:,}"):
        w = measure(ch, size, weight, width)
        if ch == ",":
            out.append(text(ch, x, y, size, fill, weight, width))
        else:
            strip = "".join(text(str(d), x, y - d * step, size, fill, weight, width) for d in range(int(ch) + 1))
            clip = f"d{int(x)}_{int(y)}"
            out.append(f'<clipPath id="{clip}"><rect x="{x - 2:.1f}" y="{y - size * .82:.1f}" width="{w + 4:.1f}" height="{size:.1f}"/></clipPath>'
                       f'<g clip-path="url(#{clip})"><g class="roll" style="transform:translateY({int(ch) * step:.1f}px);animation-delay:{i * .12:.2f}s">{strip}</g></g>')
        x += w
    return "".join(out)


ROLL = "@keyframes roll{from{transform:translateY(0)}}.roll{animation:roll 1.6s cubic-bezier(.16,1,.3,1) backwards}"


def hero(a, name, lines, title):
    cx, cy = 632, 210
    shells = [(2, 46), (8, 76), (18, 106), (32, 136), (18, 166), (1, 194)]
    css = ("@keyframes spin{to{transform:rotate(360deg)}}@keyframes sheen{0%,20%{transform:translateX(-500px)}80%,to{transform:translateX(1100px)}}"
           f".s{{transform-origin:{cx}px {cy}px;animation:spin linear infinite}}.sheen{{animation:sheen 9s ease-in-out infinite}}"
           f"@keyframes beat{{50%{{transform:scale(1.07)}}}}.n{{transform-origin:{cx}px {cy}px;animation:beat 3s ease-in-out infinite}}")
    atom = []
    for i, (count, r) in enumerate(shells):
        outer = i == 5
        dots = "".join(
            f'<circle cx="{cx + r * math.cos(t):.1f}" cy="{cy + r * math.sin(t):.1f}" r="{11 if outer else 4.6}"/>'
            for t in (2 * math.pi * k / count - .7 for k in range(count)))
        way = ";animation-direction:reverse" if i % 2 else ""
        atom.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{a.ink}" stroke-width="1.5" opacity=".45"/>'
                    f'<g class="s" fill="{a.ink}" style="animation-duration:{[9, 22, 38, 60, 44, 14][i]}s{way}">{dots}</g>')
    body = (
        f'<g class="sheen" style="transform:translateX(-500px)"><path d="M0 0h120l-170 420h-120zM160 0h26l-170 420h-26z" fill="{a.light}" opacity=".75"/></g>'
        + "".join(atom)
        + f'<g class="n"><circle cx="{cx}" cy="{cy}" r="29" fill="{a.ink}"/>{text("79", cx, cy + 9, 25, a.field, 800, 100, "middle")}</g>'
        + text("Au", 28, 226, 262, a.ink, 850, 112)
        + text(name, 38, 298, 46, a.ink, 800, 118)
        + "".join(text(s, 39, 336 + 29 * i, 22, a.ink, 550) for i, s in enumerate(lines)))
    return svg(840, 420, title, css, body, a.field)


def _streak(days):
    best = run = 0
    for v in days.values():
        run = run + 1 if v else 0
        best = max(best, run)
    return best


def skyline(a, days, label, years, title):
    """Every day is a gold bar. Weeks run left to right, weekdays run front to back."""
    keys = sorted(days)[-364:]
    window = {k: days[k] for k in keys}
    first = date.fromisoformat(keys[0])
    start = first - timedelta((first.weekday() + 1) % 7)
    weeks = (date.fromisoformat(keys[-1]) - start).days // 7 + 1
    ux = min(700 / weeks, 34)
    u, v = (ux, ux * .17), (-ux * .5, ux * .52 if weeks > 30 else ux * .4)
    ox = 420 - (weeks * u[0] + 7 * v[0]) / 2
    oy = 392 - weeks * u[1] - 7 * v[1]
    top = max(window.values())
    css = (ROLL + "@keyframes rise{from{transform:scaleY(0)}}.b{transform-box:fill-box;transform-origin:bottom;animation:rise .9s cubic-bezier(.16,1,.3,1) backwards}"
           f"@keyframes glint{{0%,12%,to{{fill:{a.field}}}5%{{fill:#fff8dc}}}}.t{{fill:{a.field};animation:glint 7s linear infinite}}")
    bars = []
    for i in range(weeks):
        for j in range(7):
            n = window.get(str(start + timedelta(i * 7 + j)))
            if n is None:
                continue
            g = .78
            x, y = ox + i * u[0] + j * v[0], oy + i * u[1] + j * v[1]
            h = 0 if n == 0 else 4 + 150 * math.sqrt(n / top)
            p = [(x, y - h), (x + u[0] * g, y + u[1] * g - h), (x + (u[0] + v[0]) * g, y + (u[1] + v[1]) * g - h), (x + v[0] * g, y + v[1] * g - h)]
            quad = lambda *q: "M" + "L".join(f"{c:.1f} {d:.1f}" for c, d in q) + "z"
            if n == 0:
                bars.append(f'<path fill="{a.deep}" opacity=".28" d="{quad(*p)}"/>')
                continue
            low = lambda q: (q[0], q[1] + h)
            t = 1.4 * i / weeks
            bars.append(f'<g class="b" style="animation-delay:{t:.2f}s"><path fill="{a.deep}" d="{quad(p[3], p[2], low(p[2]), low(p[3]))}"/>'
                        f'<path fill="{a.ink}" d="{quad(p[2], p[1], low(p[1]), low(p[2]))}"/><path fill="{a.deep}" opacity=".55" d="{quad(p[2], p[1], low(p[1]), low(p[2]))}"/>'
                        f'<path class="t" style="animation-delay:{3 + 5 * i / weeks:.2f}s" d="{quad(*p)}"/></g>')
    head = odometer(sum(window.values()), 36, 92, 74, a.field) + text(label, 39, 126, 21, PAPER, 500)
    if years:
        peak = max(years.values())
        for k, (y, n) in enumerate(years.items()):
            x, h = 592 + k * 46, 3 + 62 * n / peak
            head += (f'<rect class="b" style="animation-delay:{.15 * k:.2f}s" x="{x}" y="{102 - h:.1f}" width="34" height="{h:.1f}" fill="{a.field}"/>'
                     + text(y, x + 17, 124, 15, MUTED, 500, 100, "middle"))
    best = max(window, key=window.get)
    facts = [(f"{window[best]:,}", "on " + date.fromisoformat(best).strftime("%-d %B %Y")),
             (str(_streak(window)), "days in the longest streak"),
             (f"{sum(1 for n in window.values() if n)} of {len(window)}", "days active")]
    foot = "".join(text(n, 39 + 270 * k, 456, 32, a.field, 800, 112) + text(s, 39 + 270 * k, 482, 17, PAPER) for k, (n, s) in enumerate(facts))
    note = text("Bar height follows the square root of the day's count.", 39, 516, 14, MUTED)
    return svg(840, 538, title, css, head + "".join(bars) + foot + note, a.ink)


def assay(a, languages, label, title):
    """Language mix as one cast bar, cut to size."""
    shades = [a.field, a.light, a.deep, PAPER, "#8d8267", "#5a523f"]
    total = sum(p for _, p in languages)
    css = "@keyframes cast{from{transform:scaleX(0)}}.c{transform-origin:39px 0;animation:cast 1.8s cubic-bezier(.16,1,.3,1) backwards}"
    body, x = text(label, 39, 52, 24, PAPER, 700, 108), 39.0
    bar = ""
    for (_, pct), shade in zip(languages, shades):
        w = 762 * pct / total
        bar += f'<rect x="{x:.1f}" y="76" width="{max(w - 3, 1):.1f}" height="58" fill="{shade}"/>'
        x += w
    body += f'<g class="c">{bar}</g>'
    for k, ((name, pct), shade) in enumerate(zip(languages, shades)):
        cx, cy = 39 + 262 * (k % 3), 176 + 42 * (k // 3)
        body += (f'<rect x="{cx}" y="{cy - 15}" width="17" height="17" fill="{shade}"/>' + text(name, cx + 27, cy, 20, PAPER, 600)
                 + text(f"{pct:g}%", cx + 235, cy, 20, MUTED, 500, 100, "end"))
    return svg(840, 246, title, css, body, a.ink)


# Logo outlines on a 24 by 24 grid, from Simple Icons (CC0).
ICONS = json.loads(Path(__file__).with_name("icons.json").read_text())

BENCH = [
    "typescript Ts TypeScript,rust Rs Rust,python Py Python,openjdk Jv Java,kotlin Kt Kotlin,go Go Go,cplusplus C C and C++,gnubash Sh Bash",
    "springboot Sb Spring Boot,nestjs Ne NestJS,nextdotjs Nx Next.js,react Re React,fastify Fy Fastify,express Ex Express,flask Fl Flask,tailwindcss Tw Tailwind",
    "postgresql Pg PostgreSQL,redis Rd Redis,mongodb Mg MongoDB,apachekafka Kf Kafka,rabbitmq Rq RabbitMQ,graphql Gq GraphQL,trpc Tr tRPC,mqtt Mq MQTT",
    "docker Dk Docker,kubernetes K8 Kubernetes,prometheus Pm Prometheus,grafana Gf Grafana,nginx Ng Nginx,amazonwebservices Aw AWS,ubuntu Ub Ubuntu,git Gt Git",
    "pytorch Pt PyTorch,claude Cl Claude,huggingface Hf Hugging Face,bun Bn Bun,vite Vt Vite,figma Fg Figma,godotengine Gd Godot,arduino Ar Arduino",
]


def bench(a, title):
    """The tools as a periodic table. Logos engrave themselves, then a wave flips each tile to its symbol and back."""
    skins = [(a.field, a.ink), (a.light, a.ink), (a.deep, "#fff"), ("#2e281b", a.field), (PAPER, a.ink)]
    css = ("@keyframes set{from{opacity:0;transform:translateY(-26px)}}.e{animation:set .6s cubic-bezier(.16,1,.3,1) backwards}"
           "@keyframes engrave{0%{stroke-dashoffset:100;fill-opacity:0}65%{stroke-dashoffset:0;fill-opacity:0}to{stroke-dashoffset:0;fill-opacity:1}}"
           ".l{stroke-width:.45;stroke-dasharray:100;animation:engrave 2.2s ease-out backwards}"
           "@keyframes front{0%,to{transform:none}3%,17%{transform:scaleX(0)}20%{transform:none}}"
           "@keyframes back{0%,3%{transform:scaleX(0)}6%,14%{transform:none}17%,to{transform:scaleX(0)}}"
           ".f,.k{transform-box:fill-box;transform-origin:center;animation:front 11s ease-in-out infinite}.k{transform:scaleX(0);animation-name:back}")
    body = ""
    for r, row in enumerate(BENCH):
        fill, ink = skins[r]
        for c, item in enumerate(row.split(",")):
            icon, sym, name = item.split(" ", 2)
            x, y = 14 + c * 102, 14 + r * 114
            size = min(14, 14 * 84 / measure(name, 14, 600, 88))
            start, wave = .05 * (r * 2 + c), 4.5 + .28 * (r + c)
            body += (f'<g class="e" style="animation-delay:{start:.2f}s">'
                     f'<g class="f" style="animation-delay:{wave:.2f}s"><rect x="{x}" y="{y}" width="98" height="110" fill="{fill}"/>'
                     f'<g transform="translate({x + 24} {y + 20}) scale(2.1)"><path class="l" pathLength="100" style="animation-delay:{start + .3:.2f}s" fill="{ink}" stroke="{ink}" d="{ICONS[icon]}"/></g>'
                     + text(name, x + 49, y + 97, size, ink, 600, 88, "middle") + "</g>"
                     f'<g class="k" style="animation-delay:{wave:.2f}s"><rect x="{x}" y="{y}" width="98" height="110" fill="{ink}"/>'
                     + text(sym, x + 49, y + 73, 52, fill, 850, 104, "middle") + "</g></g>")
    return svg(840, 594, title, css, body, a.ink)


# Project cards. Each motif acts out what the project does, inside a 412 by 124 stage.

def _cells(a):
    rnd = random.Random(7)
    lizard = ["....11......", "...1111..11.", ".1.1111.1..1", "..111111...1", "...1111....1", "..111111..1.", ".1..1111.1..", "......111..."]
    out = ""
    for r, row in enumerate(lizard):
        for c, on in enumerate(row):
            if on == "1":
                d = math.hypot(c - 4.5, r - 3.5) * .22
                out += f'<rect class="m" style="animation-delay:{d:.2f}s" x="{122 + c * 14}" y="{8 + r * 14}" width="12" height="12" fill="{rnd.choice([a.field, a.light, a.deep])}"/>'
    return out, "@keyframes grow{0%{transform:scale(0)}18%,78%{transform:none}92%,to{transform:scale(0)}}.m{transform-box:fill-box;transform-origin:center;animation:grow 7s infinite backwards}"


def _galaxy(a):
    rnd = random.Random(79)
    stars = ""
    for k in range(150):
        arm, d = k % 3, rnd.random() ** .7
        t = arm * 2.094 + d * 4.2 + rnd.gauss(0, .16)
        stars += f'<circle cx="{150 * d * math.cos(t):.1f}" cy="{150 * d * math.sin(t):.1f}" r="{rnd.choice([1.6, 2.2, 3.4])}" fill="{rnd.choice([a.field, a.light, PAPER])}"/>'
    return (f'<g transform="translate(206 62) scale(1 .4)"><g class="m">{stars}</g><circle r="11" fill="{a.light}"/></g>',
            "@keyframes turn{to{transform:rotate(360deg)}}.m{animation:turn 40s linear infinite}")


def _trail(a):
    d = "M28 104C90 104 84 40 150 40S214 96 268 96S318 26 384 26"
    return (f'<path d="{d}" fill="none" stroke="{a.deep}" stroke-width="3" stroke-dasharray="1 11" stroke-linecap="round"/>'
            f'<path class="m" pathLength="100" d="{d}" fill="none" stroke="{a.field}" stroke-width="9" stroke-linecap="round" stroke-dasharray="100"/>'
            f'<circle cx="28" cy="104" r="8" fill="{PAPER}"/><circle class="p" cx="384" cy="26" r="10" fill="{a.light}"/>',
            "@keyframes walk{0%{stroke-dashoffset:100}60%,to{stroke-dashoffset:0}}.m{animation:walk 6s ease-in-out infinite}"
            "@keyframes ping{0%,58%{transform:scale(.5)}68%{transform:scale(1.5)}80%,to{transform:none}}.p{transform-box:fill-box;transform-origin:center;animation:ping 6s infinite}")


def _beam(a):
    return (f'<rect x="58" y="50" width="296" height="24" fill="{a.deep}"/><g class="m" style="transform:scaleX(.62)"><rect x="58" y="44" width="296" height="36" fill="{a.field}"/><rect x="58" y="54" width="296" height="16" fill="#fff"/></g>'
            f'<g class="q" style="transform:translateX(184px)"><path d="M46 38h24v-10h12v20h12v28h-12v20h-12v-10h-24z" fill="{a.light}"/></g>'
            + "".join(f'<path fill="{f}" d="M{x} 34h20v16h-20zM{x - 6} 52h32v26h-32zM{x - 4} 78h11v18h-11zM{x + 13} 78h11v18h-11z"/>' for x, f in ((28, PAPER), (364, a.field))),
            "@keyframes push{0%,to{transform:scaleX(.3)}30%{transform:scaleX(.55)}45%{transform:scaleX(.42)}75%{transform:scaleX(.88)}}"
            "@keyframes ride{0%,to{transform:translateX(89px)}30%{transform:translateX(163px)}45%{transform:translateX(124px)}75%{transform:translateX(260px)}}"
            ".m{transform-origin:58px 0;animation:push 6s ease-in-out infinite}.q{animation:ride 6s ease-in-out infinite}")


def _wave(a):
    out = ""
    for k in range(46):
        h = 10 + 74 * abs(math.sin(k * .37) * math.cos(k * .13 + .4))
        out += f'<rect class="m" style="animation-delay:{-(k * 37 % 23) / 10:.1f}s" x="{26 + k * 8}" y="{62 - h / 2:.1f}" width="5" height="{h:.1f}" fill="{a.field if 12 < k < 31 else a.deep}"/>'
    return (out + f'<rect class="p" x="24" y="8" width="3" height="108" fill="{PAPER}"/>',
            "@keyframes hum{50%{transform:scaleY(.55)}}.m{transform-box:fill-box;transform-origin:center;animation:hum 1.5s ease-in-out infinite}"
            "@keyframes play{to{transform:translateX(364px)}}.p{animation:play 7s linear infinite}")


def _pulse(a):
    d = "M0 72H96l12-18 14 18h22l10 16 18-74 18 92 12-34h34l14-16 14 16H412"
    return (f'<path d="{d}" fill="none" stroke="{a.deep}" stroke-width="3"/><path class="m" pathLength="100" d="{d}" fill="none" stroke="{a.field}" stroke-width="6" stroke-linejoin="round" stroke-dasharray="30 100"/>'
            f'<circle class="p" cx="172" cy="14" r="8" fill="{a.light}"/>',
            "@keyframes scan{from{stroke-dashoffset:30}to{stroke-dashoffset:-100}}.m{animation:scan 4s linear infinite}"
            "@keyframes flag{0%,42%{transform:scale(0)}50%{transform:scale(1.5)}60%,90%{transform:none}to{transform:scale(0)}}.p{transform-box:fill-box;transform-origin:center;animation:flag 4s infinite}")


def _glass(a):
    return ("".join(f'<g class="m" style="animation-delay:{-k * .8:.1f}s"><rect x="{84 + k * 64}" y="{22 + k * 10}" width="112" height="58" fill="{f}" opacity=".85"/></g>' for k, f in enumerate((a.deep, a.field, a.light))),
            "@keyframes float{50%{transform:translateY(-12px)}}.m{animation:float 5s ease-in-out infinite}")


def project(a, name, lines, lang, motif):
    art, css = motif(a)
    body = (art + text(name, 24, 164, 27, a.field, 800, 108) + "".join(text(s, 24, 192 + 23 * i, 17, PAPER) for i, s in enumerate(lines))
            + text(lang, 24, 246, 15, MUTED, 600))
    return svg(412, 264, f"{name}. {' '.join(lines)} {lang}.", css, body, a.ink)


def board(a, title):
    """RustRef's one-key arrange: a loose pile of references snaps into a tidy block."""
    tiles = [(0, 0, 150, 190), (154, 0, 220, 116), (154, 120, 106, 70), (264, 120, 110, 70), (378, 0, 120, 190)]
    pile = [(-60, 40, -13), (90, -26, 9), (-120, 30, 17), (70, 44, -21), (52, -10, 8)]
    css = "".join(f"@keyframes k{k}{{0%,18%,to{{transform:translate({x}px,{y}px) rotate({r}deg)}}34%,84%{{transform:none}}}}.k{k}{{transform-box:fill-box;transform-origin:center;animation:k{k} 9s cubic-bezier(.7,0,.2,1) infinite}}"
                  for k, (x, y, r) in enumerate(pile))
    css += "@keyframes key{0%,14%,24%,to{transform:none}18%{transform:translateY(6px)}}.key{animation:key 9s infinite}"
    art = [
        f'<rect width="150" height="190" fill="{a.light}"/><circle cx="75" cy="72" r="36" fill="{a.deep}"/><path d="M12 190c0-54 28-72 63-72s63 18 63 72z" fill="{a.deep}"/>',
        f'<rect width="220" height="116" fill="{a.field}"/><circle cx="166" cy="38" r="18" fill="{a.light}"/><path d="M0 116l64-70 42 44 30-28 84 54z" fill="{a.ink}"/>',
        "".join(f'<rect x="{26.5 * i}" width="26.5" height="70" fill="{c}"/>' for i, c in enumerate((a.ink, a.deep, a.field, a.light))),
        f'<rect width="110" height="70" fill="{PAPER}"/><path d="M14 52c20-44 34 12 50-20s22 4 32-10" fill="none" stroke="{a.ink}" stroke-width="5" stroke-linecap="round"/>',
        f'<rect width="120" height="190" fill="{a.deep}"/><path d="M60 22l34 60-34 86-34-86z" fill="{a.light}"/><path d="M60 22v146L26 82z" fill="{a.field}"/>',
    ]
    body = '<rect width="840" height="300" fill="#777"/>'
    body += "".join(f'<g transform="translate({306 + x} {54 + y})"><g class="k{k}">{s}</g></g>' for k, ((x, y, _, _), s) in enumerate(zip(tiles, art)))
    body += text("RustRef", 34, 92, 48, "#111", 850, 110)
    body += "".join(text(s, 36, 128 + 26 * i, 19, "#111", 550) for i, s in enumerate(("A GPU-drawn canvas for", "reference images. One", "shortcut tidies the pile.")))
    body += f'<rect x="36" y="222" width="116" height="46" rx="7" fill="#444"/><g class="key"><rect x="36" y="214" width="116" height="46" rx="7" fill="#111"/>{text("Shift + O", 94, 244, 20, a.field, 700, 100, "middle")}</g>'
    return svg(840, 300, title, css, body, "#777")


def pour(a, hours, title):
    """Commits to RustRef, hour by hour, over its first three days."""
    keys = sorted(hours)
    day = date.fromisoformat(keys[0][:10])
    n = 3
    slots = [hours.get(f"{day + timedelta(h // 24)}T{h % 24:02}", 0) for h in range(24 * n)]
    top, step = max(slots), 762 / len(slots)
    css = ROLL + "@keyframes rise{from{transform:scaleY(0)}}.b{transform-box:fill-box;transform-origin:bottom;animation:rise .8s cubic-bezier(.16,1,.3,1) backwards}"
    body = odometer(sum(slots), 36, 92, 74, a.field) + text(f"commits to RustRef in its first {n} days", 39, 126, 21, PAPER)
    body += text(f"{top} commits in the busiest hour", 801, 126, 17, MUTED, 500, 100, "end")
    for h, c in enumerate(slots):
        size = 2 + 128 * c / top
        body += f'<rect class="b" style="animation-delay:{1.6 * h / len(slots):.2f}s" x="{39 + h * step:.1f}" y="{290 - size:.1f}" width="{step - 2:.1f}" height="{size:.1f}" fill="{a.field if c else a.deep}"/>'
    for d in range(n):
        body += text((day + timedelta(d)).strftime("%-d %B"), 39 + d * 24 * step, 318, 17, PAPER)
    return svg(840, 344, title, css, body, a.ink)
