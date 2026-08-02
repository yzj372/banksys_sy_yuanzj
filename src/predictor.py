"""预测服务模块。

提供单条预测与批量预测功能。
"""

import logging
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline

from src.data_loader import ALL_FEATURES
from src.model import load_model

logger = logging.getLogger(__name__)

# 类别特征的合法选项（从训练数据中提取，确保前端表单一致性）
CATEGORY_OPTIONS: dict[str, list[str]] = {
    "job": [
        "admin.",
        "blue-collar",
        "entrepreneur",
        "housemaid",
        "management",
        "retired",
        "self-employed",
        "services",
        "student",
        "technician",
        "unemployed",
        "unknown",
    ],
    "marital": ["divorced", "married", "single", "unknown"],
    "education": [
        "basic.4y",
        "basic.6y",
        "basic.9y",
        "high.school",
        "illiterate",
        "professional.course",
        "university.degree",
        "unknown",
    ],
    "default": ["no", "unknown", "yes"],
    "housing": ["no", "unknown", "yes"],
    "loan": ["no", "unknown", "yes"],
    "contact": ["cellular", "telephone"],
    "month": [
        "jan",
        "feb",
        "mar",
        "apr",
        "may",
        "jun",
        "jul",
        "aug",
        "sep",
        "oct",
        "nov",
        "dec",
    ],
    "day_of_week": ["mon", "tue", "wed", "thu", "fri"],
    "poutcome": ["failure", "nonexistent", "success"],
}

# 数值特征的默认范围（min, max, default）
NUMERIC_RANGES: dict[str, dict[str, float]] = {
    "age": {"min": 16, "max": 101, "default": 40},
    "duration": {"min": 0, "max": 5000, "default": 300},
    "campaign": {"min": 1, "max": 56, "default": 2},
    "pdays": {"min": 0, "max": 999, "default": 999},
    "previous": {"min": 0, "max": 7, "default": 0},
    "emp_var_rate": {"min": -3.4, "max": 1.4, "default": 0.0},
    "cons_price_index": {"min": 89.0, "max": 99.0, "default": 93.0},
    "cons_conf_index": {"min": -51.0, "max": -26.0, "default": -38.0},
    "lending_rate3m": {"min": 0.5, "max": 5.5, "default": 3.0},
    "nr_employed": {"min": 4700.0, "max": 5500.0, "default": 5100.0},
}


def predict_single(
    features: dict,
    pipeline: Pipeline | None = None,
    model_path: Path | None = None,
) -> dict:
    """对单条客户数据进行预测。

    Args:
        features: 字典，包含所有特征列的值。
        pipeline: 已加载的 sklearn Pipeline（可选，不传则自动加载）。
        model_path: 模型文件路径（可选）。

    Returns:
        包含预测结果与概率的字典:
            {"subscribe": "yes"|"no", "probability": 0.xxx}
    """
    if pipeline is None:
        pipeline = load_model(model_path)

    input_df = pd.DataFrame([features])[ALL_FEATURES]

    proba = pipeline.predict_proba(input_df)[0]
    pred_class = pipeline.predict(input_df)[0]

    return {
        "subscribe": "yes" if pred_class == 1 else "no",
        "probability": round(float(proba[1]), 4),
    }


def predict_batch(
    df: pd.DataFrame,
    pipeline: Pipeline | None = None,
    model_path: Path | None = None,
) -> pd.DataFrame:
    """批量预测。

    Args:
        df: 包含特征列的 DataFrame。
        pipeline: 已加载的 Pipeline（可选）。
        model_path: 模型文件路径（可选）。

    Returns:
        原 DataFrame 追加两列：subscribe（预测类别）、probability（认购概率）。
    """
    if pipeline is None:
        pipeline = load_model(model_path)

    # 校验必需列
    missing_cols = set(ALL_FEATURES) - set(df.columns)
    if missing_cols:
        raise ValueError(f"输入数据缺少必需列: {sorted(missing_cols)}")

    x_data = df[ALL_FEATURES]

    proba = pipeline.predict_proba(x_data)[:, 1]
    pred = pipeline.predict(x_data)

    result = df.copy()
    result["subscribe"] = ["yes" if p == 1 else "no" for p in pred]
    result["probability"] = [round(float(p), 4) for p in proba]
    return result
