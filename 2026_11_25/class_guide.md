# Python `class` 物件導向教學講義（由淺至深）

這份講義專為已熟悉變數、迴圈與函式（`def`），但尚未接觸過物件導向（OOP）的初學者設計。我們將以「旅遊行程與旅費分帳」為貫穿案例，從「為什麼需要 `class`」出發，循序掌握建構子、方法、封裝（`@property`）、繼承與多型、魔術方法，最後認識現代 Python 常用的 `@dataclass`。

---

## 目錄
1. [Level 1：為什麼需要 `class`？（從函式到物件的思維轉換）](#level-1為什麼需要-class從函式到物件的思維轉換)
2. [Level 2：打造第一個類別 — `class`、`__init__` 與 `self`](#level-2打造第一個類別--class__init__-與-self)
3. [Level 3：讓物件會做事 — 實例方法、類別屬性與實例屬性](#level-3讓物件會做事--實例方法類別屬性與實例屬性)
4. [Level 4：資料保護與封裝 — 私有慣例與 `@property`](#level-4資料保護與封裝--私有慣例與-property)
5. [Level 5：程式碼重用與擴充 — 繼承（Inheritance）與多型（Polymorphism）](#level-5程式碼重用與擴充--繼承inheritance與多型polymorphism)
6. [Level 6：Pythonic 進階技巧 — 魔術方法、`@dataclass` 與常見地雷](#level-6pythonic-進階技巧--魔術方法dataclass-與常見地雷)

---

## Level 1：為什麼需要 `class`？（從函式到物件的思維轉換）

在學 `class` 之前，我們通常用「字典（`dict`）＋ 函式（`def`）」來管理資料。例如記錄一場台南旅遊的公積金錢包：

```python
# 傳統寫法：資料與函式是分開的
wallet = {"owner": "小美", "balance": 3000}

def spend(w, amount):
    w["balance"] -= amount

spend(wallet, 500)
print(wallet["balance"])  # 2500
```

當專案變大、同時有 5 個旅伴、好幾張發票與不同交通工具時，這種寫法會遇到三個問題：
1. **容易打錯鍵名**：不小心寫成 `w["balence"]` 就會發生 `KeyError`。
2. **資料與行為分離**：任何人都能直接把 `wallet["balance"] = -9999`，繞過檢查邏輯。
3. **結構難以複製**：每新增一個旅伴都要手動建立結構相同的字典。

> [!TIP]
> **生活比喻**：`class`（類別）就像是**「設計藍圖」**或**「餅乾模具」**；而用這個類別建立出來的具體資料，叫做 `object` / `instance`（物件／實例），就像是**「照藍圖蓋好的房子」**或**「壓出來的餅乾」**。藍圖把「資料（屬性）」和「動作（方法）」打包在一起，讓程式更好維護。

| 概念 | 英文 | 角色定位 | 旅遊案例比喻 |
| :--- | :--- | :--- | :--- |
| **類別** | `Class` | 定義資料結構與行為的藍圖 | 「旅遊錢包」的設計規格書 |
| **實例／物件** | `Instance` / `Object` | 依照藍圖實際建立的個體 | 小美的錢包、阿明專用的錢包 |
| **屬性** | `Attribute` | 物件身上儲存的資料（名詞） | 擁有者姓名、目前餘額 |
| **方法** | `Method` | 物件能執行的動作（動詞） | 記帳扣款、儲值、查詢餘額 |

---

## Level 2：打造第一個類別 — `class`、`__init__` 與 `self`

建立類別的關鍵字是 `class`，類別名稱依 Python 慣例（PEP 8）使用**大駝峰命名法**（如 `TravelWallet`）。

```python
class TravelWallet:
    # __init__ 是建構子（初始化方法），建立物件時會自動執行
    def __init__(self, owner, balance=0):
        self.owner = owner      # 設定實例屬性：擁有者
        self.balance = balance  # 設定實例屬性：初始餘額

# 建立兩個獨立的物件（實例）
mei_wallet = TravelWallet("小美", 3000)
ming_wallet = TravelWallet("阿明", 1500)

print(mei_wallet.owner, mei_wallet.balance)    # 小美 3000
print(ming_wallet.owner, ming_wallet.balance)  # 阿明 1500
```

### 初學者必懂的兩個關鍵字：`__init__` 與 `self`
- **`__init__`**：前後各兩條底線，負責在物件剛誕生時「初始化」它的初始狀態。
- **`self`**：代表**「這個物件自己」**。呼叫 `TravelWallet("小美", 3000)` 時，Python 會自動把剛建立好的 `mei_wallet` 傳入 `self` 參數中，因此 `self.owner = owner` 才會把資料存進 `mei_wallet`，而不會影響到 `ming_wallet`。

---

## Level 3：讓物件會做事 — 實例方法、類別屬性與實例屬性

接下來我們為 `TravelWallet` 加上「花費」與「分帳」的動作（方法），並區分**類別屬性**與**實例屬性**。

```python
class TravelWallet:
    # 類別屬性（Class Attribute）：所有 TravelWallet 實例共享的資料
    currency = "TWD"

    def __init__(self, owner, balance=0):
        # 實例屬性（Instance Attribute）：每個物件各自獨立的資料
        self.owner = owner
        self.balance = balance

    # 實例方法（Instance Method）：第一個參數固定為 self
    def spend(self, item, amount):
        if amount <= 0:
            print("消費金額必須大於 0")
            return
        if amount > self.balance:
            print(f"{self.owner} 的餘額不足，無法支付「{item}」({amount} {self.currency})")
            return
        self.balance -= amount
        print(f"{self.owner} 購買「{item}」花費 {amount} {self.currency}，剩餘 {self.balance}")

    def split_expense(self, total, people):
        if people <= 0:
            raise ValueError("分攤人數必須大於 0")
        per_person = total / people
        self.spend("多人分攤消費", round(per_person))

# 使用範例
w1 = TravelWallet("小美", 2000)
w1.spend("牛肉湯", 150)          # 小美 購買「牛肉湯」花費 150 TWD，剩餘 1850
w1.split_expense(900, 3)         # 小美 購買「多人分攤消費」花費 300 TWD，剩餘 1550
print(TravelWallet.currency)     # TWD
```

> [!NOTE]
> **類別屬性 vs. 實例屬性**：`currency = "TWD"` 屬於整個類別共用，適合放固定規則或計數器；`self.owner` 與 `self.balance` 屬於個別物件，修改 `w1.balance` 不會影響 `w2.balance`。

---

## Level 4：資料保護與封裝 — 私有慣例與 `@property`

如果外部程式碼直接寫 `w1.balance = -5000`，錢包就會出現不合理的負數餘額。為了保護核心資料，我們會進行**封裝（Encapsulation）**：

1. **單底線 `_balance`**：Python 社群約定俗成的「內部屬性（受保護）」，提醒外部不要直接修改。
2. **`@property` 裝飾器**：讓外部依然可以用 `w1.balance` 讀取數值，但在背後透過驗證邏輯控制賦值。

```python
class TravelWallet:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = 0
        self.balance = balance  # 透過下方的 setter 進行初始驗證

    @property
    def balance(self):
        """讀取餘額（Getter）"""
        return self._balance

    @balance.setter
    def balance(self, value):
        """設定餘額時進行防呆檢查（Setter）"""
        if value < 0:
            raise ValueError("餘額不能為負數！")
        self._balance = value

w = TravelWallet("小美", 1000)
print(w.balance)  # 1000（像屬性一樣直接讀取）

# w.balance = -200  # 會觸發 ValueError: 餘額不能為負數！
```

---

## Level 5：程式碼重用與擴充 — 繼承（Inheritance）與多型（Polymorphism）

規劃旅遊行程時，我們有「美食景點」與「室內雨天備案景點」，它們都有共同的名稱與區域，但各自有不同的顯示方式或額外資訊。這時就能用**繼承**避免重複撰寫相同程式碼。

- **父類別（Parent / Base Class）**：定義共通屬性與方法（例如 `Spot`）。
- **子類別（Child / Subclass）**：繼承父類別並擴充或覆寫（Override）方法，可用 `super()` 呼叫父類別的 `__init__`。
- **多型（Polymorphism）**：不同子類別都有同名方法（如 `describe()`），放在同一個迴圈呼叫時會各自表現出不同的行為。

```python
class Spot:
    """父類別：一般景點"""
    def __init__(self, name, district):
        self.name = name
        self.district = district

    def describe(self):
        return f"[{self.district}] {self.name}"


class FoodSpot(Spot):
    """子類別：美食店家"""
    def __init__(self, name, district, signature_dish):
        super().__init__(name, district)  # 呼叫父類別初始化 name 與 district
        self.signature_dish = signature_dish

    # 覆寫（Override）父類別方法
    def describe(self):
        return f"[{self.district}] 🍜 {self.name}（必點：{self.signature_dish}）"


class IndoorSpot(Spot):
    """子類別：室內雨天備案"""
    def __init__(self, name, district, has_ac=True):
        super().__init__(name, district)
        self.has_ac = has_ac

    def describe(self):
        ac_text = "有冷氣" if self.has_ac else "無冷氣"
        return f"[{self.district}] 🏛️ {self.name}（雨天備案・{ac_text}）"


# 多型展示：不同物件放進同一個行程清單，統一呼叫 describe()
itinerary = [
    FoodSpot("文章牛肉湯", "安平區", "招牌牛肉湯"),
    IndoorSpot("奇美博物館", "仁德區", has_ac=True),
]

for spot in itinerary:
    print(spot.describe())
```

---

## Level 6：Pythonic 進階技巧 — 魔術方法、`@dataclass` 與常見地雷

### 1. 常用魔術方法（Dunder Methods）：`__str__` 與 `__repr__`
當你直接 `print(物件)` 時，預設只會看到 `<__main__.TravelWallet object at 0x...>`，加上 `__str__` 與 `__repr__` 能讓輸出更有意義：
- `__str__`：給**使用者**看的友善文字（`print(obj)` 時觸發）。
- `__repr__`：給**開發者**除錯看的精確表示（在列表或互動式環境顯示時觸發）。

```python
class BudgetItem:
    def __init__(self, title, cost):
        self.title = title
        self.cost = cost

    def __str__(self):
        return f"{self.title}：{self.cost} 元"

    def __repr__(self):
        return f"BudgetItem(title={self.title!r}, cost={self.cost!r})"

item = BudgetItem("國華街碗粿", 40)
print(item)        # 國華街碗粿：40 元
print(repr(item))  # BudgetItem(title='國華街碗粿', cost=40)
```

### 2. 現代 Python 利器：`@dataclass`
如果一個類別主要是用來「裝資料」（像行程項目、店家資訊），手動寫一堆 `self.x = x` 與 `__repr__` 會很繁瑣。Python 3.7+ 內建的 `@dataclass` 可以自動幫你產生 `__init__`、`__repr__` 與 `__eq__`：

```python
from dataclasses import dataclass

@dataclass
class TripItem:
    name: str
    day: int
    budget: int = 0

spot = TripItem("花園夜市", day=2, budget=500)
print(spot)  # TripItem(name='花園夜市', day=2, budget=500)
```

---

### 3. 初學者常見地雷（避坑指南）

1. **忘記在方法參數加上 `self`**：
   - 錯誤：`def show(): ...` → 呼叫 `obj.show()` 時會出現 `TypeError: takes 0 positional arguments but 1 was given`。
2. **把「可變物件（如 `list`）」直接當成類別屬性或預設參數**：
   ```python
   # ❌ 錯誤示範：所有實例會共用同一個清單！
   class BadTrip:
       items = []

   # ✅ 正確寫法：在 __init__ 裡面初始化各自的 list
   class GoodTrip:
       def __init__(self):
           self.items = []
   ```
3. **過度設計（Over-engineering）**：如果只是一個單純的兩數相加或一次性計算，直接寫函式（`def`）即可，不需要硬包成 `class`。

---

### 4. 課堂綜合練習

嘗試建立一個「旅遊花費紀錄器」完成以下要求：
1. 建立類別 `ExpenseRecord`，在 `__init__` 接收 `title`（項目名稱）與 `amount`（金額），並透過 `@property` 確保 `amount` 不可為負數。
2. 實作 `__str__` 方法，讓 `print(record)` 印出如 `花園夜市滷味 - 250 元` 的格式。
3. 建立類別 `TripLedger`，在 `__init__` 初始化空的 `records` 清單，並提供 `add_record(record)` 與 `total_cost()` 方法計算總花費。
