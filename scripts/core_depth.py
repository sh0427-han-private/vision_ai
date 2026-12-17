"""Add the optional detail layer to just PatchCore and PRML."""
from html import escape

from patchcore_depth import patchcore_easy
from patchcore_lab import patchcore_lab
from pca_lab import pca_lab
from pca_plane import pca_plane
from prml_depth import prml_easy


def render_core_depth(slug, anchor, content, companion, visuals):
    source={"patchcore":patchcore_easy,"prml":prml_easy}.get(slug)
    lesson=source(anchor) if source else None
    if not lesson:
        return content+companion+visuals
    title,quick,detail=lesson
    labs = ""
    style = ""
    if (slug,anchor) in {("patchcore","problem"),("prml","map")}:
        style='<link rel="stylesheet" href="../assets/core-depth.css">'
    if (slug,anchor)==("patchcore","score"):
        labs=patchcore_lab()
    if (slug,anchor)==("prml","ch12"):
        labs=pca_plane()+pca_lab()
    return (style+'<div class="core-depth-easy" data-core-depth="easy">'
            f'<p class="core-depth-tag">쉽게 보기</p><h3>{escape(title)}</h3>{quick}</div>'
            +labs+companion+
            f'<details class="core-depth-detail" data-core-depth="detail"><summary>자세히 보기 · {escape(detail)}</summary>'
            f'{content}{visuals}</details>')
