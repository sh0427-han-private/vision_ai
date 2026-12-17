"""Small, accessible static figures for the beginner examples in two study notes."""
from html import escape

INK = "#1d3654"
BLUE = "#275da0"
GREEN = "#176b5f"
ORANGE = "#9a4c20"
LINE = "#8aa6c2"
PALE = "#edf4ff"
MINT = "#e0f1eb"
PEACH = "#faece0"


def text(x, y, label, color=INK, size=14, anchor="middle", weight=650):
    return (f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{weight}">{escape(str(label))}</text>')


def rect(x, y, w, h, fill=PALE, stroke=LINE, attrs="", rounding=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rounding}" fill="{fill}" stroke="{stroke}" {attrs}/>'


def line(x1,y1,x2,y2,stroke=LINE,width=1.5,dash=""):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
            f'stroke-width="{width}" stroke-dasharray="{dash}"/>')


def dot(x,y,fill=BLUE,r=4,stroke="white"):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>'


def arrow(x1,y,x2,color=LINE):
    return line(x1,y,x2,y,color,2)+f'<path d="M{x2-5} {y-4} L{x2} {y} L{x2-5} {y+4}" fill="none" stroke="{color}" stroke-width="2"/>'


def figure(key,alt,caption,contents,height=147):
    return (f'<figure class="core-depth-illustration" data-core-visual="{key}">'
            f'<svg viewBox="0 0 360 {height}" role="img" aria-label="{escape(alt, quote=True)}" '
            f'xmlns="http://www.w3.org/2000/svg"><title>{escape(alt)}</title>{contents}</svg>'
            f'<figcaption>{escape(caption)}</figcaption></figure>')


def blocks(key, cards, caption):
    """Short left-to-right schematic. Cards each use a title and a second line."""
    nodes=[]
    w=104 if len(cards)==3 else 145
    if len(cards) not in (2,3):
        raise ValueError('A beginner flow has two or three cards.')
    xs=[7,128,249] if len(cards)==3 else [12,203]
    for i,(name,sub) in enumerate(cards):
        x=xs[i]
        nodes.append(rect(x,18,w,61,MINT if i==len(cards)-1 else PALE))
        nodes.append(text(x+w/2,43,name,size=14))
        nodes.append(text(x+w/2,63,sub,color=GREEN if i==len(cards)-1 else BLUE,size=11))
        if i<len(cards)-1:
            nodes.append(arrow(x+w+1,49,xs[i+1]-3))
    alt=' → '.join(f'{name}: {sub}' for name,sub in cards)
    return figure(key,alt,caption,''.join(nodes),97)


def diamond(x,y,fill=ORANGE,r=6,stroke="white"):
    return f'<path d="M{x} {y-r} L{x+r} {y} L{x} {y+r} L{x-r} {y} Z" fill="{fill}" stroke="{stroke}" />'
