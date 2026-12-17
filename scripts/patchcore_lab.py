"""Provide the fixtures, synthetic inspection drawing, and markup for the PatchCore lab."""
import json
from html import escape

SIDE = 4
TARGET = 10  # zero-based row 2, column 2
DEFAULT_THRESHOLD = 2
NORMAL_BANK = [
    {"id": "N1", "xy": [1, 1], "source": "정상 A · B2 · 평평한 표면"},
    {"id": "N2", "xy": [2, 1], "source": "정상 B · B3 · 평평한 표면"},
    {"id": "N3", "xy": [4, 1], "source": "정상 A · C1 · 테두리"},
    {"id": "N4", "xy": [4, 2], "source": "정상 C · A2 · 테두리"},
    {"id": "N5", "xy": [2, 3], "source": "정상 B · B2 · 약한 반사"},
    {"id": "N6", "xy": [5, 2], "source": "정상 C · A3 · 선명한 테두리"},
]
EXTRA_NORMAL = {"id": "N7", "xy": [2, 7], "source": "별도 정상 D · B3 · 강한 반사"}
BASE = [
    [4, 1], [4, 2], [4, 1], [5, 2],
    [4, 2], [1, 1], [2, 2], [4, 2],
    [5, 2], [2, 1], [2, 1], [4, 1],
    [4, 1], [4, 1], [4, 2], [5, 2],
]
SCENARIOS = {
    "intact": {"label": "온전한 표면", "xy": BASE[TARGET]},
    "nick": {"label": "표면 찍힘", "xy": [8, 6]},
    "glare": {"label": "빛 반사", "xy": [2, 6]},
}


def _part_svg():
    return """<svg viewBox="0 0 240 240" class="pc-plate" role="img" aria-label="4×4로 나누어 살펴보는 합성 금속 부품">
    <defs>
      <linearGradient id="pc-metal" x1=".12" x2=".92" y1="0" y2="1" gradientUnits="objectBoundingBox">
        <stop stop-color="#a9b9c4"/><stop offset=".22" stop-color="#e6ebed"/>
        <stop offset=".63" stop-color="#96a9b6"/><stop offset="1" stop-color="#d6e0e4"/>
      </linearGradient>
      <linearGradient id="pc-face" x1="0" y1="0" x2="1" y2="1">
        <stop stop-color="#a9bac5"/><stop offset=".44" stop-color="#d5dde0"/>
        <stop offset=".56" stop-color="#bfccd4"/><stop offset="1" stop-color="#92a7b6"/>
      </linearGradient>
      <radialGradient id="pc-glint">
        <stop stop-color="#fff" stop-opacity=".99"/>
        <stop offset=".48" stop-color="#fbffff" stop-opacity=".68"/>
        <stop offset="1" stop-color="#f8ffff" stop-opacity="0"/>
      </radialGradient>
      <pattern id="pc-brush" width="4" height="4" patternUnits="userSpaceOnUse">
        <path d="M0 1H4" stroke="#fff" opacity=".15"/><path d="M0 3H4" stroke="#415567" opacity=".1"/>
      </pattern>
    </defs>
    <rect width="240" height="240" fill="#e9eff2"/>
    <rect x="8" y="10" width="224" height="226" rx="27" fill="#627789" opacity=".32"/>
    <rect x="7" y="5" width="225" height="226" rx="26" fill="url(#pc-metal)" stroke="#5b7081" stroke-width="2"/>
    <rect x="28" y="27" width="185" height="181" rx="29" fill="#6c8293" stroke="#edf4f7" stroke-width="2"/>
    <rect x="37" y="35" width="167" height="167" rx="24" fill="url(#pc-face)" stroke="#e4ebee" stroke-width="2"/>
    <rect x="38" y="36" width="165" height="166" rx="22" fill="url(#pc-brush)"/>
    <path d="M43 165H198 M43 82H198" stroke="#7b94a5" opacity=".45" stroke-width="1.4"/>
    <path d="M49 167H191 M49 84H191" stroke="#e4edf0" opacity=".65"/>
    <g fill="#dce7eb" stroke="#536a7a" stroke-width="3">
      <circle cx="22" cy="22" r="10"/><circle cx="217" cy="22" r="10"/>
      <circle cx="22" cy="215" r="10"/><circle cx="217" cy="215" r="10"/>
    </g>
    <g fill="#506779">
      <circle cx="22" cy="22" r="4"/><circle cx="217" cy="22" r="4"/>
      <circle cx="22" cy="215" r="4"/><circle cx="217" cy="215" r="4"/>
    </g>
    <g data-part-look="nick">
      <path d="M133 137Q145 125 169 130L174 139 162 150 158 161 143 157 134 150Z" fill="#7c8890" opacity=".64"/>
      <path d="M137 139L148 131 164 134 170 139 161 147 158 157 144 154 137 149Z" fill="#536671"/>
      <path d="M140 148L145 153 158 156 161 146 168 140 M147 138l9 -4 M142 147l10 -8" fill="none" stroke="#cbd4d8" stroke-width="1.8"/>
    </g>
    <g data-part-look="glare" hidden>
      <ellipse cx="150" cy="145" rx="26" ry="17" transform="rotate(-23 150 145)" fill="url(#pc-glint)"/>
    </g>
    </svg>"""


def _cells(layer):
    items = []
    for i in range(SIDE**2):
        coord = "ABCD"[i % SIDE] + str(i // SIDE + 1)
        active = i == TARGET
        items.append(
            f'<button type="button" data-pc-patch="{i}" aria-pressed="{str(active).lower()}" '
            f'tabindex="{0 if active else -1}" aria-label="{coord}"'
            f'><small>{coord}</small>{("<span>–</span>" if layer == "heat" else "")}</button>'
        )
    return ''.join(items)


def patchcore_lab():
    data = escape(json.dumps({
        "side": SIDE,
        "target": TARGET,
        "threshold": DEFAULT_THRESHOLD,
        "bank": NORMAL_BANK,
        "extra": EXTRA_NORMAL,
        "base": BASE,
        "scenarios": SCENARIOS,
    }, ensure_ascii=False), quote=True)
    modes = ''.join(
        f'<option value="{key}"{" selected" if key == "nick" else ""}>{value["label"]}</option>'
        for key, value in SCENARIOS.items()
    )
    return f'''
<link rel="stylesheet" href="../assets/patchcore-lab.css">
<script src="../assets/patchcore-lab.js" defer></script>
<section class="lab pc-lab" id="patchcore-lab" aria-label="패치별 이상 점수 실습" data-pc-fixture="{data}">
  <header class="lab-heading"><h3>사진의 한 칸에서 이상 지도까지</h3><span class="lab-badge">계산 실습</span></header>
  <p>합성 금속 부품을 16칸으로 나눴습니다. 정상으로 확인된 예시는 정상 특징 저장소(메모리 뱅크)에 모았습니다. 사진과 이상 지도에서 같은 칸이 함께 강조됩니다. 가장 가까운 정상 특징은 패치 위치와 관계없이 정상 특징 저장소 전체에서 찾습니다.</p>
  <fieldset class="pc-controls" aria-label="검사 조건" disabled>
    <label>검사 사진 <select data-pc-mode>{modes}</select></label>
    <label class="pc-bank-choice"><input type="checkbox" data-pc-extra> 저장소에 정상 반사 예시 추가</label>
    <label>후보 기준 ≥ <output data-pc-threshold>2.0</output><input type="range" id="pc-cutoff" min="0.5" max="5.5" step="0.5" value="2" aria-label="이상 후보의 최소 거리" data-pc-cutoff></label>
  </fieldset>
  <div class="pc-panels">
    <figure>
      <h4><span>01</span> 검사 사진</h4>
      <div class="pc-photo">{_part_svg()}
        <div class="pc-grid pc-hit" role="group" aria-label="검사 사진의 패치 선택" aria-describedby="pc-grid-help">{_cells('image')}</div>
      </div>
      <figcaption id="pc-grid-help">A–D열, 1–4행 · 클릭, 터치 또는 방향키로 선택</figcaption>
    </figure>
    <figure>
      <h4><span>02</span> 정상 특징 저장소</h4>
      <div class="pc-plot"><svg viewBox="0 0 268 246" aria-label="검사 특징과 가장 가까운 정상 특징의 산점도" role="img" data-pc-chart></svg></div>
      <figcaption>원: 정상 샘플 · 마름모: 검사 특징</figcaption>
    </figure>
    <figure>
      <h4><span>03</span> 이상 지도</h4>
      <div class="pc-grid pc-heat" role="group" aria-label="이상 지도에서 동일한 위치 선택">{_cells('heat')}</div>
      <figcaption><span class="pc-scale"><span>낮은 거리</span><i aria-hidden="true"></i><span>높은 거리</span></span><span class="pc-marker-note">모서리 점: 기준 이상인 후보</span></figcaption>
    </figure>
  </div>
  <div class="pc-result" role="status" aria-live="polite">
    <strong data-pc-summary>C3 · 표면 찍힘</strong>
    <p data-pc-math>검사 특징 (8, 6) · 최근접 N6 (5, 2) → √(3² + 4²) = 5.00</p>
    <p data-pc-origin>비교 기준: 정상 C · A3 · 선명한 테두리</p>
  </div>
  <p class="lab-note"><strong>어떻게 계산했나요?</strong> 축은 윤곽 강도와 반사 강도입니다. 교육용으로 정한 2개 숫자로, 실제 사진이나 CNN에서 추출한 값이 아닙니다. 저장소에서 유클리드 거리(L2)가 가장 짧은 점을 찾아 그 거리를 사진의 해당 칸에 표시합니다. Coreset·평활화·이미지 점수 재가중은 이 실습에 넣지 않았습니다.</p>
  <p class="lab-note"><strong>이상 후보는 불량 확정이 아닙니다.</strong> C3에서 ‘빛 반사’로 바꾼 뒤 별도로 확보한 정상 반사 샘플을 추가해 보세요. 검사 사진은 그대로인데 점수가 달라집니다. 예시의 임계값과 점수는 실측 공정 기준이 아닙니다.</p>
  <noscript><p>JavaScript를 켜면 선택한 칸의 거리와 이상 지도를 확인할 수 있습니다. 위의 C3 계산은 기본 예시입니다.</p></noscript>
</section>'''
