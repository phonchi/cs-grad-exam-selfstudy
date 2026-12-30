"""四張主圖：作業系統全貌、排程四法、有限等待、前遞與停頓。每張依寬度各排一次版。

數字來自 hw_figures.schedule／stats、hw_os.BOUNDED、hw_co.mips；這裡只負責畫。
"""
from fx import (KEY_DARK, KEY_DASH, KEY_HOT, KEY_LINE, KEY_WAIT, box, by_width, card, group, hatch, legend, line, svg, text, width)
from hw_figures import average, frac, schedule, stats

# ---- 作業系統全貌 ----
LINKS={"A":(("proc","行程"),("sched","排程")),"B":(("sync","同步"),("page","分頁"),("fault","缺頁")),"C":(("boot","系統呼叫與中斷"),("file","磁碟與檔案"))}
ACTS=(("A","拿到 CPU","排隊、執行、時間到換人",(("fork()","生出子行程"),("排隊","進就緒佇列"),("上 CPU","輪到它執行"),("換人","時間到，回去排隊")),("系統呼叫","分派","計時中斷","")),
("B","存取記憶體","位址要先翻譯，沒有就去補",(("讀寫變數","程式算 count++"),None,("查分頁表","查到就直接做完"),("補頁","通常從磁碟搬")),("讀寫記憶體","","不在記憶體：缺頁","重做指令")),
("C","等磁碟讀檔","等的時候把 CPU 讓出去",(("read()","想讀一個檔案"),("去等待","先讓別人跑"),("磁碟讀檔","要好幾毫秒"),("回就緒","接回 A 第 2 步")),("系統呼叫","交代磁碟","磁碟中斷","")))
WHY={"1":"fork() 複製出一個子行程，要靠核心幫忙，所以走系統呼叫。","2":"新行程先進就緒佇列：可以跑了，但還沒輪到。","3":"排程器選中它，分派器把 CPU 交給它。","4":"時間片用完，計時器發中斷，核心把它換下來，放回佇列。","5":"程式讀寫變數。同一行程的執行緒共用 count，同時改會互相蓋掉，要做同步。","6":"硬體拿虛擬位址查分頁表，換成實體位址。查得到就直接做完，不必進核心。","7":"分頁不在記憶體，硬體發出缺頁例外。核心把分頁補好（多半從磁碟搬；第一次用的空白頁不必），再讓那道指令重做一次。","8":"讀檔要動到裝置，程式不能自己來，要用系統呼叫。","9":"磁碟很慢，核心讓這個行程去等待，CPU 給別人用。","10":"磁碟自己讀檔，這段時間不佔 CPU。","11":"讀完了，磁碟發中斷。行程回到就緒，重新排隊，不是馬上執行。"}
def act(a,first):
    key,title,sub,nodes,labels=a; w,x1,x2,bw=318,38,190,122
    ys=(10,104,198); names=("程式","核心","硬體"); body="".join(box(0,y-6,w,76,"band",9)+text(18,y+24,n[0],"m t13 b")+text(18,y+42,n[1],"m t13 b") for y,n in zip(ys,names))
    pos=((x1,ys[0]),(x1,ys[1]),(x1,ys[2]),(x2,ys[1])); h=60; num={}; k=first; out=""
    for i,n in enumerate(nodes):
        if n: num[i]=k;k+=1
    c1,c2=x1+bw/2,x2+bw/2
    def lab(x,y,s,hot,a="start"):
        if not s: return ""
        wd=width(s,13)+8; x0=x if a=="start" else x-wd/2
        return f'<rect x="{x0:g}" y="{y-13:g}" width="{wd:g}" height="18" rx="4" fill="#faf9f5"/>'+text(x0+4,y+1,s,"t13 "+("c" if hot else "m"),"start")
    def edge(i,j,pts,s,hot,lx,ly,a="start",dash=False): return group(f"{num[i]} {num[j]}",line(pts,hot,dash)+lab(lx,ly,s,hot,a))
    if nodes[1]:
        out+=edge(0,1,[(c1,ys[0]+h),(c1,ys[1]-1)],labels[0],True,c1+7,ys[1]-13)
        out+=edge(1,2,[(c1,ys[1]+h),(c1,ys[2]-1)],labels[1],False,c1+7,ys[2]-13)
    else: out+=edge(0,2,[(c1,ys[0]+h),(c1,ys[2]-1)],labels[0],False,c1-34,ys[1]+34,dash=False)
    out+=edge(2,3,[(x1+bw,ys[2]+30),(c2,ys[2]+30),(c2,ys[1]+h+1)],labels[2],True,c2+(-width(labels[2],13)/2-4),ys[2]+50)
    if key=="A": out+=edge(3,1,[(x2,ys[1]+30),(x1+bw+1,ys[1]+30)],"",False,0,-99); out+=group(f"{num[3]} {num[1]}",lab(190,ys[2]-13,labels[3],False,"mid"))
    if key=="B": out+=edge(3,0,[(c2,ys[1]),(c2,ys[0]+30),(x1+bw+1,ys[0]+30)],labels[3],False,c2-30,ys[0]+17)
    for i,n in enumerate(nodes):
        if not n: continue
        x,y=pos[i]; q=num[i]
        out+=group(f"{q}",box(x,y,bw,h,"box" ,9)+f'<circle cx="{x+16}" cy="{y+20}" r="10" class="dark"/>'+text(x+16,y+25,q-first+1,"w t13")+text(x+31,y+25,n[0],"b t16" if width(n[0],16)<96 else "b","start")+text(x+11,y+47,n[1],"m t13","start"),str(q),f"{key}{q-first+1} {n[0]}")
    more="、".join(f'<a href="#step-{code}">{name}</a>' for code,name in LINKS[key])
    return f'<div class="pane"><p><span class="no">{key}</span>{title}<small>{sub}</small></p>{svg(w,262,title,body+out,"group")}<p class="links">細看：{more}</p></div>',k

def os_map():
    k,panes=1,""
    for a in ACTS:
        pane,k=act(a,k); panes+=pane
    key=legend(((KEY_HOT(),"<b>進入核心</b>：程式請求、指令出狀況、裝置通知"),(KEY_LINE(),"其他交接")),True)
    return card("一支程式從出生到讀完檔案，會用<b>三種方式進入核心</b>",f'<div class="grid three">{panes}</div>{key}',
        "三種方式是：程式主動請求（<b>系統呼叫</b>）、指令出狀況（<b>例外</b>）、裝置通知（<b>中斷</b>）。有的課本把前兩種都叫陷阱（trap），看題目怎麼定義。",
        ["os/process","os/kernel","os/system call","os/exception","os/page fault","os/interrupt","os/CPU","os/page table","os/ready queue","os/dispatch","os/time slice"],
        "作業系統・整科全貌",{"_":"A、B、C 各自從 1 開始讀。點任何一格，看它在做什麼、前後接到哪裡。",**WHY})


# ---- 排程四法 ----
ZH={"FCFS":"先到先做","SJF":"最短先做，不可搶占","SRTF":"剩最短先做，可搶占","RR":"輪流，時間片 2"}
def sched_svg(w,phone,pdf=False):
    from hw_os import ARRIVE, JOBS
    rows=[]
    for p in ZH:
        s,_=schedule(JOBS,p); rows.append((p,s,stats(JOBS,s)))
    left,right=(14,14) if phone else (142,150) if pdf else (190,196); x=lambda v:left+v*(w-left-right)/9
    best={m:min(average(r[2],m) for r in rows) for m in("waiting","response")}
    y0=92 if phone or pdf else 78; step=112 if phone else 82; bar=34; bottom=y0+step*4-(18 if phone else 26); body=""
    cl={"P1":("p1","w"),"P2":("p2","b"),"P3":("p3","b")}
    body+=text(x(0) if phone else 8,16,"到達時刻與需要的 CPU 時間" if not phone else "到達時刻／需要的 CPU 時間","m t13","start")
    y0=108; bottom=y0+step*4-(18 if phone else 26); need={n:b for n,_,b in JOBS}
    for n,a in ARRIVE:
        cx=x(a); hot=n=="P3"
        d=f"M{cx:g} 54V{bottom:g}" if not phone else f"M{cx:g} 54V88"+"".join(f"M{cx:g} {y0+22+z*step}v{bar+(26 if hot else 6)}" for z in range(4))
        body+=group(n,f'<path class="tick{" hot2" if hot else ""}" d="{d}"/>'+box(cx-1,26,30,26,cl[n][0],13)+text(cx+14,44,n,cl[n][1]+" t13")+text(cx+5,69,f"{a} 到","m t13","start")+text(cx+5,86,f"要 {need[n]}","m t13","start"),n,f"行程 {n}")
    for i,(p,segs,st) in enumerate(rows):
        y=y0+i*step+(26 if phone else 0)
        aw,ar=average(st,"waiting"),average(st,"response")
        if phone:
            body+=text(0,y-9,p,"b t16 mono","start")+text(width(p,16)+12,y-9,ZH[p],"m t13","start")
            body+=text(w,y-9,"@@","b t16","end").replace("@@",f'<tspan class="m2">等 </tspan><tspan class="{"c" if aw==best["waiting"] else ""}">{frac(aw)}</tspan><tspan class="m2">　回 </tspan><tspan class="{"c" if ar==best["response"] else ""}">{frac(ar)}</tspan>')
        else:
            body+=text(8,y+15,p,"b t20 mono","start")+text(8,y+36,ZH[p],"m t13","start")
            for cx,v,m in((w-(106 if pdf else 138),aw,"waiting"),(w-(34 if pdf else 46),ar,"response")):
                hot=v==best[m]
                body+=(box(cx-34,y-3,68,40,"hot",8) if hot else "")+text(cx,y+24,frac(v),"t20 "+("c" if hot else "b"))
        for n,s,e in segs:
            body+=group(n,box(x(s)+.8,y,x(e)-x(s)-1.6,bar,cl[n][0],5)+text((x(s)+x(e))/2,y+22,n,cl[n][1]))
        for v in sorted({t for _,s,e in segs for t in(s,e)}): body+=text(x(v),y+bar+15,v,"s t13 halo")
        f=min(s for n,s,_ in segs if n=="P3"); yy=y+bar+22
        if f>2: body+=group("P3",f'<path class="e hotln" d="M{x(2):g} {yy-3}v6h{x(f)-x(2):g}v-6"/>'+("" if phone else f'<rect x="{(x(2)+x(f))/2-31:g}" y="{yy-7}" width="62" height="18" rx="4" fill="#fff"/>')+text((x(2)+x(f))/2,yy+(19 if phone else 7),f"P3 等 {f-2}","c t13"))
        else: body+=group("P3",text(x(2)+16,yy+7,"P3 不用等","c t13","start"))
    if not phone: body+=text(w-(106 if pdf else 138),16,"平均等待","m t13")+text(w-(34 if pdf else 46),16,"平均回應","m t13")
    else: body+=text(w,16,"平均等待｜平均回應","m t13","end").replace("平均等待｜平均回應","") 
    return svg(w,y0+step*4+(-6 if phone else -4),"四種排程法的甘特圖",body)

def sched_compare():
    body='<p class="given">題目條件：RR 時間片 2；同一時刻有人到達、有人被換下，新到的先排。</p>'+by_width(sched_svg(960,False),sched_svg(620,False,True),'<p class="given">每列右邊：平均等待、平均回應</p>'+sched_svg(340,True))
    return card("同一批行程，短短的 P3 可能<b>等 6</b>，也可能<b>完全不用等</b>",body,
        "FCFS 讓長的 P1 擋在前面，短的都得等，這叫<b>護航效應</b>。RR 的平均等待沒有變少，但大家很快就輪到第一次。",
        ["os/FCFS","os/SJF","os/SRTF","os/RR","os/waiting time","os/response time","os/preemptive","os/time slice","os/convoy effect"],"作業系統・CPU 排程",
        {"_":"點 P1、P2、P3，看同一個行程在四種排法裡的位置。","P1":"P1 在 0 到達，要 5。SRTF 和 RR 都會中途把它換下來。","P2":"P2 在 1 到達，要 3。","P3":"P3 在 2 到達，只要 1。從 2 等到第一次執行：FCFS 等 6、SJF 等 3、SRTF 等 0、RR 等 2。"})


# ---- 有限等待 ----
BW=(("只用 test_and_set 搶鎖","鎖一放開，大家重新搶","沒有上限","","P0 每次都可能搶輸。","110"),("Peterson 演算法","兩人互相禮讓，turn 後寫的先讓","最多 1 次","","兩人同時舉手，turn 讓 P1 先進；P1 出來後必須讓 P0。","111"),("waiting[] 依編號交棒","交棒順序 P1 → P2 → P0","最多 n−1 次","","3 個行程最多 2 次，這裡只發生 1 次。","111"),("嚴格交替","一定要輪流，用 turn 記輪到誰","進展不成立","插隊最多 1 次","P1 不想進，輪到它的 turn 就卡著，P0 進不去。","101"))
def conds(m): return '<ul class="cond">'+"".join(f'<li class="{"y" if v=="1" else "x"}">{n} {"✓" if v=="1" else "✗"}</li>' for n,v in zip(("互斥","進展","有限等待"),m))+'</ul>'
def lanes_bw(t,rows,w):
    left=34 if w<400 else 40; n=len(rows[0][1]); z=(w-left-2)/n; body=""; st=rows[0][1].index("W"); hh=len(rows)*46
    for i,(name,s) in enumerate(rows):
        y=28+i*46; body+=text(4,y+23,name,"b t16","start"); j=0
        body+=box(left,y,w-left-2,34,"ghost",6)
        while j<n:
            k=j
            while k+1<n and s[k+1]==s[j]: k+=1
            x,wd=left+j*z,z*(k-j+1)
            if s[j]=="W": body+=hatch(x+1,y,wd-2,34,5)+(f'<rect x="{x+wd/2-17:g}" y="{y+8}" width="34" height="19" rx="4" fill="#fff"/>'+text(x+wd/2,y+22,"在等","t13 m") if wd>70 else "")
            if s[j]=="C": body+=box(x+1,y,wd-2,34,"dark",5)+text(x+wd/2,y+22,"在裡面" if wd>50 else "進","w t13")
            if s[j].isdigit(): body+=box(x+1,y,wd-2,34,"hot",5)+text(x+wd/2,y+24,"①②③④"[int(s[j])-1],"c t20")
            j=k+1
    body=f'<path class="tick hot2" d="M{left+st*z:g} 20V{28+hh-8}"/>'+body+text(left+st*z-4 if st<3 else left+st*z,14,"從 P0 舉手開始數","c t13","start")
    if t.startswith("只用") and w>400: body+=text(w-4,14,"…還會繼續","m t13","end")
    return svg(w,28+hh-6,t,body)

def bounded_waiting():
    from hw_os import BOUNDED
    panes=""
    for (t,sub,num,sm,ver,mk),(_,_,rows,_,_) in zip(BW,BOUNDED):
        large,mid,small=(lanes_bw(t,rows,w) for w in (440,306,306))
        panes+=f'<div class="pane"><div class="head"><p>{t}<small>{sub}</small></p><p class="big">{num}{f"<small>{sm}</small>" if sm else ""}</p></div>{by_width(large,mid,small)}<p class="verdict">{ver}</p>{conds(mk)}</div>'
    key=legend(((KEY_WAIT(),"想進，在等"),(KEY_DARK(),"在臨界區裡"),(svg(34,18,"",box(1,1,32,16,"hot",4)+text(17,14,"①","c t13")),"P0 舉手後，別人又進去（插隊）")))
    return card("有限等待：P0 舉手之後，別人<b>最多能插隊幾次</b>？",key+f'<div class="grid two">{panes}</div>',
        "有限等待數的是<b>次數</b>，不是等多久。次數有固定上限才算成立；有的考卷改用「終究會輪到」來定義，作答先看題目。",
        ["os/critical section","os/mutual exclusion","os/progress","os/bounded waiting","os/test_and_set","!n|行程數=一起搶臨界區的行程有幾個","!Peterson|Peterson 演算法=兩個行程用 flag 和 turn 互相禮讓的解法","!turn|輪到誰=記現在該讓誰進的共用變數","!waiting[]|等待陣列=記誰在等；出來的人照編號找下一個"],"作業系統・同步")


# ---- 前遞與停頓 ----
def stall_cols(p): return sorted({c for _,s in p["rows"] for c,v in enumerate(s,1) if v.endswith("*")})
def cell(x,y,w,h,s,hot=False):
    if not s: return box(x,y,w,h,"ghost",5)
    if s.endswith("*"): return hatch(x,y,w,h,5)+f'<rect x="{x+w/2-min(32,w-4)/2:g}" y="{y+h/2-10:g}" width="{min(32,w-4):g}" height="20" rx="4" fill="#fff"/>'+text(x+w/2,y+h/2+5,s[:2]+("讀" if s.endswith("!*") else "等"),"m b t13")
    return box(x,y,w,h,"hot" if hot else "box",5)+text(x+w/2,y+h/2+5,s,"mono b"+(" t13" if w<44 else ""))
def pipe_h(p,name,w=960):
    left,n=(74 if w>700 else 42),11; z=(w-left-2)/n; h=40; gap=36; top=60; body=""; x=lambda c:left+(c-1)*z; rows=p["rows"]; H=top+3*h+2*gap
    for i,c in enumerate(stall_cols(p),1): body+=f'<rect class="band" x="{x(c)+1:g}" y="4" width="{z-2:g}" height="50" rx="8"/>'+text(x(c)+z/2,22,"停"+"①②③④"[i-1],"c")
    body+=text(4,46,"拍","m t13","start")+"".join(text(x(c)+z/2,46,c,"b" if c in(p["cycles"],) else "m") for c in range(1,n+1))
    y=lambda i:top+i*(h+gap); hot={(a,s) for a,s,b,e,_ in p["arrows"] if e>s}|{(b,e) for a,s,b,e,_ in p["arrows"] if e>s}; ar=""
    for i,(op,s) in enumerate(rows):
        body+=text(4,y(i)+26,op,"mono b t16","start")
        for c in range(1,n+1):
            v=s[c-1] if c<=len(s) else ""; body+=cell(x(c)+(3 if w>700 else 1.5),y(i),z-(6 if w>700 else 3),h,v,(i,c) in hot)
    for a,s,b,e,reg in p["arrows"]:
        if e>s: pts=[(x(s)+z*.7,y(a)+h),(x(s)+z*.7,y(a)+h+gap/2),(x(e)+z*.3,y(a)+h+gap/2),(x(e)+z*.3,y(b)-1)]; lab=(x(e)+z*.3+10,f"{reg} 直接送過去")
        else: pts=[(x(s)+z/2,y(a)+h),(x(s)+z/2,y(b)-1)]; lab=(x(s)+z/2+10,f"{reg} 寫回後才讀得到")
        ar+=line(pts,e>s,e==s)+f'<rect x="{lab[0]-3:g}" y="{y(a)+h+gap/2-10:g}" width="{width(lab[1],13)+8:g}" height="19" rx="4" fill="#faf9f5"/>'+text(lab[0],y(a)+h+gap/2+5,lab[1],"t13 "+("c" if e>s else "m"),"start")
    return svg(w,H+10,name,body+ar)
def pipe_v(p,name):
    w,left,n=160,30,11; z=(w-left)/3; h=34; gp=18; top=46; body=""; y=lambda c:top+(c-1)*(h+gp); st=stall_cols(p); hot={(a,s) for a,s,b,e,_ in p["arrows"] if e>s}|{(b,e) for a,s,b,e,_ in p["arrows"] if e>s}
    for i,(op,_) in enumerate(p["rows"]): body+=text(left+z*i+z/2,32,op,"mono b")
    for c in range(1,n+1):
        if c in st: body+=f'<rect class="band" x="0" y="{y(c)-3}" width="{left}" height="{h+6}" rx="6"/>'+text(left/2,y(c)+14,c,"b t13")+text(left/2,y(c)+30,"停"+"①②③④"[st.index(c)],"c t13")
        else: body+=text(left/2,y(c)+22,c,"m t13")
        for i,(_,s) in enumerate(p["rows"]):
            v=s[c-1] if c<=len(s) else ""; body+=cell(left+z*i+6,y(c),z-12,h,v,(i,c) in hot).replace("mono b t13","mono b t13")
    ar="".join(line([(left+z*a+z*.7,y(s)+h),(left+z*a+z*.7,y(s)+h+gp*.3),(left+z*b+z*.4,y(s)+h+gp*.3),(left+z*b+z*.4,y(e)-1)],True).replace("Q","Q") if e>s else line([(left+z*(a+1)-6,y(s)+h/2),(left+z*b+5,y(s)+h/2)],False,True) for a,s,b,e,_ in p["arrows"])
    return svg(w,y(n)+h+4,name,body+ar)

def pipeline_time():
    from hw_co import LOAD_USE, mips
    fast,slow=mips(LOAD_USE,True),mips(LOAD_USE,False)
    for a,s,b,e,_ in slow["arrows"]:
        if e==s: slow["rows"][b][1][e-1]="ID!*"      # 停在 ID，但這一拍已經讀到值
    runs=(("有前遞：算好就直接送","有前遞",fast,"ok"),("沒有前遞：等寫回暫存器","沒有前遞",slow,""))
    note=lambda p:f'第一道 5 拍＋後兩道各 1 拍＋停 {p["stalls"]} 拍'
    code='<ul class="code lazy-math mathjax_ignore"><li><span>lw <em>$t0</em>, 0($s0)</span><small>讀記憶體，寫進 $t0</small></li><li><span>add <u>$t1</u>, <em>$t0</em>, $s1</span><small>要用剛讀到的 $t0（RAW）</small></li><li><span>sub $t2, <u>$t1</u>, $s2</span><small>要用剛算好的 $t1（RAW）</small></li></ul>'
    wide=lambda W:'<div class="stack">'+"".join(f'<div class="pane"><div class="head"><p>{t}<small>{note(p)}</small></p><p class="big {c}">{p["cycles"]} 拍</p></div>{pipe_h(p,t,W)}</div>' for t,_,p,c in runs)+'</div>'
    narrow='<div class="grid pair">'+"".join(f'<div class="col"><p>{t}<br><span class="big {c}">{p["cycles"]} 拍</span><small>5＋2＋停 {p["stalls"]}</small></p>{pipe_v(p,t)}</div>' for _,t,p,c in runs)+'</div>'+legend(((KEY_HOT(),"$t0、$t1 直接送過去"),(KEY_DASH(),"寫回後，同一拍才讀得到")),True)
    return card("前遞省下 3 拍，但 <b>lw 後面馬上要用，還是得停 1 拍</b>",code+f'<div class="lazy-math mathjax_ignore">{by_width(wide(960),wide(600),narrow)}</div>',
        "數停頓要看<b>有幾拍</b>，不是有幾格：同一拍兩道都在等，只算 1 拍。「ID等」是卡在 ID 級。這裡假設暫存器同一拍先寫後讀。",
        ["co/IF","co/ID","co/EX","co/MEM","co/WB","co/forwarding","co/stall","co/bubble","co/RAW"],"計算機組織・管線")
