## 型別與運算式
- type | data type | 型別 | 資料型態; 陸：類型 |  | prog.basic.types
- cast | type cast; type casting; type conversion | 轉型 | 型別轉換; 陸：類型轉換 | 明寫出來的型別轉換；編譯器自動做的叫隱式轉換 | prog.basic.types
- declaration | declare | 宣告 | 陸：聲明 | 說明名稱和型別；定義 definition 才給出完整內容 | prog.basic.types
- scope |  | 有效範圍 | 作用域; 範疇; 可視範圍 | 一個名字在程式哪些地方可以用 | prog.basic.types
- local variable |  | 區域變數 | 陸：局部變量 | 只在宣告的區塊內能用；加 static 的會保留值 | prog.basic.types
- static variable |  | 靜態變數 | 陸：靜態變量 | 只初始化一次，函式結束後值仍保留 | prog.basic.types
- enumeration | enum | 列舉 | 陸：枚舉 | 替一組整數常數取名字，預設從 0 開始遞增 | prog.basic.types
- operator |  | 運算子 | 陸：運算符; 陸：操作符 | 表示運算的符號，例如 `+`、`==`、`&&` | prog.basic.expression
- precedence | operator precedence | 優先順序 | 優先權; 陸：優先級 |  | prog.basic.expression
- associativity | | 結合性 |  |  | prog.basic.expression
- short-circuit evaluation | short circuit | 短路求值 | 捷徑求值 |  | prog.basic.expression
- side effect |  | 副作用 |  |  | prog.basic.expression
- bitwise operator | bitwise operation | 位元運算子 | 逐位元運算子; 陸：位運算符 | 逐個位元做 AND、OR、XOR、反相與左右移 | prog.basic.expression
- integer promotion |  | 整數提升 | 整數晉升 | 運算前把 char、short 這類小型別先轉成 int | prog.basic.expression
- overflow | integer overflow | 溢位 | 陸：溢出 | 結果超出型別能表示的範圍；C 的有號溢位是未定義行為 | prog.basic.expression
- undefined behavior | UB | 未定義行為 | 未定義的行為 |  | prog.basic.expression
- AND | logical AND; bitwise AND | 且運算 |  | 兩個輸入都為真才得到真；位元運算時一位一位各自算 | prog.basic.expression
- OR | logical OR; bitwise OR | 或運算 |  | 至少一個輸入為真就得到真；位元運算時一位一位各自算 | prog.basic.expression
- exclusive OR | XOR; exclusive or | 互斥或 |  | 兩個輸入不同才得到真；位元運算時一位一位各自算 | prog.basic.expression
- NOT | logical NOT; bitwise NOT | 反相 |  | 把真變假、假變真；位元反相逐位交換零和一 | prog.basic.expression
- GNU Compiler Collection | GCC | GNU 編譯器集合 |  | 這套工具能把多種語言的程式編譯成機器碼 | prog.basic.expression
- Portable Operating System Interface | POSIX | 可攜式作業系統介面 |  | 這套標準讓程式能在不同系統上使用相同介面 | prog.basic.expression
- computer science | CS | 資訊科學 |  | 研究如何用電腦表示資料和解決問題；作業系統的 CS 指臨界區 | prog.basic.expression
- Massachusetts Institute of Technology | MIT | 麻省理工學院 |  | 這所美國大學公開了許多課程教材 | prog.basic.expression

## 流程控制與輸入輸出
- loop |  | 迴圈 | 陸：循環 | 重複執行一段程式；do-while 至少做一次 | prog.basic.control
- fall-through | fall through | 貫穿 | 穿透; 落下 | case 沒寫 break，就繼續執行下一個 case | prog.basic.control
- dangling else |  | 懸空 else | 懸置 else | 沒有大括號時，else 配最近一個還沒配對的 if | prog.basic.control
- recursion | recursive function | 遞迴 | 陸：遞歸 | 函式呼叫自己；要有終止條件 | prog.basic.control
- format specifier | conversion specifier | 格式指定詞 | 格式指定字; 格式符 | `printf` 裡的 `%d`、`%f`、`%c`、`%s`、`%x` 等 | prog.basic.io
- compile error | compilation error; compiler error | 編譯錯誤 | 陸：編譯報錯 | 程式根本編不過；和能跑但出錯的 runtime error 不同 | prog.basic.io
- exception |  | 例外 | 陸：異常 | 執行中出錯時丟出的物件；計組的 exception 是處理器事件 | prog.basic.exception
- exception handling |  | 例外處理 | 陸：異常處理 | `try` 包住可能出錯的程式，`catch` 或 `except` 接住 | prog.basic.exception

## 陣列、字串與容器
- array |  | 陣列 | 陸：數組 |  | prog.data.containers
- list | Python list | 串列 | 陸：列表 | Python 的可變序列 `[1, 2]`；別和鏈結串列混淆 | prog.data.containers
- tuple |  | 元組 | 值組 | Python 的不可變序列 `(1, 2)`，建立後不能改 | prog.data.containers
- dictionary | dict | 字典 |  |  | prog.data.containers
- slice | slicing | 切片 |  |  | prog.data.containers
- mutable |  | 可變 | 可變動 | 建立後內容能改，如 list；immutable 不能，如 tuple | prog.data.containers
- string | C-string | 字串 | 陸：字符串 | C 的字串是以空字元結尾的字元陣列 | prog.data.strings
- null terminator | null character; NUL; terminating null | 空字元 | 結束字元; 結尾字元 | `'\0'`，標示 C 字串結束；要多占 1 個位元組 | prog.data.strings
- string literal | string constant | 字串常值 | 字串常數; 陸：字符串字面量 |  | prog.data.strings
- structure | struct; record | 結構 | 結構體 | 把不同型別的欄位包成一個型別；用 `.` 或 `->` 取成員 | prog.data.records
- American Standard Code for Information Interchange | ASCII | 美國資訊交換標準碼 |  | 用七個位元表示英文字母、數字和控制字元 | prog.data.strings

## 函式
- function |  | 函式 | 函數; 副程式 | 可以重複呼叫的一段程式 | prog.functions.call
- parameter | formal parameter | 參數 | 形式參數; 陸：形參 | 函式定義裡用來接值的變數 | prog.functions.call
- argument | actual parameter | 引數 | 實際參數; 陸：實參 | 呼叫函式時真正傳進去的值 | prog.functions.call
- pass by value | call by value | 傳值 | 傳值呼叫 |  | prog.functions.call
- pass by reference | call by reference | 傳參考 | 傳參考呼叫; 陸：引用傳遞 |  | prog.functions.call
- default argument | default parameter | 預設引數 | 預設參數; 陸：默認參數 |  | prog.functions.call
- function pointer | pointer to function | 函式指標 | 陸：函數指針 |  | prog.functions.call
- overloading | function overloading; overload | 多載 | 陸：重載 |  | prog.functions.generic
- operator overloading |  | 運算子多載 | 陸：運算符重載 |  | prog.functions.generic
- template |  | 樣板 | 範本; 陸：模板 |  | prog.functions.generic
- instantiation | instantiate | 具現化 | 實體化; 陸：實例化 |  | prog.functions.generic

## 指標與記憶體
- pointer |  | 指標 | 陸：指針 |  | prog.memory.pointers
- address-of operator | ampersand | 取址運算子 | 取位址 | `&x` 取得 x 的位址；宣告裡的 `&` 則是參考 | prog.memory.pointers
- dereference | indirection | 解參考 | 取值; 間接取值; 陸：解引用 |  | prog.memory.pointers
- reference |  | 參考 | 陸：引用 | 變數的別名；初始化時就綁定，之後不能改綁 | prog.memory.pointers
- pointer arithmetic |  | 指標運算 | 指標位移 | p + 1 前進一個元素，也就是 sizeof(*p) 個位元組 | prog.memory.pointers
- array decay | array-to-pointer conversion | 陣列衰變 | 陣列退化 |  | prog.memory.pointers
- null pointer | NULL; nullptr | 空指標 | 陸：空指針 | 不指向任何東西的指標；解參考它是未定義行為 | prog.memory.pointers
- dynamic memory allocation | dynamic allocation | 動態記憶體配置 | 陸：動態內存分配 | 執行時才要記憶體；C 用 malloc 拿的要自己 free | prog.memory.lifetime
- heap | free store | 堆積 | 陸：堆 | `malloc`、`new` 取得記憶體的區域；資料結構的 heap 是另一回事 | prog.memory.lifetime
- memory leak |  | 記憶體洩漏 | 記憶體漏失; 陸：內存泄漏 | 不再需要的動態記憶體沒有釋放 | prog.memory.lifetime
- dangling pointer |  | 懸置指標 | 懸空指標; 迷途指標 | 指向已釋放或已消失的記憶體的指標 | prog.memory.lifetime

## 物件導向
- class |  | 類別 | 陸：類 | 物件的藍圖，定義有哪些資料和函式 | prog.oop.class
- object | instance | 物件 | 實例; 陸：對象 | 依類別建立出來的一份實體 | prog.oop.class
- member function | method | 成員函式 | 方法; 陸：成員函數 | 定義在類別裡的函式；類別裡的變數叫資料成員 | prog.oop.class
- access specifier | access modifier | 存取修飾詞 | 存取權限; 存取指定字 | private 給自己和 friend 用，protected 另外開放給子類別 | prog.oop.class
- encapsulation | information hiding | 封裝 |  | 資料和操作包在類別裡，外面不能隨意改；網路的是層層加標頭 | prog.oop.class
- constructor | ctor | 建構子 | 建構函式; 陸：構造函數 |  | prog.oop.class
- destructor | dtor | 解構子 | 解構函式; 陸：析構函數 |  | prog.oop.class
- copy constructor | copy ctor | 複製建構子 | 拷貝建構子; 陸：拷貝構造函數 |  | prog.oop.class
- shallow copy |  | 淺層複製 | 淺複製; 陸：淺拷貝 | 逐一複製成員；指標成員仍指向同一塊記憶體 | prog.oop.class
- deep copy |  | 深層複製 | 深複製; 陸：深拷貝 | 連指標指向的內容也另外複製一份 | prog.oop.class
- static member |  | 靜態成員 | 類別變數 | static 資料成員屬於類別，所有物件共用一份 | prog.oop.class
- friend | friend function | 夥伴 | 友誼函式; 陸：友元 | 不是成員，卻被允許存取 `private` 成員的函式或類別 | prog.oop.class
- inheritance | inherit | 繼承 |  |  | prog.oop.polymorphism
- base class | superclass; parent class | 基底類別 | 父類別; 陸：基類 | 被繼承的類別 | prog.oop.polymorphism
- derived class | subclass; child class | 衍生類別 | 子類別; 陸：派生類 | 繼承別人的類別；建構時先建基底那部分 | prog.oop.polymorphism
- virtual function | virtual | 虛擬函式 | 陸：虛函數 |  | prog.oop.polymorphism
- pure virtual function |  | 純虛擬函式 | 陸：純虛函數 | 寫成 = 0；子類別沒有覆寫的話，自己也是抽象類別 | prog.oop.polymorphism
- abstract class | abstract base class | 抽象類別 | 陸：抽象類 |  | prog.oop.polymorphism
- override | overriding | 覆寫 | 改寫; 陸：重寫 |  | prog.oop.polymorphism
- polymorphism |  | 多型 | 陸：多態 |  | prog.oop.polymorphism
- dynamic binding | late binding; dynamic dispatch | 動態繫結 | 晚期繫結; 陸：動態綁定 | 執行時才決定呼叫哪個函式；靜態繫結在編譯時決定 | prog.oop.polymorphism
- object slicing | slicing | 物件切割 |  |  | prog.oop.polymorphism
- class diagram | UML class diagram | 類別圖 | 陸：類圖 | 畫出類別的成員與彼此關係的 UML 圖 | prog.oop.uml
- aggregation |  | 聚合 |  | 「有一個」關係，空心菱形；組合是實心菱形，整體沒了部分也沒了 | prog.oop.uml
- Unified Modeling Language | UML | 統一塑模語言 |  | 用一套圖形符號描述程式的結構和行為 | prog.oop.polymorphism
- last in, first out | LIFO | 後進先出 |  | 最後放進去的項目最先取出 | prog.oop.class
