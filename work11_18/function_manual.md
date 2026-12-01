# Python 函式呼叫與引數傳遞：程式碼解說手冊 (`function.ipynb`)

本手冊為課堂範例檔案 [`work11_18/function.ipynb`](file:///C:/Users/User/Documents/git%20檔案/work11_18/function.ipynb) 的完整對照說明書。內容由淺入深，從最基礎的函式呼叫一路涵蓋到關鍵字引數、預設值、特殊符號 `/` 與 `*` 的語意限制，以及 `**kwargs` 字典打包，並結合 Python 內建函式（`print`、`sorted`）進行實戰對照。

---

## 目錄
1. [Cell 1：最基礎的函式定義與呼叫](#cell-1最基礎的函式定義與呼叫)
2. [Cell 2：多個位置引數（Positional Arguments）](#cell-2多個位置引數positional-arguments)
3. [Cell 3：關鍵字引數（Keyword Arguments）](#cell-3關鍵字引數keyword-arguments)
4. [Cell 4：位置引數與關鍵字引數的混用](#cell-4位置引數與關鍵字引數的混用)
5. [Cell 5：預設參數值（Default Parameter Values）](#cell-5預設參數值default-parameter-values)
6. [Cell 6：特殊符號 `/` 與 `*`（限定傳入方式）](#cell-6特殊符號--與-限定傳入方式)
7. [Cell 7：不定長度關鍵字引數 `**info`（字典打包）](#cell-7不定長度關鍵字引數-info字典打包)
8. [Cell 8：實例印證一：`print()` 函式內部結構](#cell-8實例印證一print-函式內部結構)
9. [Cell 9：實例印證二：`sorted()` 函式與關鍵字引數](#cell-9實例印證二sorted-函式與關鍵字引數)
10. [語法速查總整理](#語法速查總整理)

---

## Cell 1：最基礎的函式定義與呼叫

### 程式碼
```python
def greet(name):
    print(f"哈囉,{name}!")

greet("小明")
```

### 執行輸出
```text
哈囉,小明!
```

### 觀念解說
- **定義函式 (`def`)**：宣告了一個名為 `greet` 的函式，並要求一個參數 `name`（形參）。
- **呼叫函式**：傳入引數 `"小明"`（實參），值會自動指派給 `name`。
- **f-string 格式化輸出**：`f"哈囉,{name}!"` 會將變數 `name` 的值代入字串中。

---

## Cell 2：多個位置引數（Positional Arguments）

### 程式碼
```python
def describle_pet(animal, name):
    print(f"我養了一隻{animal}，牠叫做{name}。")

describle_pet("貓", "小咪")
```

### 執行輸出
```text
我養了一隻貓，牠叫做小咪。
```

### 觀念解說
- **位置對應原則**：
  - 第一個引數 `"貓"` 按照順序傳給第一個參數 `animal`。
  - 第二個引數 `"小咪"` 按照順序傳給第二個參數 `name`。
- **注意事項**：位置引數非常依賴「順序」，若寫成 `describle_pet("小咪", "貓")`，輸出就會變成「我養了一隻小咪，牠叫做貓」，邏輯會出錯。

---

## Cell 3：關鍵字引數（Keyword Arguments）

### 程式碼
```python
def describle_pet(animal, name):
    print(f"我養了一隻{animal}，牠的名字叫{name}。")

describle_pet(animal="貓", name="小咪")
```

### 執行輸出
```text
我養了一隻貓，牠的名字叫小咪。
```

### 觀念解說
- **指定參數名稱**：以 `參數名稱 = 值` 的形式傳入。
- **順序解耦**：因為已經指定名稱，傳入順序不再受限。例如以下兩種呼叫效果完全相同：
  ```python
  describle_pet(animal="貓", name="小咪")
  describle_pet(name="小咪", animal="貓")  # 依然正確！
  ```
- **好處**：當函式參數多達 4、5 個以上時，關鍵字引數能大幅提升程式碼的可讀性，避免傳錯位置。

---

## Cell 4：位置引數與關鍵字引數的混用

### 程式碼
```python
def describle_pet(animal, name):
    print(f"我養了一隻{animal}，牠的名字叫{name}。")

describle_pet("狗", name="小白")
```

### 執行輸出
```text
我養了一隻狗，牠的名字叫小白。
```

### 觀念解說
- **混合呼叫**：可以前段用「位置引數」，後段用「關鍵字引數」。
- 第一個位置引數 `"狗"` 對應 `animal`，後續以 `name="小白"` 明確指定 `name`。

> [!IMPORTANT]
> **混用鐵律**：位置引數**永遠不能**出現在關鍵字引數的後面！
> ```python
> # 錯誤示範（語法錯誤）：
> describle_pet(animal="狗", "小白")
> # SyntaxError: positional argument follows keyword argument
> ```

---

## Cell 5：預設參數值（Default Parameter Values）

### 程式碼
```python
def order_drink(drink, ice="正常冰", sugar="半糖"):
    print(f"點餐:{drink}({ice}/{sugar})")

order_drink("紅茶")
order_drink("紅茶", "去冰", "無糖")
order_drink("綠茶", ice="去冰", sugar="微糖")
```

### 執行輸出
```text
點餐:紅茶(正常冰/半糖)
點餐:紅茶(去冰/無糖)
點餐:綠茶(去冰/微糖)
```

### 觀念解說
- **預設值定義**：在宣告參數時賦予初始值（如 `ice="正常冰"`、`sugar="半糖"`）。
- **三種靈活呼叫情境**：
  1. `order_drink("紅茶")`：未提供的參數自動採用預設值（正常冰/半糖）。
  2. `order_drink("紅茶", "去冰", "無糖")`：依位置依序覆蓋預設值。
  3. `order_drink("綠茶", ice="去冰", sugar="微糖")`：明確以關鍵字引數指名覆蓋，清楚明瞭。

---

## Cell 6：特殊符號 `/` 與 `*`（限定傳入方式）

### 程式碼
```python
def register(id_no, /, name, *, role="student"):
    print(f"編號:{id_no},姓名:{name},身分:{role}")

register("A01", "姚小豆", role="學生")
```

### 執行輸出
```text
編號:A01,姓名:姚小豆,身分:學生
```

### 觀念解說
這個範例展示了 Python 3.8+ 最重要的兩個參數邊界符號：**`/`** 與 **`*`**。

```
def register( id_no ,  /  ,   name   ,  *  ,  role="student" ):
              ───────     ──────────     ────────────────
              僅限位置    位置/關鍵字皆可     僅限關鍵字
```

1. **符號 `/`（Positional-Only，僅限位置）**：
   - 位於 `/` **左側**的參數（`id_no`），呼叫時**只能**用位置引數傳入。
   - ❌ 錯誤寫法：`register(id_no="A01", "姚小豆", role="學生")` 會引發 `TypeError`。
2. **中間無符號限制的參數（Standard）**：
   - `name` 位於 `/` 與 `*` 之間，可用位置傳入（`"姚小豆"`），也可用關鍵字傳入（`name="姚小豆"`）。
3. **符號 `*`（Keyword-Only，僅限關鍵字）**：
   - 位於 `*` **右側**的參數（`role`），呼叫時**必須**寫出名稱 `role="學生"`。
   - ❌ 錯誤寫法：`register("A01", "姚小豆", "學生")` 會引發 `TypeError: takes 2 positional arguments but 3 were given`。

---

## Cell 7：不定長度關鍵字引數 `**info`（字典打包）

### 程式碼
```python
def build(name, **info):
    print("姓名", name)
    print("其他資料", info, type(info))

build("小天", city="台北", course="Python")
```

### 執行輸出
```text
姓名 小天
其他資料 {'city': '台北', 'course': 'Python'} <class 'dict'>
```

### 觀念解說
- **`**` 的打包作用**：
  - 參數名稱前的 `**`（慣例寫為 `**kwargs`，此處自訂為 `**info`），可以吸收呼叫時傳入的「任何未在函式中預先定義的關鍵字引數」。
- **自動轉換為字典 (`dict`)**：
  - 傳入的 `city="台北"` 與 `course="Python"` 會被打包為鍵值對：`{'city': '台北', 'course': 'Python'}`。
- **應用情境**：常用於接收使用者擴充資料、API 彈性參數或設定檔傳遞。

---

## Cell 8：實例印證一：`print()` 函式內部結構

### 程式碼
```python
print('a', 'b', 1, 67, 89)
print('a', 'b', 1, 67, 89, sep='*')
print('a', 'b', 1, 67, 89, end=" 收到! ")
```

### 執行輸出
```text
a b 1 67 89
a*b*1*67*89
a b 1 67 89 收到! 
```

### 觀念解說
這段程式碼印證了 Python 官方內建函式 `print()` 的函式簽名設計：
```python
print(*objects, sep=' ', end='\n', file=None, flush=False)
```

| 元素 | 設計方式 | 說明 |
| :--- | :--- | :--- |
| `*objects` | 不定長度位置引數 | 可以傳入任意數量的物件（如 `'a', 'b', 1, 67, 89`），全部打包進去 |
| `sep` | 關鍵字引數（預設為空格 `' '`） | 設定各元素之間的分隔符號（如 `sep='*'`） |
| `end` | 關鍵字引數（預設為換行 `'\n'`） | 設定印出結束時附加的結尾字元（如 `end=" 收到! "`） |

---

## Cell 9：實例印證二：`sorted()` 函式與關鍵字引數

### 程式碼
```python
sorted([8, 69, 2, 87], reverse=False)  # True時是由大排到小
```

### 執行輸出
```text
[2, 8, 69, 87]
```

### 觀念解說
查看 Python 官方的 `sorted()` 函式定義：
```python
sorted(iterable, /, *, key=None, reverse=False)
```
- **`iterable` 在 `/` 左邊**：只能直接傳入串列 `[8, 69, 2, 87]`，不能寫 `iterable=[8, 69, 2, 87]`。
- **`reverse` 在 `*` 右邊**：必須指明關鍵字名稱 `reverse=False` 或 `reverse=True`，不可直接寫 `sorted([8, 69, 2, 87], True)`。

---

## 語法速查總整理

| 語法形式 | 範例代表 | 呼叫時規則 | 違反時的常見錯誤 |
| :--- | :--- | :--- | :--- |
| **純位置引數** | `greet("小明")` | 按照定義順序依序填入 | 順序填錯導致邏輯錯誤 |
| **關鍵字引數** | `describle_pet(animal="貓", name="小咪")` | 寫出 `參數名=值`，順序可調換 | 參數名稱打錯（`unexpected keyword`） |
| **預設參數** | `def order_drink(drink, ice="正常冰")` | 未傳入時自動套用預設值 | 預設參數不可寫在無預設參數的前面 |
| **僅限位置 (`/`)** | `def func(a, /)` | **不可**寫出參數名稱，只能傳值 | `TypeError: got some positional-only arguments...` |
| **僅限關鍵字 (`*`)** | `def func(*, role)` | **必須**寫出參數名稱 | `TypeError: takes 0 positional arguments but 1 was given` |
| **字典打包 (`**kwargs`)** | `def build(name, **info)` | 接收任意多組具名引數打包成 `dict` | 若傳入未具名的純位置引數會報錯 |
