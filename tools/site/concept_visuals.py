"""概念卡的圖：登記每個考點用哪張圖，並接上全貌圖與模擬器的連結。畫圖的程式在 fig_*.py、hw_*.py。"""
import fig_ds
import fig_math
import fig_net
import fig_sec

FIGURES = {**fig_ds.FIGURES, **fig_math.FIGURES, **fig_net.FIGURES, **fig_sec.FIGURES}

SIMULATOR_LINKS = {
    "algo.graph.sssp": ("dijkstra", "在 Dijkstra 模擬器逐步追蹤距離"),
    "co.datapath.pipeline": ("pipeline", "在管線模擬器比較前遞開關"),
    "co.memory.cache": ("cache", "在快取模擬器切分位址並檢查命中"),
    "os.memory.alloc": ("paging", "在分頁模擬器練習轉換位址"),
    "os.sched.sched": ("scheduler", "在排程模擬器比較甘特圖與等待時間"),
    "os.memory.replacement": ("replacement", "在頁面置換模擬器比較缺頁次數"),
    "net.internet.addressing": ("subnet", "在子網模擬器練習等長切割"),
}


FLOW_LINKS = {
    "net.basic.layers": ("map", "看分層總圖與封包旅程"), "net.link.ethernet": ("map", "看封包旅程：哪些位址會換"),
    "net.internet.addressing": ("step-subnet", "看借位元切子網的圖"), "sec.basic.goals": ("step-goal", "看五種壞事的圖"),
    "sec.crypto.symmetric": ("map", "看這些工具怎麼接起來"), "sec.crypto.publickey": ("map", "看這些工具怎麼接起來"),
    "sec.crypto.integrity": ("map", "看這些工具怎麼接起來"), "sec.crypto.trust": ("map", "看這些工具怎麼接起來"),
}


def render_visual(topic_id):
    render = FIGURES.get(topic_id)
    from overview_figures import card_figure  # 延後匯入：overview_figures 也用到本檔
    visual = card_figure(topic_id) + (render() if render else "")
    for link, name in ((FLOW_LINKS.get(topic_id), "concept-flow-link"), (SIMULATOR_LINKS.get(topic_id), "concept-simulator")):
        if not link:
            continue
        anchor, label = link
        visual += f'<p class="{name}"><a class="btn" href="#{anchor}">{label}</a></p>'
    return visual
