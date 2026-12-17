"""Beginner reading of PatchCore using the existing synthetic C3 example."""
from math import dist

from depth_figures import BLUE, GREEN, INK, LINE, MINT, ORANGE, PALE, PEACH, arrow, blocks, diamond, dot, figure, line, rect, text
from patchcore_lab import DEFAULT_THRESHOLD, EXTRA_NORMAL, NORMAL_BANK, SCENARIOS


def _defect_cases():
    art = ""
    for i,(label,hint) in enumerate((("찍힘","테두리에 패임"),("빛 반사","형태는 온전함"))):
        x = 14+i*176
        art += rect(x,8,156,101,PALE)
        art += f'<path d="M{x+32} 60h92v-24h-92z" fill="#f6fafb" stroke="#899dad" stroke-width="2"/>'
        if i == 0:
            art += f'<path d="M{x+82} 35 l6 7 4 -7" fill="white" stroke="{ORANGE}" stroke-width="2.4"/>'
        else:
            art += f'<ellipse cx="{x+89}" cy="45" rx="15" ry="5" fill="white" stroke="#7bacc7" stroke-dasharray="3 2"/>'
        art += text(x+78,79,label,ORANGE if not i else GREEN,size=14)
        art += text(x+78,97,hint,size=11)
    return figure("patchcore-part","같은 금속 모서리의 찍힘과 빛 반사 개념도",
        "둘 다 사진을 바꾸지만, 조명이 만든 반사와 실제 표면 손상은 같은 뜻이 아닙니다.",art,117)


def _part_grid(x, y, heat):
    return ''.join(rect(x+c*17,y+r*17,16,16,
        (ORANGE if heat else PEACH) if (c,r)==(2,2) else ('#dfebf5' if heat else '#ecf1f4'),
        ORANGE if (c,r)==(2,2) else '#c2d3e0',rounding=2) for c in range(4) for r in range(4))


def _inspection_flow():
    art = _part_grid(22,29,False)+arrow(98,62,137)
    art += rect(144,34,76,54,MINT)
    for x,y in [(156,74),(175,70),(186,76),(179,53),(207,58)]:
        art += dot(x,y,GREEN,3.6)
    art += diamond(200,43,ORANGE,4.5)+line(201,45,205,55,ORANGE,1.75,'2 2')
    art += arrow(228,62,261)+_part_grid(272,29,True)
    art += text(55,17,"사진 C3")+text(181,17,"특징 비교")+text(302,17,"지도 C3")
    return figure("patchcore-flow","사진 C3를 읽고 정상 저장소와 비교한 뒤 이상 지도 C3에 점수를 쓰는 그림",
        "사진 C3와 이상 지도 C3는 같은 위치입니다. 비교 대상은 C3에 한정하지 않고 정상 특징 저장소 전체에서 찾습니다.",art,108)


def _coverage():
    ox, oy = 44, 139
    scale = 15
    pos = lambda v:(ox+v[0]*scale,oy-v[1]*scale)
    art = line(ox,oy,202,oy)+line(ox,oy,ox,16)
    art += text(211,143,"윤곽 강도",size=12,anchor="start")+text(15,16,"반사 강도",size=12,anchor="start")
    for i in [2,4,6]:
        x,y=pos((i,i))
        art += text(x,153,i,size=11)+text(35,y+4,i,size=11,anchor="end")
    for n in NORMAL_BANK:
        art += dot(*pos(n["xy"]),BLUE,5)
    ax,ay=pos(EXTRA_NORMAL["xy"])
    art += dot(ax,ay,GREEN,6)
    bx,by=pos(SCENARIOS["glare"]["xy"])
    art += diamond(bx,by)+line(ax,ay+6,bx,by-5,GREEN,2,'2 2')
    art += text(ax+12,ay+4,"따로 확인한 정상 반사",GREEN,size=12,anchor="start")
    art += text(bx+12,by+5,"같은 검사점",ORANGE,size=12,anchor="start")
    return figure("patchcore-coverage","기존 정상 특징과 별도 정상 반사 한 점, 그리고 검사점이 같은 특징 공간에 있습니다.",
        "임의의 예시 수치를 실제 특징처럼 배치했습니다. 사진 밝기 자체가 아니라 윤곽과 반사를 나타낸 두 숫자입니다.",art,162)


def _nearest(q,bank):
    return min(dist(q,sample["xy"]) for sample in bank)


def _score_compare():
    run = [
        ("찍힘","처음 저장소",SCENARIOS["nick"]["xy"],NORMAL_BANK),
        ("빛 반사","처음 저장소",SCENARIOS["glare"]["xy"],NORMAL_BANK),
        ("같은 빛 반사","정상 반사 추가",SCENARIOS["glare"]["xy"],NORMAL_BANK+[EXTRA_NORMAL]),
    ]
    ox,width = 111,195
    cutoff = ox+width*DEFAULT_THRESHOLD/5
    art = line(cutoff,23,cutoff,121,BLUE,1.5,'4 3')
    art += text(cutoff,15,f"예시 기준 {DEFAULT_THRESHOLD}.0",BLUE,size=12)
    for i,(label,sub,p,store) in enumerate(run):
        y=31+i*31
        score=_nearest(p,store)
        color=ORANGE if score>=DEFAULT_THRESHOLD else GREEN
        art += text(4,y+7,label,size=13,anchor="start")
        art += text(4,y+22,sub,size=11,anchor="start")
        art += rect(ox,y,score/5*width,20,PEACH if score>=DEFAULT_THRESHOLD else MINT,color,
                    attrs=f'data-c3-distance="{score}"')
        art += text(ox+6+score/5*width,y+15,f"{score:.2f}",color,13,anchor="start")
    return figure("patchcore-c3","같은 C3에서 찍힘 5, 반사 3, 확인한 정상 반사를 저장소에 더한 같은 반사 1",
        "첫 행과 둘째 행은 검사 입력이 다릅니다. 둘째와 셋째 행은 검사 사진은 같고 정상 저장소만 달라졌습니다.",art,136)


def patchcore_easy(anchor):
    examples={
        "problem": (
            "낯선 자국은 모두 불량일까요?",
            '<p>정상 사진은 많은데 찍힘 사진은 드물다고 해 봅시다. PatchCore는 <strong>정상에서 본 특징과 얼마나 다른지</strong>를 묻습니다. 조명이 만든 반사도 낯설면 후보가 될 수 있습니다.</p>',
            _defect_cases,
            '<p><a href="#score">한 칸의 실제 예시 거리 보기 →</a></p>',
            "정상 데이터만으로 학습한다는 뜻",
        ),
        "pipeline": (
            "사진의 한 칸에서 이상 표시까지",
            '<p><strong>준비할 때</strong> 정상 사진의 여러 위치를 특징 벡터로 바꿔 모읍니다. <strong>검사할 때</strong> 새 사진도 같은 방식으로 숫자로 바꾸고, 저장된 정상 특징 중 가장 가까운 것과 비교합니다.</p>',
            _inspection_flow,
            '<p>사진의 작은 영역(패치)을 표현하는 특징은 작은 사진 조각의 RGB 숫자와 다릅니다. 실제 PatchCore는 CNN에서 읽은 지역 특징을 사용합니다.</p>',
            "지역 특징을 만드는 방법과 학습·검사 분리",
        ),
        "memory": (
            "정상 반사도 정상 특징에 있어야 합니다",
            '<p>평평한 정상만 저장하면 멀리 있는 강한 반사를 낯설다고 볼 수 있습니다. <strong>별도로 정상임을 확인한 조건</strong>까지 모아야 정상의 다양성을 반영할 수 있습니다.</p>',
            _coverage,
            '<p>큰 저장소를 줄여야 한다면 비슷한 것만 남기기보다 다양한 지점을 대표하도록 고릅니다. 이를 대표 부분집합(<em>coreset</em>)이라고 합니다.</p>',
            "메모리 크기, coreset과 검증 비용",
        ),
        "score": (
            "빛 반사 사진은 그대로인데 점수가 왜 줄까요?",
            '<p>같은 위치 C3의 찍힘은 5, 빛 반사는 3입니다. 정상 반사 샘플을 따로 추가하면 <strong>같은 검사 사진</strong>의 점수가 1이 됩니다. 점수는 사진 혼자 정하는 값이 아니라, 정상 저장소와의 실제 거리입니다.</p>',
            _score_compare,
            '<p>아래 실습에서 <strong>C3 → 빛 반사 → 정상 반사 예시 추가</strong> 순으로 바꿔 보세요. 기준 2에서 둘째 행은 후보이고 셋째는 아닙니다.</p>',
            "최근접 거리 수식, 이상 지도와 실제 점수 집계",
        ),
        "limits": (
            "높은 점수를 받으면 무엇부터 확인할까요?",
            '<p>조명이나 카메라가 바뀌어도 정상 사진은 낯설어질 수 있습니다. 반대로 작은 흠집은 특징 해상도에서 흐려질 수 있습니다. <strong>높은 거리 = 다시 볼 위치</strong>이지, 공정 규격 위반이라는 뜻은 아닙니다.</p>',
            lambda: blocks("patchcore-check",[("후보 위치","어느 칸이 멀까?"),("촬영 조건","같은 조명인가?"),("실제 판정","규격을 벗어났나?")],
              "장비와 조명 조건별 정상 알림을 살피고, 확인된 불량도 따로 준비해 놓침을 확인합니다."),
            '<p>검사 중 높은 점수가 나왔다고 정상 저장소에 바로 넣거나 기준을 자동 조정하지 않습니다. 먼저 정상인지 확인하고 독립 자료로 다시 평가합니다.</p>',
            "도메인 변경, 임계값과 이미지·픽셀 평가",
        ),
    }
    if anchor not in examples:
        return None
    title,intro,graphic,after,detail=examples[anchor]
    return title,intro+graphic()+after,detail
