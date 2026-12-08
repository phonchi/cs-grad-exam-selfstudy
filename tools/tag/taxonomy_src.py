"""考點分類法 v1（2026-12-07，依 Sol 審查 reviews/sol_taxonomy_result.md 修訂）；v1.1 依 P3 各批 gap 回報新增 7 個考點（見 reviews/tagging_notes.md 末節）。執行後輸出 data/taxonomy.json。

結構：科目 → 單元 → 考點。考點 id 形如 ds.tree.bst，標註時只用考點 id。
每科另有一個 `<subj>.misc.other` 收納真的分不進去的題目，分析時若某科 other 比例 > 5% 就回頭擴充分類法。
"""
import json
from pathlib import Path

T = {
  "ds": ("資料結構", {
    "basic": ("基礎與複雜度", {
      "array": "陣列、多維陣列定址、稀疏矩陣",
      "recursion": "遞迴與遞迴程式追蹤",
    }),
    "linear": ("線性結構", {
      "linkedlist": "鏈結串列（單向、雙向、環狀）操作",
      "stack": "堆疊與運算式轉換（中序／前序／後序）",
      "queue": "佇列、環狀佇列、雙端佇列",
    }),
    "tree": ("樹", {
      "binary": "二元樹性質、走訪、由走訪序列重建",
      "bst": "二元搜尋樹",
      "avl": "AVL 樹",
      "redblack": "紅黑樹",
      "multiway": "2-3 樹、2-3-4 樹",
      "balanced_other": "其他平衡／自調整樹（splay、treap、skip list）與跨家族比較",
      "augmented": "增廣樹（子樹大小、動態 rank/select、區間樹）",
      "btree": "B 樹、B+ 樹",
      "heap": "堆積與優先佇列（含 min-max、d-heap、leftist、binomial、Fibonacci heap）",
      "threaded": "引線二元樹、森林與一般樹轉換",
      "unionfind": "不相交集合（union-find）",
      "trie": "字典樹與前綴操作",
    }),
    "graph": ("圖的表示與基本走訪", {
      "repr": "圖的表示（相鄰矩陣、相鄰串列）與基本性質",
      "traversal": "BFS、DFS、連通元件",
    }),
    "hash": ("雜湊", {
      "hashing": "雜湊共通原理（雜湊函數、負載因子、擴容、通用雜湊）",
      "chaining": "鏈結法（chaining）",
      "open_addressing": "開放定址（線性／平方探查、雙重雜湊、刪除）",
    }),
    "sort": ("排序與搜尋", {
      "compare": "比較式排序（插入、選擇、泡沫、合併、快速、堆積、Shell）與穩定性",
      "linear": "非比較式排序（計數、基數、桶）",
      "search": "搜尋（二分搜尋、內插搜尋）",
    }),
    "misc": ("其他", {"other": "資料結構其他"}),
  }),
  "algo": ("演算法", {
    "analysis": ("分析工具", {
      "asymp": "漸近符號、函數成長比較、一般複雜度分析",
      "recurrence": "遞迴式求解（主定理、代換法、遞迴樹）",
      "amortized": "攤銷分析",
      "lowerbound": "下界（比較排序下界、決策樹、對手論證）",
    }),
    "dc": ("分治", {
      "divide": "分治法（合併排序、快速排序分析、最近點對、Strassen 等）",
      "select": "選擇演算法（中位數的中位數、隨機選擇）",
    }),
    "dp": ("動態規劃", {
      "sequence": "序列 DP（LCS、編輯距離、LIS）",
      "knapsack": "容量 DP（0/1 背包、找零、子集和）",
      "interval": "區間 DP（矩陣鏈乘、最佳 BST、括號化）",
      "classic": "其他經典 DP（最短路徑型 DP、裝配線、棒切割等）",
      "design": "DP 設計與遞迴關係推導",
    }),
    "greedy": ("貪婪", {
      "greedy": "貪婪法與正確性證明（活動選擇、霍夫曼編碼、分數背包）",
    }),
    "graph": ("圖演算法", {
      "traversal": "BFS／DFS 應用（拓樸排序、強連通元件、雙連通、關節點）",
      "mst": "最小生成樹（Kruskal、Prim、Borůvka）",
      "sssp": "單源最短路徑（Dijkstra、Bellman-Ford、DAG）",
      "apsp": "全點對最短路徑（Floyd-Warshall、Johnson）",
      "flow": "網路流與最小割",
      "matching": "二分匹配與一般匹配",
    }),
    "np": ("計算複雜度", {
      "npc": "P、NP、NP 完全、歸約",
      "approx": "近似演算法",
    }),
    "other_tech": ("其他技巧", {
      "backtrack": "回溯與分支界限",
      "random": "隨機化演算法與機率分析",
      "string": "字串比對（KMP、Rabin-Karp）",
      "lp": "線性規劃與整數規劃",
    }),
    "misc": ("其他", {"other": "演算法其他"}),
  }),
  "co": ("計算機組織", {
    "perf": ("效能", {
      "metrics": "效能指標（CPI、MIPS、執行時間）與 Amdahl 定律",
      "power": "功耗、能源效率與可靠度（DVFS、漏電、MTTF/MTTR）",
    }),
    "isa": ("指令集", {
      "isa": "指令集架構、定址模式、指令格式（MIPS／RISC-V）",
      "asm": "組合語言程式與程序呼叫",
    }),
    "arith": ("計算機算術", {
      "int": "整數表示與運算（補數、溢位、加法器、乘除法）",
      "float": "浮點數（IEEE 754）",
    }),
    "datapath": ("處理器", {
      "single": "單週期與多週期資料路徑、控制",
      "pipeline": "管線化與危障（資料、控制、結構）、forwarding、stall",
      "branch": "分支預測",
      "exception": "例外與中斷的處理器語義（精確例外、EPC、flush）",
      "ilp": "指令層級平行（超純量、動態排程、VLIW）",
    }),
    "memory": ("記憶體階層", {
      "cache": "快取基本（映射方式、位址切分、命中率、AMAT、寫入策略、替換）",
      "dram": "主記憶體技術（DRAM/SRAM/ROM、刷新、bank 與交錯、ECC、記憶體牆）",
      "cache_hierarchy": "多級快取策略（包容性、跨級策略、NUCA）",
      "translation": "硬體位址轉譯（TLB、頁表走訪、VIPT、ASID）",
    }),
    "io": ("輸入輸出與平行", {
      "io": "I/O、匯流排、中斷、DMA、儲存裝置",
      "multicore": "多核心與多處理器架構、平行效能",
      "coherence": "快取一致性協定與記憶體一致性",
      "gpu": "GPU、SIMD/SIMT 與 GPU 記憶體",
    }),
    "logic": ("數位邏輯基礎", {
      "logic": "邏輯閘與組合／循序電路基礎",
    }),
    "misc": ("其他", {"other": "計算機組織其他"}),
  }),
  "os": ("作業系統", {
    "intro": ("基本概念", {
      "structure": "OS 結構、系統呼叫、雙模式、中斷",
      "boot": "開機流程（韌體、bootloader、核心初始化）",
    }),
    "process": ("行程與執行緒", {
      "process": "行程狀態、PCB、行程建立（fork）與 IPC",
      "thread": "執行緒與多執行緒模型",
    }),
    "sched": ("CPU 排程", {
      "sched": "排程演算法（FCFS、SJF、SRTF、RR、優先權、多層佇列）與計算",
      "rt": "即時排程（RM、EDF）",
      "multicore": "多處理器排程（affinity、負載平衡、NUMA）",
    }),
    "sync": ("同步", {
      "cs": "臨界區問題與軟硬體解法（Peterson、test-and-set）",
      "semaphore": "號誌、互斥鎖、監視器與經典同步問題",
    }),
    "deadlock": ("死結", {
      "deadlock": "死結條件、預防、避免（銀行家演算法）、偵測與復原",
    }),
    "memory": ("記憶體管理", {
      "alloc": "連續配置、分段、分頁、分頁表結構",
      "demand_paging": "需求分頁、缺頁處理、有效存取時間、工作集與 thrashing",
      "replacement": "頁面置換演算法（FIFO、LRU、OPT、Clock）與 Belady 異常",
    }),
    "storage": ("儲存與檔案系統", {
      "disk": "磁碟排程、RAID 與大量儲存",
      "ssd": "SSD（FTL、TRIM、寫入放大、磨耗平均）",
      "io": "核心 I/O 子系統（阻塞／非阻塞 I/O、緩衝、spooling、驅動）",
      "fs": "檔案系統實作（配置方式、目錄、空閒空間管理）",
    }),
    "security": ("保護與其他", {
      "protect": "保護、存取控制與安全",
      "virtualization": "虛擬化、容器與隔離機制",
    }),
    "dist": ("分散式系統", {
      "distributed": "分散式系統、交易並行控制與分散式檔案系統",
    }),
    "misc": ("其他", {"other": "作業系統其他"}),
  }),
  "dm": ("離散數學", {
    "logic": ("邏輯與證明", {
      "prop": "命題邏輯與述詞邏輯",
      "proof": "證明方法與數學歸納法",
    }),
    "set": ("集合、關係、函數", {
      "set": "集合與函數（單射、滿射、可數性）",
      "relation": "關係、等價關係、偏序、Hasse 圖、格",
    }),
    "count": ("計數", {
      "basic": "基本計數、排列組合、鴿籠原理",
      "ie": "排容原理與錯排",
      "genfunc": "生成函數",
      "recurrence": "遞迴關係求解",
      "special": "特殊數（Catalan、Stirling、整數分割）",
    }),
    "number": ("數論", {
      "number": "整除、同餘、GCD、模反元素、中國餘數定理",
    }),
    "graph": ("圖論", {
      "basic": "圖的基本性質、度數與握手定理",
      "isomorphism": "圖同構、補圖、自補圖",
      "connectivity": "連通性、割點、割邊",
      "bipartite": "二分圖判定與匹配性質",
      "path": "Euler 與 Hamilton 路徑",
      "planar": "平面圖與著色",
      "tree": "樹的性質與計數",
    }),
    "lang": ("自動機與形式語言", {
      "automata": "有限自動機、正規語言、形式文法與可計算性",
    }),
    "algebra": ("代數結構", {
      "algebra": "群、環、布林代數",
    }),
    "misc": ("其他", {"other": "離散數學其他"}),
  }),
  "la": ("線性代數", {
    "system": ("線性系統", {
      "elim": "高斯消去、列梯形式、解的存在與唯一",
      "matrix": "矩陣運算、反矩陣、LU 分解",
    }),
    "space": ("向量空間", {
      "space": "向量空間、子空間、基底與維度",
      "rank": "秩、零空間、四大基本子空間",
      "transform": "線性變換與矩陣表示、基底變換",
      "geometry": "R³ 向量幾何（外積、三重積）",
    }),
    "det": ("行列式", {
      "det": "行列式性質與計算",
    }),
    "eigen": ("特徵值", {
      "eigen": "特徵值與特徵向量",
      "diag": "對角化、Jordan 形式、Cayley-Hamilton",
      "power": "矩陣函數與冪次（A^n、e^A）",
    }),
    "ortho": ("正交性", {
      "inner": "內積、正交性與正交算子",
      "gs": "Gram-Schmidt 與 QR 分解",
      "ls": "投影與最小平方法",
    }),
    "sym": ("對稱矩陣與分解", {
      "spectral": "對稱矩陣、譜定理、正交對角化",
      "definite": "正定矩陣、二次型、Cholesky",
      "svd": "奇異值分解與擬反矩陣",
    }),
    "misc": ("其他", {"other": "線性代數其他"}),
  }),
}


def build():
    out = {"version": "v1.1", "subjects": []}
    for sid, (sname, units) in T.items():
        us = []
        for uid, (uname, topics) in units.items():
            us.append({"id": f"{sid}.{uid}", "name": uname,
                       "topics": [{"id": f"{sid}.{uid}.{tid}", "name": tn}
                                  for tid, tn in topics.items()]})
        out["subjects"].append({"id": sid, "name": sname, "units": us})
    return out


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    data = build()
    (root / "data" / "taxonomy.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n = sum(len(u["topics"]) for s in data["subjects"] for u in s["units"])
    print("subjects", len(data["subjects"]), "topics", n)
    for s in data["subjects"]:
        print(s["id"], sum(len(u["topics"]) for u in s["units"]))
