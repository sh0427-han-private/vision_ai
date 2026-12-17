"""Curated routes on the static home page; every stop is a native note link."""

from html import escape

PATHS = (
    ('start', '완전 처음', '사진 한 장이 CNN에서 어떤 숫자로 바뀌는지 따라갑니다.',
     (('pixels', 'overview', '사진을 픽셀 숫자로 보기'),
      ('tensor', 'example', '숫자 배열을 텐서로 읽기'),
      ('cnn', 'kernel', '작은 CNN의 합성곱 이해하기')),
     ()),
    ('inspection', '검사 문제부터', '무엇을 찾을지 정하고, 이상 점수와 판정 기준을 확인합니다.',
     (('tasks', 'overview', '분류·탐지·분할 중 답 고르기'),
      ('patchcore', 'score', '정상과 다른 위치에 점수 매기기'),
      ('training', 'metrics', '놓침과 오경보를 평가하기')),
     ()),
    ('evidence', '통계 검증', '관측 단위를 정하고, 조건 차이를 어떤 방법으로 판단할지 배웁니다.',
     (('training', 'split', '같은 대상의 자료를 묶어 나누기'),
      ('statistics', 'sampling', '독립 표본인지 확인하기'),
      ('statistics', 'choose', '자료에 맞는 검정 고르기')),
     (('prml', 'pca-lab', '특징이 많을 때: PCA'),
      ('classical-models', 'compare', '판정 규칙 비교: k-NN·로지스틱'))),
)


def learning_paths():
    section = [
        '<section id="learning-paths" data-topic-panel="overview" aria-labelledby="paths-heading" class="learning-paths">',
        '<header><h2 id="paths-heading">어디서 시작할까요?</h2>',
        '<p>지금 풀고 싶은 질문에 맞춰 세 곳만 순서대로 읽어 보세요.</p></header>',
        '<div class="learning-path-grid">',
    ]

    def note_href(slug, anchor):
        return escape(f'notes/{slug}.html#{anchor}', quote=True)

    for slug, label, description, steps, extras in PATHS:
        section.append(f'<article data-learning-path="{slug}" class="path-card">')
        section.append(f'<h3>{escape(label)}</h3><p>{escape(description)}</p><ol class="path-steps">')
        for n, (note, anchor, name) in enumerate(steps, 1):
            section.append(
                f'<li><a data-path-step="{slug}-{n}" href="{note_href(note, anchor)}">'
                f'<span class="path-step-number" aria-hidden="true">{n}</span>'
                f'<span>{escape(name)}</span></a></li>'
            )
        section.append('</ol>')
        if extras:
            section.append('<ul class="path-extras" aria-label="필요할 때 더 볼 자료">')
            for note, anchor, name in extras:
                section.append(f'<li><a data-path-extra href="{note_href(note, anchor)}">{escape(name)} →</a></li>')
            section.append('</ul>')
        section.append('</article>')
    return ''.join([*section, '</div></section>'])
