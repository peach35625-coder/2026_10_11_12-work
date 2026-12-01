# -*- coding: utf-8 -*-
"""
創新擴充模組：標題黨偵測分類（Clickbait Classification）超越「分類 + 風險信心」的額外能力示範。

本腳本在 clickbait_data.csv 上訓練一個去偏（強制小寫）TF-IDF + Logistic Regression 管線，
並展示以下創新功能：
  1. Clickbait 風格分類學 (Style Taxonomy) - 多子類型標記
  2. 連續誘因強度分數 (Intensity Score) + 嚴重度分級
  3. Token 級可解釋性 (Token Attribution) - 每筆標題的關鍵觸發詞
  4. 反事實去標題黨建議 (Counterfactual De-clickbait) - 修改建議與機率變化
  5. 共形預測 (Conformal Prediction) - 95% 覆蓋率保證的預測集合 + 棄權
  6. 主動學習佇列 (Active Learning Queue) - 不確定性抽樣待標註樣本
  7. 對抗魯棒性測試 (Adversarial Robustness) - 觸發詞遮蔽後的召回率衰減
  8. 切片公平性審計 (Slice Fairness Audit) - 依長度/子類型/觸發特徵的誤判率

輸出：reports/innovative_* 與 console 摘要。
"""
from pathlib import Path
import re
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, f1_score, roc_auc_score, precision_score, recall_score,
    confusion_matrix, classification_report,
)

DATA_PATH = Path("clickbait_data.csv")
REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)
RANDOM_STATE = 42


# ----------------------------- 0. 資料與模型 -----------------------------
def load_data():
    df = pd.read_csv(DATA_PATH)
    df = df.dropna(subset=["headline", "clickbait"]).copy()
    df["headline"] = df["headline"].astype(str).str.strip()
    df["clickbait"] = df["clickbait"].astype(int)
    # 正規化去重，避免跨集洩漏
    norm = df["headline"].str.lower().str.replace(r"\s+", " ", regex=True)
    df = df.loc[~norm.duplicated(keep="first")].reset_index(drop=True)
    return df


def train_debiased_model(df):
    X = df["headline"].str.lower()  # 強制去偏：剝除 Title Case
    y = df["clickbait"].to_numpy()
    X_train, X_tmp, y_train, y_tmp = train_test_split(
        X, y, test_size=0.30, stratify=y, random_state=RANDOM_STATE
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_tmp, y_tmp, test_size=0.50, stratify=y_tmp, random_state=RANDOM_STATE
    )
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=20000, sublinear_tf=True)
    clf = LogisticRegression(C=2.0, max_iter=1000, random_state=RANDOM_STATE)
    Xtr = vec.fit_transform(X_train)
    clf.fit(Xtr, y_train)
    # 驗證 / 測試
    Xva = vec.transform(X_val)
    Xte = vec.transform(X_test)
    p_val = clf.predict_proba(Xva)[:, 1]
    p_test = clf.predict_proba(Xte)[:, 1]
    # 最佳閾值 (F1 最大化)
    from sklearn.metrics import precision_recall_curve
    prec, rec, thr = precision_recall_curve(y_val, p_val)
    f1s = 2 * prec[:-1] * rec[:-1] / np.clip(prec[:-1] + rec[:-1], 1e-12, None)
    best_i = int(np.argmax(f1s))
    threshold = float(thr[best_i])
    print("=== 去偏 LR Baseline ===")
    print(f"Val  F1@0.5={f1_score(y_val,(p_val>=0.5).astype(int)):.4f}  ROC-AUC={roc_auc_score(y_val,p_val):.4f}")
    print(f"Test Acc={accuracy_score(y_test,(p_test>=threshold).astype(int)):.4f}  "
          f"F1={f1_score(y_test,(p_test>=threshold).astype(int)):.4f}  "
          f"ROC-AUC={roc_auc_score(y_test,p_test):.4f}  threshold={threshold:.4f}")
    bundle = {
        "vectorizer": vec, "classifier": clf, "threshold": threshold,
        "X_val": X_val.reset_index(drop=True), "y_val": y_val,
        "X_test": X_test.reset_index(drop=True), "y_test": y_test,
        "p_val": p_val, "p_test": p_test,
    }
    joblib.dump(bundle, REPORT_DIR / "innovative_model_bundle.joblib")
    return bundle


# ----------------------------- 1. 風格分類學 -----------------------------
def clickbait_style(text: str) -> str:
    t = text.lower()
    if re.match(r"^\d+", text.strip()):
        return "Listicle(數字清單體)"
    if re.search(r"\bwhich\b.*\byou\b", t) or re.search(r"\bwhat\b.*\byou\b", t) or re.search(r"\bare you\b", t):
        return "Quiz/Personality(測驗性格體)"
    if re.search(r"\bhow to\b", t):
        return "How-to/Guide(教學指南體)"
    if re.search(r"\bthis\b|\bthese\b|you won'?t|won'?t believe", t):
        return "Curiosity-gap(懸念缺口體)"
    if re.search(r"\b(fucking|stunning|amazing|shocking|perfect|incredible|crazy)\b", t):
        return "Emotional(情緒煽動體)"
    return "Pop-culture/Other(娛樂流行體)"


def run_style_taxonomy(df):
    cb = df[df.clickbait == 1].copy()
    cb["style"] = cb["headline"].apply(clickbait_style)
    counts = cb["style"].value_counts()
    print("\n=== [創新1] Clickbait 風格分類學 (Style Taxonomy) ===")
    print(counts.to_string())
    cb[["headline", "style"]].to_csv(REPORT_DIR / "innovative_style_taxonomy.csv", index=False)
    # 圖
    plt.figure(figsize=(8, 4))
    sns.barplot(x=counts.values, y=counts.index, palette="viridis", hue=counts.index, legend=False)
    plt.title("Clickbait Style Taxonomy Distribution")
    plt.xlabel("Count")
    plt.tight_layout()
    plt.savefig(REPORT_DIR / "innovative_style_taxonomy.png", dpi=150)
    plt.close()
    return cb


# ----------------------------- 2. 連續誘因強度 + 嚴重度 -----------------------------
def run_intensity_scoring(bundle):
    p = bundle["p_test"]
    y = bundle["y_test"]
    X = bundle["X_test"]
    thr = bundle["threshold"]
    # 嚴重度分級
    def severity(prob):
        if prob >= 0.85:
            return "High(高誘因)"
        if prob >= 0.60:
            return "Medium(中誘因)"
        if prob >= 0.40:
            return "Low(低誘因/邊界)"
        return "Minimal(近正常)"
    sev = [severity(v) for v in p]
    out = pd.DataFrame({"headline": X, "true_label": y, "clickbait_prob": np.round(p, 4), "severity": sev})
    print("\n=== [創新2] 連續誘因強度 (Intensity) + 嚴重度分級 ===")
    print(out["severity"].value_counts().to_string())
    # 校準檢查：不同強度區間的真實 clickbait 比例
    bins = pd.cut(p, bins=[0, 0.2, 0.4, 0.6, 0.8, 1.0], include_lowest=True)
    calib = pd.DataFrame({"bin": bins, "true": y}).groupby("bin", observed=True)["true"].agg(["count", "mean"])
    print("\n校準表 (預測機率區間 -> 真實 clickbait 比例):")
    print(calib.to_string())
    out.to_csv(REPORT_DIR / "innovative_intensity_scores.csv", index=False)
    calib.to_csv(REPORT_DIR / "innovative_calibration_bins.csv")
    return out


# ----------------------------- 3. Token 級可解釋性 -----------------------------
def run_token_attribution(bundle, top_n=8):
    vec = bundle["vectorizer"]
    clf = bundle["classifier"]
    feature_names = vec.get_feature_names_out()
    coefs = clf.coef_[0]
    # per-token contribution for each test headline
    X = bundle["X_test"]
    Xmat = vec.transform(X)
    rows = []
    for i, text in enumerate(X):
        row = Xmat[i]
        # contribution = tfidf * coef
        contribs = row.multiply(coefs).toarray().ravel()
        # top positive contributing tokens
        idx = np.argsort(contribs)[::-1][:top_n]
        toks = [(feature_names[j], round(float(contribs[j]), 4)) for j in idx if contribs[j] > 0]
        rows.append({"headline": text, "true_label": int(bundle["y_test"][i]),
                     "prob": round(float(bundle["p_test"][i]), 4),
                     "top_contributing_tokens": "; ".join(f"{t}({c})" for t, c in toks)})
    attr_df = pd.DataFrame(rows)
    attr_df.to_csv(REPORT_DIR / "innovative_token_attribution.csv", index=False)
    print("\n=== [創新3] Token 級可解釋性 (範例前 5 筆) ===")
    print(attr_df[["headline", "prob", "top_contributing_tokens"]].head(5).to_string(index=False))
    # 全域 top 特徵詞
    top_pos = np.argsort(coefs)[-15:][::-1]
    top_neg = np.argsort(coefs)[:15]
    print("\n全域 Top-15 clickbait 觸發詞:", ", ".join(feature_names[i] for i in top_pos))
    print("全域 Top-15 normal 詞:", ", ".join(feature_names[i] for i in top_neg))
    return attr_df


# ----------------------------- 4. 反事實去標題黨建議 -----------------------------
TRIGGER_PATTERNS = [
    (re.compile(r"^\d+\s+", re.I), ""),            # 數字開頭
    (re.compile(r"\byou won'?t believe\b", re.I), ""),
    (re.compile(r"\bthis\b", re.I), "the"),
    (re.compile(r"\bthese\b", re.I), "the"),
    (re.compile(r"\bhow to\b", re.I), "guide to"),
]


def declickbait_rewrite(text: str, vec, clf) -> dict:
    orig_prob = float(clf.predict_proba(vec.transform([text.lower()]))[0, 1])
    # 嘗試遮蔽觸發 token (移除 top contributing tokens)
    Xmat = vec.transform([text.lower()])
    coefs = clf.coef_[0]
    contribs = Xmat[0].multiply(coefs).toarray().ravel()
    fnames = vec.get_feature_names_out()
    top_idx = np.argsort(contribs)[::-1][:5]
    trigger_tokens = [fnames[j] for j in top_idx if contribs[j] > 0]
    # 建構反事實文本：移除/替換觸發詞
    cf_text = text
    for tok in trigger_tokens:
        # 移除該 token (word-level)
        cf_text = re.sub(r"\b" + re.escape(tok) + r"\b", "", cf_text, flags=re.I)
    cf_text = re.sub(r"\s+", " ", cf_text).strip()
    if not cf_text:
        cf_text = text
    cf_prob = float(clf.predict_proba(vec.transform([cf_text.lower()]))[0, 1])
    return {
        "original": text,
        "original_prob": round(orig_prob, 4),
        "trigger_tokens": ", ".join(trigger_tokens),
        "counterfactual_text": cf_text,
        "counterfactual_prob": round(cf_prob, 4),
        "prob_reduction": round(orig_prob - cf_prob, 4),
    }


def run_counterfactuals(bundle, n=12):
    vec = bundle["vectorizer"]; clf = bundle["classifier"]
    cb_texts = bundle["X_test"][bundle["y_test"] == 1].tolist()[:n]
    rows = [declickbait_rewrite(t, vec, clf) for t in cb_texts]
    cf_df = pd.DataFrame(rows)
    cf_df.to_csv(REPORT_DIR / "innovative_counterfactuals.csv", index=False)
    print("\n=== [創新4] 反事實去標題黨建議 (範例前 5 筆) ===")
    print(cf_df[["original", "trigger_tokens", "counterfactual_text", "original_prob", "counterfactual_prob", "prob_reduction"]].head(5).to_string(index=False))
    return cf_df


# ----------------------------- 5. 共形預測 (Conformal Prediction) -----------------------------
def run_conformal_prediction(bundle, alpha=0.05):
    """使用驗證集 nonconformity scores 建立 1-alpha 覆蓋率的預測集合。"""
    vec = bundle["vectorizer"]; clf = bundle["classifier"]
    X_val = bundle["X_val"]; y_val = bundle["y_val"]
    X_test = bundle["X_test"]; y_test = bundle["y_test"]
    p_val = bundle["p_val"]; p_test = bundle["p_test"]
    # nonconformity: 1 - p(true class)
    nonconf = np.where(y_val == 1, 1 - p_val, p_val)
    # quantile (finite sample correction)
    n = len(nonconf)
    q_level = np.ceil((n + 1) * (1 - alpha)) / n
    q_level = min(q_level, 1.0)
    qhat = np.quantile(nonconf, q_level, method="higher")
    # 預測集合：包含 label 若 1 - p(label) <= qhat
    def pred_set(p):
        s = []
        if p >= 1 - qhat:  # class 1 nonconf = 1-p <= qhat -> p >= 1-qhat
            s.append(1)
        if (1 - p) >= 1 - qhat:  # class 0 nonconf = p <= qhat -> p <= qhat? check: nonconf for 0 = p; include if p <= qhat
            # careful: include class 0 if p <= qhat
            pass
        # redo cleanly
        s = []
        if (1 - p) <= qhat:
            s.append(1)
        if p <= qhat:
            s.append(0)
        return s
    sets = [pred_set(p) for p in p_test]
    # coverage: true label in set
    coverage = np.mean([int(y_test[i] in sets[i]) for i in range(len(y_test))])
    # set sizes
    sizes = [len(s) for s in sets]
    singleton = np.mean([1 if len(s) == 1 else 0 for s in sets])
    empty = np.mean([1 if len(s) == 0 else 0 for s in sets])
    both = np.mean([1 if len(s) == 2 else 0 for s in sets])
    # abstention: sets with size 2 (ambiguous) or empty
    abstain_mask = np.array([len(s) != 1 for s in sets])
    print("\n=== [創新5] 共形預測 (Conformal Prediction, 95% 覆蓋) ===")
    print(f"qhat={qhat:.4f}  Coverage={coverage:.4f} (目標 >=0.95)")
    print(f"Singleton={singleton:.4f}  Ambiguous(2)={both:.4f}  Empty={empty:.4f}  Abstain={abstain_mask.mean():.4f}")
    out = pd.DataFrame({
        "headline": X_test, "true_label": y_test, "prob": np.round(p_test, 4),
        "pred_set": [str(s) for s in sets], "set_size": sizes,
        "abstain": abstain_mask,
    })
    out.to_csv(REPORT_DIR / "innovative_conformal.csv", index=False)
    # 選擇性分類：僅對 singleton 預測，計算 accuracy
    sel_idx = [i for i in range(len(sets)) if len(sets[i]) == 1]
    if sel_idx:
        sel_pred = np.array([sets[i][0] for i in sel_idx])
        sel_acc = accuracy_score(y_test[sel_idx], sel_pred)
        print(f"選擇性分類 (僅 singleton) 準確率={sel_acc:.4f}  覆蓋率={len(sel_idx)/len(sets):.4f}")
    return out


# ----------------------------- 6. 主動學習佇列 -----------------------------
def run_active_learning_queue(bundle, pool_size=50):
    """以不確定性抽樣 (prob 最接近 0.5) 從測試池選出待標註樣本。"""
    X_test = bundle["X_test"]; p_test = bundle["p_test"]
    uncertainty = np.abs(p_test - 0.5)
    order = np.argsort(uncertainty)
    idx = order[:pool_size]
    queue = pd.DataFrame({
        "rank": range(1, pool_size + 1),
        "headline": X_test.iloc[idx].values,
        "model_prob": np.round(p_test[idx], 4),
        "uncertainty": np.round(uncertainty[idx], 4),
        "suggested_label": (p_test[idx] >= 0.5).astype(int),
    })
    queue.to_csv(REPORT_DIR / "innovative_active_learning_queue.csv", index=False)
    print("\n=== [創新6] 主動學習佇列 (前 10 筆最不確定樣本) ===")
    print(queue.head(10).to_string(index=False))
    return queue


# ----------------------------- 7. 對抗魯棒性 -----------------------------
def adversarial_variants(text: str):
    """產生對抗性改寫：移除 you/your、移除數字開頭、轉為小寫問句等。"""
    variants = {}
    variants["remove_you"] = re.sub(r"\b(you|your|you're|yours)\b", "", text, flags=re.I)
    variants["remove_numbers"] = re.sub(r"\b\d+\b", "", text)
    variants["lowercase_all"] = text.lower()
    # remove trigger listicle number prefix
    variants["strip_listicle_prefix"] = re.sub(r"^\d+\s+", "", text)
    for k in variants:
        variants[k] = re.sub(r"\s+", " ", variants[k]).strip()
    return variants


def run_adversarial_robustness(bundle):
    vec = bundle["vectorizer"]; clf = bundle["classifier"]
    cb_texts = bundle["X_test"][bundle["y_test"] == 1].tolist()
    # sample 200
    sample = cb_texts[:200]
    orig_probs = clf.predict_proba(vec.transform([t.lower() for t in sample]))[:, 1]
    orig_recall = np.mean(orig_probs >= bundle["threshold"])
    results = {"original_recall": round(float(orig_recall), 4), "n": len(sample)}
    variant_recalls = {}
    for name in ["remove_you", "remove_numbers", "lowercase_all", "strip_listicle_prefix"]:
        v_texts = []
        for t in sample:
            v = adversarial_variants(t)[name]
            v_texts.append(v if v else t)
        probs = clf.predict_proba(vec.transform([v.lower() for v in v_texts]))[:, 1]
        variant_recalls[name] = round(float(np.mean(probs >= bundle["threshold"])), 4)
    results["variant_recall"] = variant_recalls
    print("\n=== [創新7] 對抗魯棒性 (Clickbait 召回率) ===")
    print(f"原始召回率: {results['original_recall']}")
    for k, v in variant_recalls.items():
        print(f"  {k}: recall={v}  (drop={round(results['original_recall']-v,4)})")
    pd.DataFrame([results]).to_csv(REPORT_DIR / "innovative_adversarial.csv", index=False)
    return results


# ----------------------------- 8. 切片公平性審計 -----------------------------
def run_slice_fairness(bundle):
    X_test = bundle["X_test"]; y_test = bundle["y_test"]; p_test = bundle["p_test"]
    thr = bundle["threshold"]
    y_pred = (p_test >= thr).astype(int)
    df = pd.DataFrame({"headline": X_test, "true": y_test, "pred": y_pred, "prob": p_test})
    df["word_len"] = df["headline"].str.split().str.len()
    df["has_number"] = df["headline"].str.contains(r"\d").astype(int)
    df["has_you"] = df["headline"].str.contains(r"\byou\b", case=False).astype(int)
    df["length_bucket"] = pd.cut(df["word_len"], bins=[0, 5, 9, 13, 100], labels=["<=5", "6-9", "10-13", ">=14"])
    slices = {}
    for col in ["length_bucket", "has_number", "has_you"]:
        g = df.groupby(col, observed=True).apply(
            lambda d: pd.Series({
                "n": len(d),
                "accuracy": (d["true"] == d["pred"]).mean(),
                "f1": f1_score(d["true"], d["pred"], zero_division=0),
                "fp_rate": ((d["pred"]==1)&(d["true"]==0)).mean(),
                "fn_rate": ((d["pred"]==0)&(d["true"]==1)).mean(),
            }), include_groups=False
        )
        slices[col] = g
        print(f"\n--- 切片: {col} ---")
        print(g.round(4).to_string())
    # 儲存
    out_rows = []
    for col, g in slices.items():
        gg = g.copy(); gg.insert(0, "slice_dim", col); gg.insert(1, "slice_value", gg.index.astype(str))
        out_rows.append(gg.reset_index(drop=True))
    pd.concat(out_rows, ignore_index=True).to_csv(REPORT_DIR / "innovative_slice_fairness.csv", index=False)
    return slices


# ----------------------------- Main -----------------------------
def main():
    df = load_data()
    bundle = train_debiased_model(df)
    run_style_taxonomy(df)
    run_intensity_scoring(bundle)
    run_token_attribution(bundle)
    run_counterfactuals(bundle)
    run_conformal_prediction(bundle)
    run_active_learning_queue(bundle)
    run_adversarial_robustness(bundle)
    run_slice_fairness(bundle)
    print("\n\n全部創新模組已完成，報告輸出至 reports/innovative_*")


if __name__ == "__main__":
    main()
