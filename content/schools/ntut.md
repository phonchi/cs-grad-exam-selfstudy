## 認識學校
個性：北科考的是用手追程式。程式設計卷給你寫好的 C、C++、Python 程式，要你寫輸出、補空格、找錯；計算機概論卷會穿插網路或資安題。練習時把每個變數的值逐行寫在紙上。{{claim:ntut-style-1}}{{claim:ntut-style-2}}{{claim:ntut-style-4}}
標籤：英文題幹, 現成程式當題材, 計概穿插網路資安
Boss：逐行追蹤機兵｜程式我都替你寫好了，告訴我每一行印出什麼、每個空格該填什麼。編譯器收起來，用手追給我看！{{claim:ntut-style-4}}
- 卷：計算機概論 | 網路與資安題有短答、有選擇，也有整題計算或讀程式。{{claim:ntut-style-2}}
- 卷：程式設計 | 題目給現成的程式，收錄卷未見要求從零寫完整程式。{{claim:ntut-style-4}}

## 風格分析
- 題目用英文出｜兩張卷的題幹以英文為主，中文用在卷首注意事項和部分程式註解，術語直接記英文。{{claim:ntut-style-1}}
- 程式設計卷怎麼練三種語言｜C 練追蹤輸出和補空格，C++ 練從類別定義推輸出，Python 再練看著目標輸出補程式。填完從頭追一次。{{claim:ntut-template-1}}{{claim:ntut-template-2}}{{claim:ntut-template-3}}{{claim:ntut-template-4}}
- 有些題組可以省略解題過程｜計算機概論卷有些資料結構、演算法與離散數學題組寫明不必附理由、證明或詳細過程。先看能省哪一項，小題要求的圖和式子仍要寫。{{claim:ntut-style-3}}
- 是非題先看要不要附理由｜計算機概論卷有些作業系統與資安題組要求判錯時說明原因，有的寫明只訂正拿不到滿分。練習時圈出錯處，寫一行理由。{{claim:ntut-template-8}}
- 紅黑樹的敘述會換題型再出｜紅黑樹與 (2,4) 樹的對應關係出過是非題，也放進單選選項。先圈出題目給的是哪一種樹，再判斷另一種樹是否唯一。{{claim:ntut-style-5}}
近年：計算機概論卷 108 到 110 學年多列離散數學，111 起回到四科。漸近分析與比較式排序後期較常露面，TCP 與 UDP 變少；UML 類別圖題 112 起收錄卷未見。{{claim:ntut-style-6}}

## 攻略卡
- 第一關：prog.oop.class | 先列出各類別的建構子、解構子和虛擬函式，再追物件的變化 {{claim:ntut-template-3}}
- 第二關：prog.basic.expression | 先寫下變數初值，照執行順序更新，遇到輸出就記下結果 {{claim:ntut-template-1}}
- 第三關：co.isa.asm | 先列出變數和暫存器的對照表，再逐行對照 C 與組語 {{claim:ntut-template-5}}
考場：先翻各大題前的說明：計算機概論卷找哪些題組可省理由、哪些是非題要附原因；程式設計卷看要不要抄答案表。{{claim:ntut-style-3}}{{claim:ntut-template-8}}{{claim:ntut-strategy-1}}

## 捷運圖
### C++ 類別與多型
站名：C++ 類別
考點：prog.oop.class, prog.oop.polymorphism
說明：出發！先分清楚哪些函式是虛擬的，再追建構、解構和複製的順序。{{claim:ntut-template-3}}
過關：每個呼叫我都說得出用的是哪個類別的版本。
練習：q:prog.oop.polymorphism-1 | concept:prog.oop.class

### C 運算式追蹤
站名：C 追蹤
考點：prog.basic.expression, prog.basic.control
說明：先照優先序算運算式，再追分支、迴圈和型別轉換，記下每次印出的結果。{{claim:ntut-template-1}}
過關：遮住解答追完一組小題，每格輸出都對。
練習：q:prog.basic.expression-2 | q:prog.basic.control-1

### MIPS 與管線
站名：MIPS 組語
考點：co.isa.asm, co.datapath.pipeline
說明：先練 C 與 MIPS 互譯，再算含分支指令的管線總週期。{{claim:ntut-template-5}}{{claim:ntut-template-6}}
過關：我能把 C 迴圈譯成組語，換一項管線設定能重算總週期。
練習：q:co.isa.asm-2 | concept:co.isa.asm | sim:co#pipeline

### Python 題組
站名：Python
考點：prog.data.containers
說明：先練串列切片和字典更新，再看著指定輸出補片段。{{claim:ntut-template-4}}
過關：我能寫出每一步的串列或字典內容，輸出和執行結果相同。
練習：topic:prog.data.containers

### 遞迴與遞迴式
站名：遞迴追蹤
考點：ds.basic.recursion, algo.analysis.recurrence
說明：程式設計卷練追蹤遞迴呼叫，計算機概論卷練由遞迴式求漸近界。{{claim:ntut-template-4}}{{claim:ntut-template-7}}
過關：我能逐層寫出回傳值，也能畫遞迴樹算每層成本和層數。
練習：q:ds.basic.recursion-1 | q:algo.analysis.recurrence-2

### 指標與 C 填空
站名：指標填空
考點：prog.memory.pointers, prog.data.strings
說明：由宣告、呼叫和流程反推每個空格，先練指標，再練字串。{{claim:ntut-template-2}}
過關：遮住答案補完一支鏈結串列程式，每格都講得出理由。
練習：q:ds.linear.linkedlist-2 | q:prog.memory.pointers-1 | concept:prog.data.strings

### 作業系統是非
站名：作業系統
考點：os.memory.alloc, os.process.thread
說明：記憶體配置、執行緒的敘述逐句判真偽。{{claim:ntut-template-8}}
過關：拿一組敘述，每句我都寫得出一行理由。
練習：q:os.process.thread-2 | concept:os.memory.alloc

### 子網路與資安
站名：網路資安
考點：net.internet.addressing, sec.crypto.publickey
說明：最後一站！先切子網路，再練加密與簽章各用哪把金鑰。{{claim:ntut-style-2}}
過關：給我原網段和要均分的子網路數，我能寫出新遮罩和各子網路範圍。
練習：q:net.internet.addressing-1 | q:sec.crypto.publickey-1 | sim:net#subnet

## 招式
### C 輸出追蹤小題群 {{claim:ntut-template-1}}
看到：C 程式含多個小函式，題目要你逐格寫出 printf 的輸出。
出手：先列出變數初值，沿著呼叫順序追蹤。函式改了陣列或指標所指的資料，回到呼叫端也要記得更新。
交卷：依標號填入各次輸出。
小心：遇到越界或讀取未初始化的資料，先指出問題。若輸出無法確定，別把猜測寫成唯一答案。{{claim:ntut-trap-5}}
練習：q:prog.basic.expression-2 | q:prog.basic.control-1

### C 程式填空 {{claim:ntut-template-2}}
看到：一段挖了空格的 C 程式，有的附功能說明或範例輸出。
出手：先圈出空格前後的宣告和呼叫，判斷這格要填型別、運算式、敘述還是初值，再沿著控制流程推回去。
交卷：每格的程式片段，按題號填。
小心：有範例輸出就從頭驗一次。遇到堆疊題，另外記下每步的頂端位置、堆疊內容與輸出。{{claim:ntut-strategy-2}}
練習：q:ds.linear.linkedlist-2 | q:prog.memory.pointers-1 | concept:ds.linear.stack

### C++ 類別追蹤 {{claim:ntut-template-3}}
看到：類別定義加一段主程式，問指定敘述執行時畫面印出什麼。
出手：第一筆替每個類別列一張小表：哪些成員函式是虛擬的、建構和解構各印什麼。再逐行追物件的狀態、複製和生命週期。
交卷：寫出或選出每格的畫面輸出。
小心：用基底指標或參考操作衍生物件時，同名的非虛擬成員函式看宣告型別決定版本。115 改成從選項裡挑答案，先自己追完再對選項。{{claim:ntut-trap-3}}
練習：q:prog.oop.polymorphism-1

### Python 題組 {{claim:ntut-template-4}}
看到：一段 Python 程式，要你寫輸出，或給你目標輸出要你補寫、修正片段。
出手：先列出變數和容器的初值。遇到函式呼叫，記下參數、回傳值和被改動的資料。遇到生成式，先辨認要建立哪種容器；遇到切片，照起點、終點和步長寫出結果。
交卷：印出的內容，或補上的程式碼。
小心：反推題先看目標輸出的格式，再決定空格裡的常數和運算子。
練習：topic:prog.data.containers

### C 與 MIPS 互譯 {{claim:ntut-template-5}}
看到：一段 C 或 MIPS 程式，要你指出呼叫錯誤、寫出等價程式，或補選空格。
出手：第一筆寫對照表：變數在哪個暫存器、陣列起點在哪裡。陣列題先對位移；有程序呼叫再檢查堆疊框和返回位址有沒有存好。
交卷：修正後的組語、等價的 C，或空格的值與選項。
小心：遇到指令字和組語互換，先認清楚題目要你往哪個方向轉。{{claim:ntut-strategy-3}}
練習：q:co.isa.asm-2 | concept:co.isa.asm

### 管線總週期計數 {{claim:ntut-template-6}}
看到：一段含分支的 MIPS 指令，加上前遞、分支判定階段和預測方式的條件。
出手：先抄下前遞條件、分支判定階段和預測規則。照實際執行順序畫時序表，標出停頓和猜錯後要取消的指令。
交卷：總週期數，部分題另外要列停頓週期。
小心：遇到動態預測器，從題目給的初始狀態開始，每次分支判定後更新。模擬器可以先拿來比較有無前遞的差別。
練習：sim:co#pipeline | concept:co.datapath.pipeline

### 遞迴式求漸近界 {{claim:ntut-template-7}}
看到：一條遞迴式，子問題的規模是原來的固定比例。
出手：第一筆寫出三個量：分成幾個子問題、規模縮成幾分之幾、非遞迴項是什麼。比較各層成本後寫漸近界，可用主定理。
交卷：漸近界；題組寫明不必附理由時只交答案。
小心：111、115 出過遞減型和開根號型，主定理套不上，要另外練展開和變數代換。
練習：q:algo.analysis.recurrence-2 | concept:algo.analysis.recurrence

### 作業系統與資安的是非附理由 {{claim:ntut-template-8}}
看到：一串排程、執行緒、記憶體與檔案配置或密碼學的敘述，要你逐句判真偽。
出手：第一筆圈出每句的限定詞，例如「所有」「只靠」「完全」。判錯就在下一行寫出錯在哪裡、正確的說法是什麼。
交卷：每句的真偽，判錯的附原因。
小心：計算機概論卷有的學年寫明只訂正不給滿分，理由要寫。112、113 的作業系統題也出過單選，作答形式看當年的題示。
練習：concept:os.memory.alloc | concept:os.sched.sched

## Boss
### C 迴圈譯成 MIPS 的填空題 {{claim:ntut-template-5}}
外觀：計算機概論卷的計組題，給一段存取陣列的 C 迴圈和挖了空格的組語。
拆法：
1. 第一筆寫對照表：兩個變數和陣列起點各在哪個暫存器。
2. 每行組語旁邊註明對應 C 的哪個動作：算位址、讀元素、比較、改索引、跳回。
3. 空格在哪一行，就回頭看前面幾行已經算好什麼，再決定這格的值。
提示：讀元素前，位址算完了嗎？迴圈改的是索引還是位址？
挑戰：q:co.isa.asm-2

## 地雷
- case 少了 break｜程式會繼續往下執行到跳出或結束，有的 default 還會蓋掉前面的結果。用箭頭把實際走過的 case 連起來。{{claim:ntut-trap-1}}
- 輸出指定小數位｜先看除法兩邊運算元的型別，再分清楚取餘、明示轉型，以及指定或回傳時的轉型，各在哪一步發生。{{claim:ntut-trap-2}}
- 傳值和傳指標並列｜傳入值、修改指標所指的資料、改動區域指標，三種效果不同。在呼叫端的變數旁邊寫下呼叫後實際留下的值再作答。{{claim:ntut-trap-4}}
- 歸約題換推論方向｜先畫箭頭標出誰轉換成誰，再寫上轉換要花的成本。接著才判斷困難度、上界或下界能不能推到另一方。{{claim:ntut-trap-6}}
- 碎裂和配置方式配錯｜作業系統是非題會把外部碎裂配給分頁、內部碎裂配給分段或連續配置，有的在同一句裡對調。先各寫一行正確的配對再讀題。{{claim:ntut-trap-7}}

## 考場流程
1. 讀規定｜先讀卷首注意事項，再圈出寫明可省理由的題組。{{claim:ntut-style-1}}{{claim:ntut-style-3}}
2. 圈題號｜計算機概論卷先圈要附原因的是非題。複選題逐組看規定：107 的 1(1)、110 的二(3) 要全對才得分；115 第 9～12 題依指定數量作答，錯選扣分。{{claim:ntut-template-8}}{{claim:ntut-trap-8}}
3. 抄答案表｜程式設計卷若寫明要抄表，先抄到答案卷再追蹤。{{claim:ntut-strategy-1}}
4. 逐格核對｜填完對題號；有範例輸出就拿來再驗一次。{{claim:ntut-template-2}}

## 作答節奏
- 程式設計卷小題很多｜115 有四十五小題，每格 1 到 3 分。一格卡超過 3 分鐘就先跳，後面的格子多半不靠它。
- 同一段程式一次追完｜先把整段程式的變數表畫好，再填這一段的所有空格，不要每格從頭追。{{claim:ntut-template-2}}
- 計算機概論卷先拿短答｜網路、資安和名詞短答一題約兩三分鐘，會就寫、不會就跳，把時間留給演算法和計算。{{claim:ntut-style-2}}
- 是非題的理由寫一行就好｜先圈出錯的那個字，再寫一句正確說法。{{claim:ntut-template-8}}
練法：拿 115 程式設計卷，限時 100 分鐘，C、C++、Python 三段各記一次時間。最慢的那一種語言，接下來一週每天追一段。

## 一起練
依本站收錄卷比較，北科沒有整體相近的學校。同考點可互練：C 追蹤找中山，C++ 多型找中正，遞迴找中興，鏈結串列填空找臺師大。
