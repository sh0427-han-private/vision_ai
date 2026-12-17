"""Small inspection figures for reading PRML, not a dataset or measured results."""
from math import exp
from statistics import fmean

from depth_figures import BLUE, GREEN, INK, LINE, MINT, ORANGE, PALE, PEACH, arrow, diamond, dot, figure, line, rect, text


def bayes():
    chunk = 332*18/67
    art=text(14,21,"가상 웨이퍼 1,000개 · 알림 67개 확대",size=15,anchor="start")
    art+=rect(14,33,chunk,38,PEACH,ORANGE,'data-bayes-alert-count="18"',3)
    art+=rect(14+chunk,33,332-chunk,38,PALE,BLUE,'data-bayes-alert-count="49"',3)
    art+=text(14+chunk/2,57,"18개",ORANGE,16)
    art+=text(180+chunk/2,57,"49개",BLUE,16)
    art+=text(14,91,"불량 20개 중 18개 알림",ORANGE,12,"start")
    art+=text(346,91,"정상 980개 중 49개 알림",BLUE,12,"end")
    return figure("prml-bayes","알림 67개 중 실제 불량 18개와 정상 49개. 전체 불량은 20개입니다.",
          "막대의 분모는 알림 67개입니다. 불량이 울릴 비율 18/20과, 울린 알림이 실제 불량일 비율 18/67은 다릅니다.",art,103)


def beta():
    art=text(7,20,"부품 10개를 검사하면 불량 3개",size=16,anchor="start")
    for i in range(10):
        art+=rect(8+i*34,31,29,24,PEACH if i<3 else PALE,ORANGE if i<3 else BLUE,rounding=3)
    art+=text(8,82,"관측 3/10 = 30%",ORANGE,14,"start")
    art+=text(351,82,"사전정보를 합친 평균 5/14 ≈ 36%",BLUE,13,"end")
    return figure("prml-beta","불량 3개와 정상 7개를 사전정보와 함께 반영한 계산의 비교",
        "Beta(2,2)를 사전정보로 둔 심화 예제와 같은 숫자입니다. 36%는 확정 불량률이 아니라 갱신한 분포의 평균입니다.",art,94)


def regression():
    pts=[(1,1.15),(2,2.05),(3,2.28),(4,3.46),(5,3.48)]
    mean_x,mean_y=map(fmean,zip(*pts))
    slope=sum((x-mean_x)*(y-mean_y) for x,y in pts)/sum((x-mean_x)**2 for x,y in pts)
    fit=lambda x:mean_y+slope*(x-mean_x)
    x=lambda v:50+v*49
    y=lambda v:139-v*26
    art=line(x(0),y(0),x(5.4),y(0))+line(x(0),y(0),x(0),y(4.45))
    art+=line(x(.55),y(fit(.55)),x(5.3),y(fit(5.3)),GREEN,2)
    for a,b in pts:
        art+=dot(x(a),y(b),BLUE,4.2)
    px,py=pts[3]
    art+=line(x(px),y(py),x(px),y(fit(px)),ORANGE,2)
    art+=text(8,19,"길이 (µm)",size=12,anchor="start")+text(350,155,"이미지 특징값",size=12,anchor="end")
    art+=text(x(0)-7,y(0)+4,0,size=11,anchor="end")+text(x(5),y(0)+17,5,size=11)
    for i in (1,2,3,4):art+=text(x(0)-7,y(i)+4,i,size=11,anchor="end")
    return figure("prml-regression","가상 이미지 특징과 길이 다섯 점, 실제 최소제곱 직선과 한 점의 세로 오차",
       "점은 가상 측정값, 선은 세로 오차의 제곱합을 줄이는 직선입니다. 회귀는 여기에서 길이처럼 연속 숫자를 예측합니다.",art,165)


def classify():
    ox,width=28,304
    f=lambda s:ox+s*width
    art=rect(ox,49,width/2,23,PALE,BLUE,rounding=4)+rect(f(.5),49,width/2,23,PEACH,ORANGE,rounding=4)
    art+=line(f(.5),25,f(.5),88,INK,1.5,'3 2')
    art+=dot(f(.35),61,BLUE,6)+diamond(f(.72),61,ORANGE,7)
    art+=text(f(.5),17,"예시 기준 0.50",size=14)
    art+=text(f(.35),40,"0.35",BLUE,13)+text(f(.72),40,"0.72",ORANGE,13)
    art+=text(ox+3,97,"통과",BLUE,13,"start")+text(ox+width-3,97,"검토",ORANGE,13,"end")
    return figure("prml-classification","0.35는 기준 0.50의 왼쪽이고 0.72는 오른쪽인 결정 그림",
       "모델 출력과 행동 기준을 분리합니다. 출력 0.72가 실제 불량 빈도 72%에 해당하는지는 새 자료로 검증합니다.",art,108)


def kernel():
    art=""
    for i,d in enumerate([1,3]):
        s=exp(-d*d/2); y=13+i*39
        art+=text(8,y+17,f"특징 거리 {d}",size=14,anchor="start")
        art+=rect(110,y,175,23,PALE,LINE,rounding=4)
        art+=rect(110,y,175*s,23,MINT,GREEN,rounding=1)
        art+=text(350,y+16,f"{s:.2f}",GREEN,16,"end")
    return figure("prml-kernel","폭 1의 RBF 커널. 거리가 1이면 유사도 0.61, 거리가 3이면 0.01",
       "폭을 1로 둔 같은 공식의 결과입니다. 이 유사도가 두 부품의 종류가 같을 확률이라는 뜻은 아닙니다.",art,94)


def margin():
    pos=lambda v:22+v*38
    art=line(pos(0),62,pos(8.3),62)
    for i in (3,4,5):art+=line(pos(i),36,pos(i),89,ORANGE if i==4 else LINE,1.7,'4 3')
    for value in (1,2,3,5,7,8):
        x=pos(value)
        r=7 if value in (3,5) else 4.8
        art+=(dot(x,62,BLUE,r) if value<4 else diamond(x,62,ORANGE,r))
        art+=text(x,106,value,size=12)
    art+=text(pos(4),20,"경계 4",ORANGE,15)
    return figure("prml-margin","특징값 3과 5에서 경계 4까지 각각 한 칸",
      "완전히 분리되는 1차원 예시에서 경계는 가장 가까운 정상 3과 불량 5의 가운데입니다. 실제로는 일부 점의 여백(마진) 위반을 허용할 수 있습니다.",art,117)


def graphical_model():
    art=rect(110,7,140,38,PEACH,ORANGE)+text(180,30,"촬영 조명 조건",ORANGE,15)
    art+=line(180,45,180,59)+line(92,59,270,59)+line(92,59,92,73)+line(270,59,270,73)
    for x,label in [(20,"전체 밝기"),(198,"테두리 반사")]:
        art+=rect(x,73,145,33,PALE,BLUE)+text(x+72.5,94,label,BLUE,13)
    return figure("prml-graph","촬영 조명이라는 공통 요인에서 전체 밝기와 테두리 반사로 이어지는 가정",
      "두 관측이 함께 바뀔 수 있는 원인을 그린 가정입니다. 이 그림만으로 조명이 실제 원인이거나 다른 원인이 없다고 결론짓지 않습니다.",art,115)


def curves(mixture):
    sx=lambda x:27+(x+4)*38
    b1=lambda x:.5*exp(-.5*((x+1.52)/.68)**2)
    b2=lambda x:.5*exp(-.5*((x-1.52)/.68)**2)
    both=lambda x:b1(x)+b2(x)
    simple=lambda x:.72*exp(-.5*((x+1.52)/.85)**2)
    def path(fn,color,dash=""):
        vals=[(sx(i/12),110-fn(i/12)*119) for i in range(-48,49)]
        coords=" ".join(f"{x:.2f},{y:.2f}" for x,y in vals)
        return f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.2" stroke-dasharray="{dash}"/>'
    art=line(27,110,336,110)+path(both,INK)
    scale_note=' 세로는 모양을 비교하기 위한 비례 높이이며, 수치 눈금은 생략했습니다.'
    if mixture:
        art+=path(b1,BLUE,'4 3')+path(b2,ORANGE,'4 3')
        art+=text(76,33,"후보 A",BLUE,13)+text(277,33,"후보 B",ORANGE,13)
        return figure("prml-mixture","두 성분의 가중 밀도를 더한 두 봉우리 분포",
            ("점선은 가상의 두 성분을 각각 가중한 모양이고 실선은 그 합입니다. 어느 상태가 실제 원인인지는 확정하지 않습니다."+scale_note),art,122)
    art+=path(simple,GREEN,'5 3')+text(91,17,"단순 근사",GREEN,13)+text(252,35,"놓친 봉우리",size=13)
    return figure("prml-approx","두 봉우리의 예시 분포와 한 봉우리에만 주로 맞춘 단순 근사",
        ("모양을 비교하는 개념도이며, 점선은 실제 최적화 결과가 아닙니다. 담을 수 있는 모양이 제한되면 중요한 봉우리를 빼놓을 수 있습니다."+scale_note),art,122)


def sampling():
    vals=[2,4,1,3]
    art=''
    for i,v in enumerate(vals):
        x=14+i*64
        art+=rect(x,15,52,54,PALE,BLUE)+text(x+26,50,v,BLUE,23)
    art+=line(267,24,267,62)+text(310,36,"평균",GREEN,12)+text(310,58,f"{fmean(vals):.1f}",GREEN,18)
    return figure("prml-sampling","가상 측정값 2, 4, 1, 3의 평균은 2.5입니다.",
      "표본의 평균을 이용해 분포의 평균을 추정합니다. 같은 사진의 복사본은 새로운 추출이 아닙니다.",art,83)


def timeline():
    art=''
    for yi,seq in enumerate(['000111','010101']):
        y=18+yi*37
        longest=max(map(len,seq.split('0')))
        art+=text(12,y+17,'가' if not yi else '나',size=14,anchor='start')
        art+=f'<g data-frame-flags="{seq}">'
        for j,c in enumerate(seq):
            art+=rect(37+j*27,y,23,22,PEACH if c=='1' else PALE,ORANGE if c=='1' else BLUE,rounding=3)
        art+='</g>'
        art+=text(211,y+16,f"연속 후보 {longest}장",ORANGE,13,'start')
    art+=arrow(37,95,194)+text(202,99,"시간",size=11,anchor='start')
    return figure("prml-sequence","두 영상 모두 후보 3장. 가장 긴 연속 후보는 3장과 1장입니다.",
      "주황은 프레임 점수의 후보 표시입니다. 순서가 다르면 지속성 증거가 달라지지만, 실제 상태를 확정하지는 않습니다.",art,107)
