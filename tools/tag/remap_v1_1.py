"""分類法 v1.1 的一次性改標：把 gap／misc 題改到新考點（主標換掉，副標保留），並移除 gap flag。"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
M = {
 "dm.lang.automata": ["nccu-106-dm_la|4(a)","nccu-106-dm_la|4(c)","nccu-107-dm_la|11","nccu-109-dm_la|1","nchu-107-ds_algo_co_os|1-A-3",
   "nchu-112-dm_la-A|11(a)","nchu-112-dm_la-A|11(b)","nchu-113-dm_la-A|2","ncu-109-dm_la|46","nsysu-111-dm|2","nsysu-114-dm|5"],
 "algo.other_tech.lp": ["nccu-108-dm_la|10","nccu-109-dm_la|7","nchu-112-ds_algo-A|D-IV","ntu-113-ds_algo|13(c)","ntu-114-ds_algo|16"],
 "co.memory.dram": ["ncu-112-os_co|6","ncu-114-os_co|2","ncu-114-os_co|3","ncu-114-os_co|5","nsysu-107-co|8.1","nsysu-107-co|8.2","nsysu-107-co|8.3",
   "nsysu-107-co|8.4","nsysu-109-co|7","nsysu-112-co|2.1","nsysu-112-co|2.2","nsysu-112-co|2.3","nsysu-114-co|1.1","nsysu-114-co|1.2",
   "ntut-113-ds_algo_os_co|7(7)","nchu-107-ds_algo_co_os|1-A-8"],
 "co.perf.power": ["ntu-113-co_os|1","ntu-115-co_os|Q12","ntnu-111-co_os|7"],
 "os.dist.distributed": ["nccu-107-os|7(1)","nccu-107-os|7(2)","nccu-109-os|1(6)","nccu-110-os|1(3)","nsysu-113-os_ds|7","ntu-106-co_os|14",
   "ntu-108-co_os|8(b)","ntu-108-co_os|8(c)","ntu-113-co_os|9J","nccu-111-os|3"],
 "la.space.geometry": ["ccu-113-dm_la|1","nchu-111-dm_la-A|II-TF2"],
 "la.sym.svd": ["ntu-106-dm_la|5","ntu-109-dm_la|10"],
 "algo.graph.traversal": ["ncu-110-ds_algo|10"],
 "os.memory.alloc": ["nccu-109-os|1(1)"],
 "ds.sort.compare": ["ntut-113-ds_algo_os_co|4(3)"],
 "co.io.gpu": ["ntu-107-co_os|5"],
 "algo.other_tech.backtrack": ["ncu-106-ds_algo|6(hill climbing)","ncu-106-ds_algo|6(best-first)"],
 "algo.dc.divide": ["ntu-115-ds_algo|9"],
}
want = {k: t for t, ks in M.items() for k in ks}
done = set()
for pid in sorted({k.split("|")[0] for k in want}):
    f = ROOT / "data/questions" / f"{pid}.jsonl"
    rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in rows:
        k = f"{pid}|{r['qno']}"
        if k in want:
            new = want[k]
            rest = [t for t in r["topics"][1:] if t != new and ".misc." not in t]
            if r["topics"][0] != new and ".misc." not in r["topics"][0] and r["topics"][0] not in rest:
                rest = [r["topics"][0]] + rest   # 原主標是正規考點時降為副標
            r["topics"] = [new] + rest[:1]
            r["flags"] = [x for x in r.get("flags", []) if x != "gap"]
            r["summary"] = r["summary"].split("〔缺：")[0]
            done.add(k)
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
missing = set(want) - done
print("remapped", len(done), "missing", sorted(missing))
