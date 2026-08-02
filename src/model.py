"""模型训练模块。

提供数据预处理管道构建、模型训练与评估、模型持久化功能。
"""

import logging
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data_loader import CATEGORICAL_FEATURES, NUMERIC_FEATURES, TARGET

logger = logging.getLogger(__name__)

MODEL_DIR = Path(__file__).resolve().parent.parent / "model"
MODEL_PATH = MODEL_DIR / "model.pkl"

RANDOM_SEED = 42


def build_pipeline() -> Pipeline:
    """构建数据预处理 + 分类模型的 Pipeline。

    预处理：
        - 数值特征：StandardScaler 标准化
        - 类别特征：OneHotEncoder（handle_unknown='ignore'）
    模型：
        - RandomForestClassifier（带 class_weight='balanced' 处理类别不平衡）

    Returns:
        sklearn Pipeline，包含预处理和分类器。
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAL_FEATURES,
            ),
        ],
        remainder="drop",
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=200,
                    max_depth=15,
                    class_weight="balanced",
                    random_state=RANDOM_SEED,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    return pipeline


def train_model(df: pd.DataFrame) -> tuple[Pipeline, dict]:
    """训练分类模型并返回评估指标。

    Args:
        df: 包含特征列和目标列的 DataFrame。

    Returns:
        (训练好的 Pipeline, 评估指标字典)
    """
    x_data = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_data = (df[TARGET] == "yes").astype(int)

    x_train, x_test, y_train, y_test = train_test_split(
        x_data, y_data, test_size=0.2, random_state=RANDOM_SEED, stratify=y_data
    )

    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)

    y_pred = pipeline.predict(x_test)
    y_prob = pipeline.predict_proba(x_test)[:, 1]

    metrics = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred)), 4),
        "recall": round(float(recall_score(y_test, y_pred)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(y_test, y_pred, target_names=["no", "yes"]),
        "train_samples": len(x_train),
        "test_samples": len(x_test),
    }
    return pipeline, metrics


def save_model(pipeline: Pipeline, path: Path | None = None) -> None:
    """将训练好的 Pipeline 保存到磁盘。

    Args:
        pipeline: 已训练的 sklearn Pipeline。
        path: 保存路径，默认 model/model.pkl。
    """
    save_path = path or MODEL_PATH
    save_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, save_path)
    logger.info("模型已保存至: %s", save_path)


def load_model(path: Path | None = None) -> Pipeline:
    """从磁盘加载已训练的 Pipeline。

    Args:
        path: 模型文件路径，默认 model/model.pkl。

    Returns:
        已训练的 sklearn Pipeline。

    Raises:
        FileNotFoundError: 模型文件不存在时抛出。
    """
    load_path = path or MODEL_PATH
    if not load_path.exists():
        raise FileNotFoundError(
            f"模型文件不存在: {load_path}\n请先运行训练脚本: python -m src.train"
        )
    return joblib.load(load_path)


def get_feature_importance(pipeline: Pipeline) -> pd.DataFrame:
    """提取模型特征重要性。

    Args:
        pipeline: 已训练的 sklearn Pipeline。

    Returns:
        包含 feature 和 importance 列的 DataFrame，按重要性降序排列。
    """
    classifier = pipeline.named_steps["classifier"]
    preprocessor = pipeline.named_steps["preprocessor"]

    # 获取 OneHotEncoder 展开后的类别特征名
    cat_encoder = preprocessor.named_transformers_["cat"]
    cat_feature_names = cat_encoder.get_feature_names_out(CATEGORICAL_FEATURES).tolist()

    all_feature_names = NUMERIC_FEATURES + cat_feature_names

    importance_df = pd.DataFrame(
        {"feature": all_feature_names, "importance": classifier.feature_importances_}
    ).sort_values("importance", ascending=False)

    return importance_df
