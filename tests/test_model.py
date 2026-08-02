"""模型训练模块的单元测试。"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.data_loader import load_train
from src.model import (
    build_pipeline,
    get_feature_importance,
    load_model,
    save_model,
    train_model,
)


class TestBuildPipeline:
    """测试 build_pipeline。"""

    def test_build_pipeline_is_sklearn_pipeline(self):
        """返回 sklearn Pipeline 对象。"""
        from sklearn.pipeline import Pipeline

        pipe = build_pipeline()
        assert isinstance(pipe, Pipeline)

    def test_build_pipeline_has_preprocessor_and_classifier(self):
        """Pipeline 包含 preprocessor 和 classifier 步骤。"""
        pipe = build_pipeline()
        assert "preprocessor" in pipe.named_steps
        assert "classifier" in pipe.named_steps


class TestTrainModel:
    """测试 train_model。"""

    @pytest.fixture(scope="class")
    @classmethod
    def trained(cls):
        """训练模型，返回 (pipeline, metrics)。"""
        df = load_train()
        return train_model(df)

    def test_train_model_returns_tuple(self, trained):
        """返回 (Pipeline, dict) 元组。"""
        pipeline, metrics = trained
        from sklearn.pipeline import Pipeline

        assert isinstance(pipeline, Pipeline)
        assert isinstance(metrics, dict)

    def test_train_model_metrics_keys(self, trained):
        """metrics 包含所有关键指标。"""
        _, metrics = trained
        for key in [
            "accuracy",
            "precision",
            "recall",
            "f1_score",
            "roc_auc",
            "confusion_matrix",
            "train_samples",
            "test_samples",
        ]:
            assert key in metrics

    def test_train_model_metrics_range(self, trained):
        """各指标在 0~1 合理范围内。"""
        _, metrics = trained
        assert 0.0 < metrics["accuracy"] <= 1.0
        assert 0.0 < metrics["precision"] <= 1.0
        assert 0.0 < metrics["recall"] <= 1.0
        assert 0.0 < metrics["f1_score"] <= 1.0
        assert 0.5 < metrics["roc_auc"] <= 1.0  # AUC 至少比随机好

    def test_train_model_reproducible(self):
        """固定随机种子，两次训练应得到相同结果。"""
        df = load_train()
        _, metrics1 = train_model(df)
        _, metrics2 = train_model(df)
        assert metrics1["accuracy"] == metrics2["accuracy"]
        assert metrics1["roc_auc"] == metrics2["roc_auc"]

    def test_train_model_train_test_split(self, trained):
        """训练/测试集划分合理。"""
        _, metrics = trained
        assert metrics["train_samples"] > metrics["test_samples"]
        assert metrics["train_samples"] + metrics["test_samples"] == len(load_train())


class TestSaveAndLoadModel:
    """测试模型持久化。"""

    def test_save_and_load_model(self, tmp_path):
        """保存后加载，predict 结果一致。"""
        df = load_train()
        pipeline, _ = train_model(df)

        # 保存到临时路径
        save_path = tmp_path / "test_model.pkl"
        save_model(pipeline, path=save_path)

        assert save_path.exists()

        # 加载
        loaded = load_model(path=save_path)
        from sklearn.pipeline import Pipeline

        assert isinstance(loaded, Pipeline)

        # 相同输入应得到相同预测
        x_sample = df.iloc[:5]
        from src.data_loader import ALL_FEATURES

        pred_orig = pipeline.predict(x_sample[ALL_FEATURES])
        pred_loaded = loaded.predict(x_sample[ALL_FEATURES])
        assert np.array_equal(pred_orig, pred_loaded)

    def test_load_model_file_not_found(self):
        """加载不存在的模型文件抛出 FileNotFoundError。"""
        with pytest.raises(FileNotFoundError, match="模型文件不存在"):
            load_model(path=Path("/nonexistent/model.pkl"))


class TestGetFeatureImportance:
    """测试 get_feature_importance。"""

    def test_get_feature_importance_returns_dataframe(self):
        """返回 DataFrame。"""
        df = load_train()
        pipeline, _ = train_model(df)
        importance = get_feature_importance(pipeline)
        assert isinstance(importance, pd.DataFrame)
        assert "feature" in importance.columns
        assert "importance" in importance.columns

    def test_feature_importance_sums_to_one(self):
        """特征重要性之和 ≈ 1。"""
        df = load_train()
        pipeline, _ = train_model(df)
        importance = get_feature_importance(pipeline)
        assert abs(importance["importance"].sum() - 1.0) < 0.01
