"""数据加载模块的单元测试。"""

import pandas as pd

from src.data_loader import (
    ALL_FEATURES,
    TARGET,
    get_categorical_stats,
    get_data_summary,
    get_numeric_stats,
    load_test,
    load_train,
)


class TestLoadTrain:
    """测试 load_train 函数。"""

    def test_load_train_returns_dataframe(self):
        """load_train 返回 DataFrame。"""
        df = load_train()
        assert isinstance(df, pd.DataFrame)

    def test_load_train_has_expected_columns(self):
        """训练数据包含所有特征列 + subscribe。"""
        df = load_train()
        expected = set(ALL_FEATURES + [TARGET, "id"])
        assert expected.issubset(set(df.columns))

    def test_load_train_has_expected_rows(self):
        """训练数据行数合理（> 0）。"""
        df = load_train()
        assert len(df) > 0

    def test_load_train_subscribe_values(self):
        """subscribe 列仅包含 yes / no。"""
        df = load_train()
        assert set(df[TARGET].unique()) == {"yes", "no"}


class TestLoadTest:
    """测试 load_test 函数。"""

    def test_load_test_returns_dataframe(self):
        """load_test 返回 DataFrame。"""
        df = load_test()
        assert isinstance(df, pd.DataFrame)

    def test_load_test_no_subscribe_column(self):
        """测试数据不应包含 subscribe 列（无标签）。"""
        df = load_test()
        assert TARGET not in df.columns

    def test_load_test_has_feature_columns(self):
        """测试数据包含所有特征列。"""
        df = load_test()
        for col in ALL_FEATURES:
            assert col in df.columns


class TestGetDataSummary:
    """测试 get_data_summary 函数。"""

    def test_get_data_summary_keys(self):
        """返回字典包含必要键。"""
        df = load_train()
        summary = get_data_summary(df)
        for key in ["rows", "cols", "column_types", "missing", "missing_rate"]:
            assert key in summary

    def test_get_data_summary_rows_match(self):
        """rows 与 DataFrame 行数一致。"""
        df = load_train()
        summary = get_data_summary(df)
        assert summary["rows"] == len(df)


class TestGetNumericStats:
    """测试 get_numeric_stats 函数。"""

    def test_get_numeric_stats_keys(self):
        """返回字典包含必要统计量。"""
        df = load_train()
        stats = get_numeric_stats(df, "age")
        for key in ["mean", "std", "min", "q25", "median", "q75", "max"]:
            assert key in stats

    def test_get_numeric_stats_min_le_max(self):
        """min <= max。"""
        df = load_train()
        stats = get_numeric_stats(df, "age")
        assert stats["min"] <= stats["max"]


class TestGetCategoricalStats:
    """测试 get_categorical_stats 函数。"""

    def test_get_categorical_stats_columns(self):
        """返回 DataFrame 包含 total 和 subscribe_rate。"""
        df = load_train()
        stats = get_categorical_stats(df, "job")
        assert "total" in stats.columns
        assert "subscribe_rate" in stats.columns

    def test_get_categorical_stats_rate_range(self):
        """subscribe_rate 在 0~100 之间。"""
        df = load_train()
        stats = get_categorical_stats(df, "marital")
        assert stats["subscribe_rate"].between(0, 100).all()
