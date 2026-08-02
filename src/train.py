"""离线训练脚本。

运行方式：
    python -m src.train

功能：
    1. 加载 data/train.csv
    2. 训练 RandomForest 分类模型
    3. 输出评估指标
    4. 保存模型至 model/model.pkl
"""

import logging
import sys

from src.data_loader import load_train
from src.model import save_model, train_model

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


def main() -> None:
    """主训练流程。"""
    logger.info("===== 银行营销认购预测模型 — 离线训练 =====")

    # 1. 加载数据
    logger.info("加载训练数据: data/train.csv")
    df = load_train()
    logger.info("数据规模: %d 行 × %d 列", len(df), len(df.columns))

    # 2. 训练模型
    logger.info("开始训练模型（RandomForest，class_weight='balanced'）...")
    pipeline, metrics = train_model(df)

    # 3. 输出评估指标
    logger.info("===== 模型评估结果 =====")
    logger.info("训练样本数: %d", metrics["train_samples"])
    logger.info("测试样本数: %d", metrics["test_samples"])
    logger.info("准确率 (Accuracy):  %.4f", metrics["accuracy"])
    logger.info("精确率 (Precision): %.4f", metrics["precision"])
    logger.info("召回率 (Recall):    %.4f", metrics["recall"])
    logger.info("F1 Score:          %.4f", metrics["f1_score"])
    logger.info("ROC AUC:           %.4f", metrics["roc_auc"])
    logger.info("混淆矩阵:\n%s", metrics["confusion_matrix"])
    logger.info("分类报告:\n%s", metrics["classification_report"])

    # 4. 保存模型
    save_model(pipeline)
    logger.info("===== 训练完成 =====")


if __name__ == "__main__":
    main()
