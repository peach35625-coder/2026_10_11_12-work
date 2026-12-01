# 監督式學習分類專題規劃：標題黨偵測（Clickbait Detection）

> **資料來源**：`clickbait_data.csv`（二元分類：`0 = normal`，`1 = clickbait`）  
> **開發流程**：Jupyter Notebook 實驗探索 → `.py` 模組化整合

---

## 一、資料集實測現況（規劃基準）

針對 `2026project/clickbait_data.csv` 的實測檢查結果如下：
- **資料規模**：`32,000` 筆，欄位為 `['headline', 'clickbait']`。
- **缺失與重複**：`0` 筆缺失值、`0` 筆完全重複列；但**轉小寫去空白後有 `1` 筆重複**，前處理建議清除。
- **類別分佈**：`0 (normal)` = **16,001 筆**、`1 (clickbait)` = **15,999 筆**（幾乎 1:1 完美平衡，適合直接以 Accuracy、F1、ROC-AUC 評估）。
- **關鍵特徵觀察**：`clickbait=1` 的標題有 **70.76%** 為 Title Case（每個單字首字母大寫，如 `"16 Signs You Are Too Stubborn To Live"`），而 `clickbait=0` 僅 **6.17%**。這代表模型極容易學到「大小寫格式」而非真正語意，後續必須列為重點風險控管。

---

## 二、專題整體規劃與目錄架構

建議採用「**Notebook 實驗探索 → `.py` 模組化封裝**」的兩階段架構：

```text
2026project/
├── clickbait_data.csv
├── notebooks/
│   ├── 01_eda_and_baseline.ipynb     # EDA、資料切分、TF-IDF + LR Baseline
│   ├── 02_feature_and_models.ipynb   # 特徵工程、多模型比較 (SVM/LGBM/DistilBERT)
│   └── 03_error_and_explain.ipynb    # 誤差分析、大小寫壓力測試、可解釋性
└── src/                              # 最後整合的純 .py 專案
    ├── config.py                     # 路徑、隨機種子、超參數集中管理
    ├── features.py                   # 自訂語法特徵轉換器 (BaseEstimator)
    ├── train.py                      # 訓練 Pipeline 並輸出 model.joblib
    └── predict.py                    # 載入模型做單筆/批次推論 (CLI 或函式呼叫)
```

### 六階段執行路線圖
1. **階段一：資料健檢與 EDA** — 檢查長度分佈、詞頻、標點、大小寫比例與重複值。
2. **階段二：防洩漏資料切分** — 依 `80% Train / 10% Val / 10% Test` 分層抽樣（`stratify`）。
3. **階段三：Baseline 建立** — `TF-IDF + LogisticRegression` 取得基準分數與可解釋權重。
4. **階段四：特徵工程與模型比較** — 加入結構特徵（數字開頭、人稱代詞、問號、字元 n-gram），比較 `LinearSVC`、`MultinomialNB` 與（選配）`DistilBERT`。
5. **階段五：誤差分析與穩健性測試** — 檢視 False Positive / False Negative，並測試「全部轉小寫」後模型掉分幅度。
6. **階段六：`.py` 整合與產出** — 將最佳 `Pipeline` 儲存為 `.joblib`，撰寫 `train.py` 與 `predict.py`。

---

## 三、Jupyter Notebook 詳細 Python 語法步驟

以下程式可直接拆成 Notebook 的各個 Cell 依序執行。

### Cell 1：資料載入與 EDA 探索
```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

RANDOM_STATE = 42
df = pd.read_csv("clickbait_data.csv")

# 基本檢查與清理小寫重複
print("原始形狀:", df.shape)
df["clean_lower"] = df["headline"].str.lower().str.strip()
df = df.drop_duplicates(subset=["clean_lower"]).drop(columns=["clean_lower"]).reset_index(drop=True)
print("去重後形狀:", df.shape)
print("類別分佈:\n", df["clickbait"].value_counts(normalize=True))

# 探索結構差異：字數、詞數、是否 Title Case、是否數字開頭
df["char_len"] = df["headline"].str.len()
df["word_count"] = df["headline"].str.split().str.len()
df["is_title_case"] = df["headline"].str.istitle().astype(int)
df["starts_with_num"] = df["headline"].str.match(r"^\d+").astype(int)

print("\n各類別特徵均值比較:")
print(df.groupby("clickbait")[["char_len", "word_count", "is_title_case", "starts_with_num"]].mean())
```

### Cell 2：防洩漏分層切分（Train / Val / Test）
```python
from sklearn.model_selection import train_test_split

X = df["headline"]
y = df["clickbait"]

# 先切出 10% 獨立測試集 (Test)，全程直到最後評估才動用
X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.10, stratify=y, random_state=RANDOM_STATE
)

# 再從剩餘 90% 中切出約 11.1% 作為驗證集 (佔總體 10%)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.1111, stratify=y_temp, random_state=RANDOM_STATE
)

print(f"Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")
```

### Cell 3：Baseline 模型（TF-IDF + Logistic Regression）與交叉驗證
```python
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix

baseline_pipe = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,       # 強制轉小寫，避免學到 Title Case 捷徑
        ngram_range=(1, 2),   # unigram + bigram
        max_features=30000,
        sublinear_tf=True
    )),
    ("clf", LogisticRegression(max_iter=1000, C=1.0, random_state=RANDOM_STATE))
])

# 5-Fold 交叉驗證 (僅在 Train 上執行)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
cv_res = cross_validate(
    baseline_pipe, X_train, y_train, cv=cv,
    scoring=["accuracy", "f1", "roc_auc"], n_jobs=-1
)
print(f"CV Accuracy: {cv_res['test_accuracy'].mean():.4f} ± {cv_res['test_accuracy'].std():.4f}")
print(f"CV F1:       {cv_res['test_f1'].mean():.4f}")
print(f"CV ROC-AUC:  {cv_res['test_roc_auc'].mean():.4f}")

# 在 Validation set 上檢視詳細報告
baseline_pipe.fit(X_train, y_train)
val_pred = baseline_pipe.predict(X_val)
val_prob = baseline_pipe.predict_proba(X_val)[:, 1]
print("\n[Validation Report]")
print(classification_report(y_val, val_pred, target_names=["Normal (0)", "Clickbait (1)"]))
print("Val ROC-AUC:", round(roc_auc_score(y_val, val_prob), 4))
```

### Cell 4：進階特徵工程（混合 TF-IDF + 語法結構特徵）與多模型比較
```python
import re
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.pipeline import FeatureUnion
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.naive_bayes import MultinomialNB

class HeadlineStatsExtractor(BaseEstimator, TransformerMixin):
    """擷取標題黨常見的語法與結構特徵（不依賴大小寫）"""
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        feats = []
        hook_pattern = re.compile(r"\b(you|your|yours|this|these|why|how|what|which|here's|things|reasons|signs|ways|times)\b")
        for text in X:
            t_low = text.lower().strip()
            words = t_low.split()
            n_words = max(len(words), 1)
            feats.append([
                len(t_low),                                  # 字元長度
                n_words,                                     # 單字數
                1 if re.match(r"^\d+", t_low) else 0,        # 是否數字開頭 (Listicle)
                1 if "?" in t_low else 0,                    # 是否有問號
                1 if "!" in t_low else 0,                    # 是否有驚嘆號
                len(hook_pattern.findall(t_low)) / n_words,  # 誘因詞彙比例
            ])
        return np.array(feats, dtype=float)

# 組合特徵：詞彙 TF-IDF + 結構統計特徵
combined_features = FeatureUnion([
    ("word_tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), max_features=30000, sublinear_tf=True)),
    ("stats", Pipeline([
        ("extract", HeadlineStatsExtractor()),
        ("scale", StandardScaler())
    ]))
])

models = {
    "LogReg_Combined": Pipeline([("feat", combined_features), ("clf", LogisticRegression(max_iter=1000, C=2.0, random_state=RANDOM_STATE))]),
    "LinearSVC_Calibrated": Pipeline([("feat", combined_features), ("clf", CalibratedClassifierCV(LinearSVC(C=0.5, random_state=RANDOM_STATE)))]),
    "MultinomialNB_Word": Pipeline([("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), max_features=30000)), ("clf", MultinomialNB(alpha=0.5))]),
}

for name, pipe in models.items():
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_val)
    prob = pipe.predict_proba(X_val)[:, 1]
    acc = (pred == y_val).mean()
    auc = roc_auc_score(y_val, prob)
    print(f"{name:22s} | Val Acc: {acc:.4f} | Val AUC: {auc:.4f}")
```

### Cell 5：誤差分析、可解釋性與最終 Test 評估
```python
# 1. 檢視 Baseline 中權重最高的詞彙（最具代表性的 Clickbait vs Normal 詞彙）
vec = baseline_pipe.named_steps["tfidf"]
clf = baseline_pipe.named_steps["clf"]
feature_names = np.array(vec.get_feature_names_out())
coefs = clf.coef_[0]

print("Top 15 Clickbait 詞彙:", feature_names[np.argsort(coefs)[-15:][::-1]])
print("Top 15 Normal 詞彙:   ", feature_names[np.argsort(coefs)[:15]])

# 2. 列出 Validation 誤判案例 (False Positives & False Negatives)
best_pipe = models["LogReg_Combined"]
val_pred = best_pipe.predict(X_val)
val_prob = best_pipe.predict_proba(X_val)[:, 1]

err_df = pd.DataFrame({"headline": X_val, "true": y_val, "pred": val_pred, "prob": val_prob})
print("\n[False Positives: 正常新聞被誤判為標題黨]")
print(err_df[(err_df["true"] == 0) & (err_df["pred"] == 1)].head(5).to_string(index=False))

print("\n[False Negatives: 標題黨漏抓]")
print(err_df[(err_df["true"] == 1) & (err_df["pred"] == 0)].head(5).to_string(index=False))

# 3. 最終 Test Set 盲測（僅在決定最終模型後執行一次）
test_pred = best_pipe.predict(X_test)
test_prob = best_pipe.predict_proba(X_test)[:, 1]
print("\n=== Final Test Set Performance ===")
print(classification_report(y_test, test_pred, target_names=["Normal (0)", "Clickbait (1)"]))
print("Test ROC-AUC:", round(roc_auc_score(y_test, test_prob), 4))
```

### Cell 6：匯出模型並整合為 `.py` 模組
在 Notebook 確認最終模型後，將自訂類別 `HeadlineStatsExtractor` 獨立放到 `src/features.py`（注意：`joblib` 載入時需要從同一個模組路徑 import 自訂類別），即可建立乾淨的 `.py` 整合腳本：

```python
# src/train.py 範例架構
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from features import HeadlineStatsExtractor  # 從 src/features.py 匯入

def train_and_save(csv_path="clickbait_data.csv", out_path="model.joblib"):
    df = pd.read_csv(csv_path)
    df["clean_lower"] = df["headline"].str.lower().str.strip()
    df = df.drop_duplicates(subset=["clean_lower"]).drop(columns=["clean_lower"]).reset_index(drop=True)
    X_train, X_test, y_train, y_test = train_test_split(
        df["headline"], df["clickbait"], test_size=0.1, stratify=df["clickbait"], random_state=42
    )
    pipe = Pipeline([
        ("feat", FeatureUnion([
            ("word_tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), max_features=30000, sublinear_tf=True)),
            ("stats", Pipeline([("extract", HeadlineStatsExtractor()), ("scale", StandardScaler())]))
        ])),
        ("clf", LogisticRegression(max_iter=1000, C=2.0, random_state=42))
    ])
    pipe.fit(X_train, y_train)
    joblib.dump(pipe, out_path)
    print(f"Model saved to {out_path}, Test Acc: {pipe.score(X_test, y_test):.4f}")

if __name__ == "__main__":
    train_and_save()
```

```python
# src/predict.py 範例架構
import sys
import joblib

def predict_headline(text: str, model_path="model.joblib"):
    pipe = joblib.load(model_path)
    prob = pipe.predict_proba([text])[0][1]
    label = "Clickbait (1)" if prob >= 0.5 else "Normal (0)"
    return label, float(prob)

if __name__ == "__main__":
    headline = " ".join(sys.argv[1:]) or "17 Signs You Need More Coffee Right Now"
    label, prob = predict_headline(headline)
    print(f"Input: {headline}\nPrediction: {label} (Clickbait Prob: {prob:.2%})")
```

---

## 四、專題風險與應對方式

| 風險類別 | 具體問題說明（針對本資料集） | 應對方式 |
| :--- | :--- | :--- |
| **1. 大小寫捷徑學習 (Shortcut Learning)** | 本資料集 `clickbait=1` 有 **70.76%** 為 Title Case，而 `normal=0` 僅 **6.17%**。若模型依賴大小寫，遇到全小寫的現代社群標題或全 Title Case 的新聞就會失效。 | 1. 語意模型統一設定 `lowercase=True`。<br>2. 在報告中加入「大小寫擾動測試（Case Perturbation Test）」：將測試集全部轉小寫或全部轉 Title Case，驗證模型是否仍維持高準確率。 |
| **2. 資料洩漏 (Data Leakage)** | 先對整份 `clickbait_data.csv` 做 `TfidfVectorizer.fit_transform` 或統計特徵正規化，再做 `train_test_split`，會導致測試集詞彙分佈洩漏進訓練過程。 | 全程使用 `sklearn.pipeline.Pipeline` 與 `FeatureUnion`，確保所有 `fit` 動作只發生在 `X_train` 上。 |
| **3. 領域與時代偏移 (Domain Shift)** | 資料集中的標題風格偏向特定時期的英文媒體（如 BuzzFeed listicle 與傳統新聞社論），對當代 YouTube / TikTok 標題黨或中文標題泛化能力有限。 | 在專題結論明確界定模型適用範圍（英文新聞與社群標題）；可額外收集 20~50 筆近期真實新聞/YouTube 標題作為 OOD（Out-of-Distribution）測試集。 |
| **4. Notebook → `.py` 整合失敗** | 在 Notebook 直接 `joblib.dump` 含有自訂 `Transformer` 的 Pipeline，若該類別定義在 `__main__` 中，換到 `predict.py` 會發生 `AttributeError: Can't get attribute ...`。 | 務必將自訂的 `HeadlineStatsExtractor` 抽離到獨立的 `src/features.py`，並在訓練與推論腳本中以相同模組路徑 `import`。 |

---

## 五、創新方向、推薦實作指數與組合建議

### 5 個高價值創新方向

1. **去大小寫穩健性壓力測試（Case-Invariance Stress Test）**
   - **推薦指數**：⭐⭐⭐⭐⭐（難度低、研究深度極高）
   - **做法**：比較「保留大小寫（`lowercase=False`）」與「強制小寫（`lowercase=True`）」兩個模型，在原始測試集 vs. 「全部轉 Title Case 測試集」上的分數落差，用數據證明你主動防範了 Shortcut Learning。
2. **「標題黨雷達」詞彙貢獻度視覺化（Explainable AI）**
   - **推薦指數**：⭐⭐⭐⭐⭐（展示效果極佳）
   - **做法**：利用 Logistic Regression 的 `coef_` 或 `SHAP`（`LinearExplainer`），針對單一輸入標題計算每個詞的貢獻值，標出「哪幾個字讓它被判定為標題黨」（例如紅色標記 `17`、`Signs`、`You`）。
3. **傳統 ML vs. 輕量 Transformer（DistilBERT）的 CP 值對比**
   - **推薦指數**：⭐⭐⭐⭐☆（技術完整度高）
   - **做法**：除了報告準確率，額外比較 **訓練時間、模型檔案大小（MB）、單筆推論延遲（ms）**。在標題黨偵測任務上，TF-IDF 組合通常能達到 ~96%+ 且推論快百倍，這是非常紮實的工程洞察。
4. **機率校準與「三段式風險分級」（Probability Calibration）**
   - **推薦指數**：⭐⭐⭐⭐☆（貼近真實產品思維）
   - **做法**：不只輸出 `0` 或 `1`，而是將預測機率分為三區：`< 0.35`（正常標題）、`0.35 ~ 0.65`（模糊地帶 / 輕度吸睛）、`> 0.65`（高度標題黨），並用 `calibration_curve` 檢驗機率可信度。
5. **互動式網頁 Demo（Streamlit / Gradio）**
   - **推薦指數**：⭐⭐⭐⭐⭐（Demo 現場最吸睛）
   - **做法**：在 `.py` 整合完成後，花 30 行程式包裝成可即時輸入英文標題的網頁，顯示「標題黨機率儀表板 + 關鍵誘因詞彙高亮」。

---

### 推薦實作組合（依時間與目標選擇）

- **組合 A：高 CP 值專題首選（推薦！約 3–5 小時）**
  - **架構**：`TF-IDF (word + char n-gram) + 語法結構特徵 + LogisticRegression` + **創新 1（大小寫壓力測試）** + **創新 2（詞彙貢獻度高亮）**
  - **亮點**：可解釋性滿分、訓練僅需數秒、完美結合資料觀察與防洩漏工程規範。
- **組合 B：技術深度進階版（約 1–2 天，需 GPU 或 Colab）**
  - **架構**：組合 A 作為 Baseline + 微調 `distilbert-base-uncased` + **創新 3（效能 vs. 延遲對比表）** + **創新 4（機率校準）**
  - **亮點**：同時涵蓋經典機器學習與深度學習 NLP，有嚴謹的量化權衡（Trade-off）分析。
- **組合 C：產品展示導向版（適合期末上台 Demo）**
  - **架構**：組合 A 的最佳 `.joblib` Pipeline + **創新 5（Streamlit / Gradio 互動介面）** + **創新 2（即時關鍵字高亮）**
  - **亮點**：評審或觀眾可直接輸入自己寫的標題測試，互動感最強。
