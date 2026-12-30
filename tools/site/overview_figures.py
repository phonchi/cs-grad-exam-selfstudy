"""登記：MAPS 是科目頁最上方的整科全貌圖，STEP_FIGURES 是步驟「圖：」欄位可用的圖名。畫圖的程式在 fig_*.py、hw_*.py。"""
from html import escape

from concept_visuals import FIGURES
import fig_net
import fig_sec
import hw_co
import hw_os
import hw_os_more

MAPS = {"net": fig_net.subject_map, "sec": fig_sec.tool_map, "os": hw_os.os_map, "co": hw_co.co_map}
STEP_FIGURES = {**fig_net.STEP, **fig_sec.STEP, **hw_os.STEP, **hw_os_more.STEP, **hw_co.STEP}
PLACES = {
    "net": (("lay-app", "應用"), ("lay-trans", "傳輸"), ("lay-net", "網路"), ("lay-link", "鏈結"), ("lay-phys", "實體")),
    "sec": (("t-secret", "不讓人偷看"), ("t-intact", "不讓人偷改"), ("t-trust", "確認公鑰"), ("t-out", "加密以外")),
    "os": (("b-user", "你的程式"), ("b-kernel", "核心"), ("b-hw", "硬體")),
    "co": (("c-time", "時間公式"), ("c-path", "指令怎麼走"), ("c-data", "資料怎麼拿")),
}


def subject_map(subject):
    if subject not in MAPS:
        return ""
    return f'<section id="map" class="subject-map"><h2>先看整科的全貌</h2>{MAPS[subject]()}</section>'


CARD_FIGURES = {**fig_sec.CARD, **hw_os.CARD,
                **{topic: (draw,) for topic, draw in {**hw_os_more.CARD, **hw_co.CARD, "co.memory.translation": hw_os_more.translate}.items()}}


def card_figure(topic):
    """概念卡裡再放一次流程圖；換掉箭頭的 id。"""
    if topic not in CARD_FIGURES:
        return ""
    return "".join(draw() for draw in CARD_FIGURES[topic]).replace(' id="', ' id="card-').replace("url(#", "url(#card-")


def step_figure(name):
    """圖名，或考點代號（沿用概念卡的圖；換掉箭頭的 id，避免同頁重複）。"""
    if name in STEP_FIGURES:
        return STEP_FIGURES[name]()
    return FIGURES[name]().replace(' id="', ' id="step-').replace("url(#", "url(#step-")


def place(subject, spec):
    """步驟卡上的「你在這裡」。"""
    here = {p.strip() for p in (spec or "").split("、") if p.strip()}
    if not here:
        return ""
    known = PLACES[subject]
    if not here <= {name for _, name in known} | {"整張圖"}:
        raise ValueError(f"{subject}: 不認得圖上的位置 {spec}")
    chips = "".join(f'<li class="{code}{" here" if name in here or "整張圖" in here else ""}">{name}</li>'
                    for code, name in known)
    return f'<a class="map-place" href="#map" aria-label="在全貌圖上的位置：{escape(spec)}。回全貌圖"><ol>{chips}</ol><span>回全貌圖 ↑</span></a>'
