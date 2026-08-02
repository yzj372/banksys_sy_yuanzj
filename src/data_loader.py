"""数据加载与预处理模块。

提供训练数据与测试数据的加载、基础统计信息提取功能。
"""

from pathlib import Path

import pandas as pd

# 项目根目录（相对于本文件向上两级）
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
TRAIN_PATH = DATA_DIR / "train.csv"
TEST_PATH = DATA_DIR / "test.csv"

# 特征列（排除 id 和 subscribe）
NUMERIC_FEATURES = [
    "age",
    "duration",
    "campaign",
    "pdays",
    "previous",
    "emp_var_rate",
    "cons_price_index",
    "cons_conf_index",
    "lending_rate3m",
    "nr_employed",
]

CATEGORICAL_FEATURES = [
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "month",
    "day_of_week",
    "poutcome",
]

TARGET = "subscribe"

ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def load_train() -> pd.DataFrame:
    """加载训练数据。

    Returns:
        包含特征列和目标列 subscribe 的 DataFrame。
    """
    if not TRAIN_PATH.exists():
        raise FileNotFoundError(f"训练数据文件不存在: {TRAIN_PATH}")
    df = pd.read_csv(TRAIN_PATH)
    return df


def load_test() -> pd.DataFrame:
    """加载测试数据（无标签，用于批量预测）。

    Returns:
        包含特征列（不含 subscribe）的 DataFrame。
    """
    if not TEST_PATH.exists():
        raise FileNotFoundError(f"测试数据文件不存在: {TEST_PATH}")
    df = pd.read_csv(TEST_PATH)
    return df


def get_data_summary(df: pd.DataFrame) -> dict:
    """生成数据集概览信息。

    Args:
        df: 数据 DataFrame。

    Returns:
        包含行数、列数、缺失值统计、数据类型等信息的字典。
    """
    summary = {
        "rows": len(df),
        "cols": len(df.columns),
        "column_types": {},
        "missing": {},
        "missing_rate": {},
    }
    for col in df.columns:
        summary["column_types"][col] = str(df[col].dtype)
        missing_count = int(df[col].isnull().sum())
        summary["missing"][col] = missing_count
        summary["missing_rate"][col] = round(missing_count / len(df) * 100, 2)
    return summary


def get_numeric_stats(df: pd.DataFrame, column: str) -> dict:
    """计算数值列的基础统计量。

    Args:
        df: 数据 DataFrame。
        column: 数值列名。

    Returns:
        包含均值、标准差、分位数等的字典。
    """
    series = df[column]
    return {
        "mean": round(float(series.mean()), 2),
        "std": round(float(series.std()), 2),
        "min": float(series.min()),
        "q25": float(series.quantile(0.25)),
        "median": float(series.median()),
        "q75": float(series.quantile(0.75)),
        "max": float(series.max()),
    }


def get_categorical_stats(df: pd.DataFrame, column: str, target: str = TARGET) -> pd.DataFrame:
    """计算类别特征的统计信息（数量 + 认购率）。

    Args:
        df: 数据 DataFrame。
        column: 类别列名。
        target: 目标列名，默认 subscribe。

    Returns:
        包含各类别计数与认购率的 DataFrame。
    """
    stats = (
        df.groupby(column)[target]
        .agg(total="count", subscribed=lambda x: (x == "yes").sum())
        .reset_index()
    )
    stats["subscribe_rate"] = round(stats["subscribed"] / stats["total"] * 100, 2)
    return stats
