"""银行营销数据分析与认购预测系统 — Streamlit 主入口。

提供两大功能页面：
    - 数据分析看板：数据总览、分布可视化、相关性热力图、交互筛选
    - 在线预测：特征表单输入、单条预测、批量预测

启动方式：
    streamlit run app.py --server.port 8888 --server.address 0.0.0.0
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.data_loader import (
    ALL_FEATURES,
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES,
    TARGET,
    get_categorical_stats,
    get_data_summary,
    get_numeric_stats,
    load_train,
)
from src.predictor import (
    CATEGORY_OPTIONS,
    NUMERIC_RANGES,
    predict_batch,
    predict_single,
)

# ── 页面配置 ─────────────────────────────────────────────
st.set_page_config(
    page_title="银行营销数据分析与认购预测系统",
    page_icon="🏦",
    layout="wide",
)

st.title("🏦 银行营销数据分析与认购预测系统")
st.markdown("基于葡萄牙银行电话营销数据，提供交互式数据分析与定期存款认购预测。")

# ── 数据加载（缓存） ──────────────────────────────────────


@st.cache_data(ttl=3600)
def get_train_data() -> pd.DataFrame:
    """加载训练数据（带缓存）。"""
    return load_train()


# ── 侧边栏 — 全局筛选（仅对分析页生效） ──────────────────


def build_sidebar_filters(df: pd.DataFrame) -> dict:
    """构建侧边栏全局筛选器。

    Args:
        df: 训练数据 DataFrame。

    Returns:
        筛选条件字典。
    """
    st.sidebar.header("🔍 全局筛选（数据分析页）")

    filters = {}

    # 年龄范围
    min_age = int(df["age"].min())
    max_age = int(df["age"].max())
    age_range = st.sidebar.slider(
        "年龄范围",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age),
    )
    filters["age"] = age_range

    # 职业多选
    jobs = sorted(df["job"].dropna().unique())
    selected_jobs = st.sidebar.multiselect(
        "职业",
        options=jobs,
        default=jobs,
    )
    filters["job"] = selected_jobs

    # 月份多选
    months = sorted(df["month"].dropna().unique())
    selected_months = st.sidebar.multiselect(
        "联系月份",
        options=months,
        default=months,
    )
    filters["month"] = selected_months

    return filters


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """应用筛选条件。

    Args:
        df: 原始数据。
        filters: 筛选条件字典。

    Returns:
        筛选后的 DataFrame。
    """
    filtered = df.copy()
    if filters.get("age"):
        lo, hi = filters["age"]
        filtered = filtered[(filtered["age"] >= lo) & (filtered["age"] <= hi)]
    if filters.get("job"):
        filtered = filtered[filtered["job"].isin(filters["job"])]
    if filters.get("month"):
        filtered = filtered[filtered["month"].isin(filters["month"])]
    return filtered


# ── 数据分析页面 ─────────────────────────────────────────


def render_analysis_page(df: pd.DataFrame) -> None:
    """渲染数据分析 Tab 的全部内容。

    Args:
        df: 训练数据 DataFrame（可能已应用筛选）。
    """
    st.header("📊 数据分析看板")

    # ── US-01: 数据总览 ──
    st.subheader("1. 数据总览")
    summary = get_data_summary(df)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📋 总行数", f"{summary['rows']:,}")
    with col2:
        st.metric("📐 总列数", summary["cols"])
    with col3:
        has_missing = any(v > 0 for v in summary["missing"].values())
        st.metric("✅ 数据完整性", "有缺失" if has_missing else "无缺失值")

    # 列信息表格
    with st.expander("📋 列信息详情", expanded=False):
        col_info = pd.DataFrame(
            {
                "列名": list(summary["column_types"].keys()),
                "类型": list(summary["column_types"].values()),
                "缺失数": list(summary["missing"].values()),
                "缺失率(%)": list(summary["missing_rate"].values()),
            }
        )
        st.dataframe(col_info, width="stretch", hide_index=True)

    st.divider()

    # ── US-02: 目标变量分布 ──
    st.subheader("2. 目标变量分布 — 认购情况")
    sub_counts = df[TARGET].value_counts().reset_index()
    sub_counts.columns = ["subscribe", "count"]
    sub_counts["percentage"] = round(sub_counts["count"] / sub_counts["count"].sum() * 100, 2)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.pie(
            sub_counts,
            values="count",
            names="subscribe",
            color="subscribe",
            color_discrete_map={"yes": "#2ecc71", "no": "#e74c3c"},
            title="认购 vs 未认购占比",
        )
        fig.update_traces(textinfo="label+percent")
        st.plotly_chart(fig, width="stretch")

    with col2:
        fig = px.bar(
            sub_counts,
            x="subscribe",
            y="count",
            color="subscribe",
            color_discrete_map={"yes": "#2ecc71", "no": "#e74c3c"},
            title="认购数量对比",
            text="count",
        )
        st.plotly_chart(fig, width="stretch")

    yes_pct = sub_counts[sub_counts["subscribe"] == "yes"]["percentage"].values
    if len(yes_pct) > 0 and yes_pct[0] < 30:
        st.warning(
            f"⚠️ 类别不平衡提醒：认购（yes）仅占 {yes_pct[0]}%，"
            f"未认购（no）占 {100 - yes_pct[0]}%。"
            "模型训练时已使用 class_weight='balanced' 处理此问题。"
        )

    st.divider()

    # ── US-03: 数值特征分布 ──
    st.subheader("3. 数值特征分布探索")
    numeric_col = st.selectbox(
        "选择数值特征",
        options=NUMERIC_FEATURES,
        key="numeric_dist_select",
    )

    if numeric_col:
        col1, col2 = st.columns([2, 1])
        with col1:
            fig = px.histogram(
                df,
                x=numeric_col,
                color=TARGET,
                color_discrete_map={"yes": "#2ecc71", "no": "#e74c3c"},
                marginal="box",
                title=f"{numeric_col} 分布（按认购分组）",
                barmode="overlay",
                opacity=0.7,
            )
            st.plotly_chart(fig, width="stretch")

        with col2:
            stats = get_numeric_stats(df, numeric_col)
            stats_df = pd.DataFrame(
                {
                    "统计量": [
                        "均值",
                        "标准差",
                        "最小值",
                        "25%分位",
                        "中位数",
                        "75%分位",
                        "最大值",
                    ],
                    "值": [
                        stats["mean"],
                        stats["std"],
                        stats["min"],
                        stats["q25"],
                        stats["median"],
                        stats["q75"],
                        stats["max"],
                    ],
                }
            )
            st.dataframe(stats_df, width="stretch", hide_index=True)

    st.divider()

    # ── US-04: 类别特征分析 ──
    st.subheader("4. 类别特征分析")
    cat_col = st.selectbox(
        "选择类别特征",
        options=CATEGORICAL_FEATURES,
        key="cat_analysis_select",
    )

    if cat_col:
        cat_stats = get_categorical_stats(df, cat_col)

        col1, col2 = st.columns(2)
        with col1:
            fig = px.bar(
                cat_stats,
                x=cat_col,
                y="total",
                color=cat_col,
                title=f"{cat_col} — 各类别样本数量",
                text="total",
            )
            st.plotly_chart(fig, width="stretch")

        with col2:
            fig = px.bar(
                cat_stats,
                x=cat_col,
                y="subscribe_rate",
                color=cat_col,
                title=f"{cat_col} — 各类别认购率 (%)",
                text=cat_stats["subscribe_rate"].apply(lambda x: f"{x:.1f}%"),
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(yaxis_title="认购率 (%)")
            st.plotly_chart(fig, width="stretch")

    st.divider()

    # ── US-05: 相关性热力图 ──
    st.subheader("5. 相关性热力图")
    # 将目标编码为数值
    corr_df = df[NUMERIC_FEATURES].copy()
    corr_df["subscribe_encoded"] = (df[TARGET] == "yes").astype(int)

    corr_matrix = corr_df.corr()

    fig = go.Figure(
        data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns.tolist(),
            y=corr_matrix.columns.tolist(),
            colorscale="RdBu_r",
            zmid=0,
            text=np.round(corr_matrix.values, 3),
            texttemplate="%{text}",
            textfont={"size": 9},
            hoverongaps=False,
        )
    )
    fig.update_layout(
        title="数值特征相关性矩阵",
        height=650,
        xaxis_tickangle=-45,
    )
    st.plotly_chart(fig, width="stretch")


# ── 在线预测页面 ─────────────────────────────────────────


def render_prediction_page() -> None:
    """渲染在线预测 Tab 的全部内容。"""
    st.header("🎯 在线预测系统")

    # 检查模型是否存在
    model_path = Path(__file__).parent / "model" / "model.pkl"
    if not model_path.exists():
        st.warning(
            "⚠️ 模型文件 `model/model.pkl` 尚未生成。\n\n"
            "请先运行训练脚本生成模型：\n\n"
            "```bash\n"
            "python -m src.train\n"
            "```"
        )
        return

    # ── US-08: 单条预测表单 ──
    st.subheader("📝 客户特征输入")

    with st.form("prediction_form"):
        col1, col2, col3 = st.columns(3)

        features: dict = {}

        # 将特征分三列排列
        all_input_fields = list(CATEGORICAL_FEATURES) + NUMERIC_FEATURES
        cols = [col1, col2, col3]

        for i, field in enumerate(all_input_fields):
            target_col = cols[i % 3]

            if field in CATEGORICAL_FEATURES:
                options = CATEGORY_OPTIONS.get(field, [])
                display_name = field
                features[field] = target_col.selectbox(
                    f"**{display_name}**",
                    options=options,
                    key=f"pred_{field}",
                )
            else:
                ranges = NUMERIC_RANGES.get(field, {})
                display_name = field
                min_val = ranges.get("min", 0.0)
                max_val = ranges.get("max", 100.0)
                default_val = ranges.get("default", 0.0)

                if isinstance(min_val, float) or field in [
                    "emp_var_rate",
                    "cons_price_index",
                    "cons_conf_index",
                    "lending_rate3m",
                    "nr_employed",
                ]:
                    features[field] = target_col.number_input(
                        f"**{display_name}**",
                        min_value=float(min_val),
                        max_value=float(max_val),
                        value=float(default_val),
                        step=round((max_val - min_val) / 100, 2) if max_val != min_val else 0.1,
                        key=f"pred_{field}",
                    )
                else:
                    features[field] = target_col.number_input(
                        f"**{display_name}**",
                        min_value=int(min_val),
                        max_value=int(max_val),
                        value=int(default_val),
                        step=1,
                        key=f"pred_{field}",
                    )

        submitted = st.form_submit_button("🔮 预测", type="primary", width="stretch")

    if submitted:
        with st.spinner("正在预测..."):
            try:
                result = predict_single(features)
            except Exception as e:
                st.error(f"预测失败: {e}")
                return

        st.divider()
        st.subheader("📊 预测结果")

        col1, col2 = st.columns(2)
        with col1:
            if result["subscribe"] == "yes":
                st.success("✅ 预测结果：**会认购**")
            else:
                st.error("❌ 预测结果：**不会认购**")

        with col2:
            prob_pct = round(result["probability"] * 100, 1)
            st.metric("认购概率", f"{prob_pct}%")

        # 概率进度条
        st.progress(result["probability"], text=f"置信度: {prob_pct}%")

    st.divider()

    # ── US-09: 批量预测 ──
    st.subheader("📤 批量预测（上传 CSV）")
    st.markdown(
        "上传一个 CSV 文件，包含客户特征列（**不含** subscribe 标签），"
        "系统将批量预测并返回带预测结果的文件。"
    )

    uploaded_file = st.file_uploader(
        "选择 CSV 文件",
        type=["csv"],
        key="batch_upload",
    )

    if uploaded_file is not None:
        try:
            batch_df = pd.read_csv(uploaded_file)
            st.info(f"已加载 {len(batch_df)} 条记录，{len(batch_df.columns)} 列")

            # 校验列名
            missing = set(ALL_FEATURES) - set(batch_df.columns)
            if missing:
                st.error(f"❌ 缺少必需列: {sorted(missing)}")
            else:
                if st.button("🚀 执行批量预测", type="primary"):
                    with st.spinner(f"正在预测 {len(batch_df)} 条数据..."):
                        try:
                            result_df = predict_batch(batch_df)
                        except Exception as e:
                            st.error(f"批量预测失败: {e}")
                            return

                    st.success(f"✅ 预测完成！共 {len(result_df)} 条记录")

                    # 预览
                    st.subheader("结果预览（前 10 行）")
                    preview_cols = ALL_FEATURES + ["subscribe", "probability"]
                    available_cols = [c for c in preview_cols if c in result_df.columns]
                    st.dataframe(
                        result_df[available_cols].head(10),
                        width="stretch",
                    )

                    # 下载
                    csv_data = result_df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label="⬇️ 下载预测结果 CSV",
                        data=csv_data,
                        file_name="prediction_results.csv",
                        mime="text/csv",
                    )

                    # 预测分布
                    sub_counts = result_df["subscribe"].value_counts()
                    st.subheader("预测认购分布")
                    fig = px.pie(
                        values=sub_counts.values,
                        names=sub_counts.index,
                        color=sub_counts.index,
                        color_discrete_map={"yes": "#2ecc71", "no": "#e74c3c"},
                    )
                    st.plotly_chart(fig, width="stretch")

        except Exception as e:
            st.error(f"文件读取失败: {e}")


# ── 主入口 ────────────────────────────────────────────────


def main() -> None:
    """Streamlit 应用主入口。"""

    # 加载数据
    df_train = get_train_data()

    # 侧边栏筛选
    filters = build_sidebar_filters(df_train)

    # 页面标签
    tab1, tab2 = st.tabs(["📊 数据分析", "🎯 在线预测"])

    with tab1:
        filtered_df = apply_filters(df_train, filters)
        st.caption(f"当前筛选条件共 **{len(filtered_df):,}** 条数据 （总计 {len(df_train):,} 条）")
        render_analysis_page(filtered_df)

    with tab2:
        render_prediction_page()


if __name__ == "__main__":
    main()
