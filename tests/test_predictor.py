"""预测服务模块的单元测试。"""

import pandas as pd
import pytest

from src.data_loader import ALL_FEATURES, load_test, load_train
from src.model import train_model
from src.predictor import CATEGORY_OPTIONS, NUMERIC_RANGES, predict_batch, predict_single


@pytest.fixture(scope="module")
def trained_pipeline():
    """模块级 fixture：训练模型，供所有测试复用。"""
    df = load_train()
    pipeline, _ = train_model(df)
    return pipeline


@pytest.fixture
def valid_features():
    """构造一个合法的特征输入字典。"""
    features = {}
    for col in ALL_FEATURES:
        if col in CATEGORY_OPTIONS:
            features[col] = CATEGORY_OPTIONS[col][0]
        else:
            ranges = NUMERIC_RANGES[col]
            features[col] = ranges["default"]
    return features


class TestPredictSingle:
    """测试单条预测。"""

    def test_predict_single_returns_dict(self, trained_pipeline, valid_features):
        """返回包含 subscribe 和 probability 的字典。"""
        result = predict_single(valid_features, pipeline=trained_pipeline)
        assert isinstance(result, dict)
        assert "subscribe" in result
        assert "probability" in result

    def test_predict_single_subscribe_values(self, trained_pipeline, valid_features):
        """subscribe 为 yes 或 no。"""
        result = predict_single(valid_features, pipeline=trained_pipeline)
        assert result["subscribe"] in ("yes", "no")

    def test_predict_single_probability_range(self, trained_pipeline, valid_features):
        """probability 在 0~1 之间。"""
        result = predict_single(valid_features, pipeline=trained_pipeline)
        assert 0.0 <= result["probability"] <= 1.0

    def test_predict_single_consistent(self, trained_pipeline, valid_features):
        """相同输入应返回相同结果。"""
        r1 = predict_single(valid_features, pipeline=trained_pipeline)
        r2 = predict_single(valid_features, pipeline=trained_pipeline)
        assert r1["subscribe"] == r2["subscribe"]
        assert r1["probability"] == r2["probability"]


class TestPredictBatch:
    """测试批量预测。"""

    def test_predict_batch_returns_dataframe(self, trained_pipeline):
        """返回 DataFrame。"""
        df = load_test().head(20)
        result = predict_batch(df, pipeline=trained_pipeline)
        assert isinstance(result, pd.DataFrame)

    def test_predict_batch_adds_prediction_columns(self, trained_pipeline):
        """结果包含 subscribe 和 probability 列。"""
        df = load_test().head(10)
        result = predict_batch(df, pipeline=trained_pipeline)
        assert "subscribe" in result.columns
        assert "probability" in result.columns
        assert set(result["subscribe"].unique()).issubset({"yes", "no"})

    def test_predict_batch_probability_range(self, trained_pipeline):
        """所有概率在 0~1。"""
        df = load_test().head(10)
        result = predict_batch(df, pipeline=trained_pipeline)
        assert result["probability"].between(0, 1).all()

    def test_predict_batch_row_count_preserved(self, trained_pipeline):
        """输出行数 = 输入行数。"""
        df = load_test().head(15)
        result = predict_batch(df, pipeline=trained_pipeline)
        assert len(result) == len(df)

    def test_predict_batch_missing_columns_raises(self, trained_pipeline):
        """缺少必需列时抛出 ValueError。"""
        bad_df = pd.DataFrame({"age": [30, 40]})
        with pytest.raises(ValueError, match="缺少必需列"):
            predict_batch(bad_df, pipeline=trained_pipeline)
