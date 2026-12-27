
import streamlit as st
import pandas as pd
import plotly.express as px
import os
from dotenv import load_dotenv
from google import genai
load_dotenv()

# 页面设置
st.set_page_config(
    page_title="AI Influencer Analytics",
    page_icon="📊",
    layout="wide"
)

# 统一页面样式
st.markdown("""
<style>
/* 页面整体背景 */
.stApp {
    background-color: #F5F7FB;
}

/* 主内容区域 */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* 页面标题 */
h1, h2, h3 {
    color: #183B72;
    font-weight: 700;
}

/* 卡片样式 */
div[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #E5EAF2 !important;
    padding: 20px !important;
    border-radius: 14px !important;
    box-shadow: 0 3px 10px rgba(20, 50, 90, 0.06) !important;
}

/* 按钮样式 */
.stButton > button {
    background-color: #2457A7;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

/* 输入框 */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    border-radius: 8px;
}

/* 数据表格 */
div[data-testid="stDataFrame"] {
    border-radius: 10px;
}

/* 分隔线 */
hr {
    border-color: #E5EAF2;
}
</style>
""", unsafe_allow_html=True)
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = None

if not api_key:
    st.error("Gemini API Key not found. Please check your environment variables or Streamlit Secrets.")
else:
    client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"



# 模拟达人数据（仅用于 Demo 测试）
data = {
    "Creator": [
        "Creator A", "Creator B", "Creator C", "Creator D",
        "Creator E", "Creator F", "Creator G", "Creator H"
    ],
    "Platform": [
        "TikTok", "Instagram", "YouTube", "TikTok",
        "Instagram", "YouTube", "TikTok", "Instagram"
    ],
    "Category": [
        "Beauty", "Lifestyle", "Tech", "Fashion",
        "Beauty", "Gaming", "Lifestyle", "Fashion"
    ],
    "Followers": [
        120000, 85000, 250000, 56000,
        180000, 320000, 95000, 150000
    ],
    "Likes": [
        8500, 5200, 12000, 4800,
        11000, 15000, 7200, 9000
    ],
    "Comments": [
        420, 310, 850, 260,
        650, 1200, 480, 530
    ],
    "Impressions": [
        180000, 120000, 350000, 90000,
        260000, 480000, 140000, 210000
    ],
    "Cost": [
        3000, 2200, 6000, 1800,
        4200, 7500, 2500, 3600
    ]
}

df = pd.DataFrame(data)

# 粉丝规模评分函数
def calculate_scale_score(followers):

    if followers < 10000:
        return 20

    elif followers < 50000:
        return 40

    elif followers < 100000:
        return 60

    elif followers < 500000:
        return 80

    else:
        return 100
# 互动表现评分函数
def calculate_engagement_score(engagement_rate):

    if engagement_rate < 1:
        return 20

    elif engagement_rate < 2:
        return 40

    elif engagement_rate < 4:
        return 60

    elif engagement_rate < 6:
        return 80

    else:
        return 100

# 成本效率评分函数
def calculate_cost_score(cpm):

    if cpm <= 10:
        return 100

    elif cpm <= 20:
        return 80

    elif cpm <= 40:
        return 60

    elif cpm <= 60:
        return 40

    else:
        return 20

from itertools import combinations


def calculate_creator_combinations(creator_data, budget, objective):

    results = []

    affordable_creators = creator_data[
        creator_data["Cost"] <= budget
    ]

    for creator_a, creator_b in combinations(
        affordable_creators.to_dict("records"), 2
    ):

        total_cost = creator_a["Cost"] + creator_b["Cost"]

        if total_cost <= budget:

            total_impressions = (
                creator_a["Impressions"] +
                creator_b["Impressions"]
            )
            
            total_likes = (
                creator_a["Likes"] +
                creator_b["Likes"]
            )

            total_comments = (
                creator_a["Comments"] +
                creator_b["Comments"]
            )

            combined_engagement_rate = (
                (total_likes + total_comments)
                / (
                    creator_a["Followers"] +
                    creator_b["Followers"]
                ) * 100
            )

            combined_cpm = (
                total_cost / total_impressions * 1000
            )

            results.append({
                "Creators": (
                    creator_a["Creator"] +
                    " + " +
                    creator_b["Creator"]
                ),
                "Total Cost": total_cost,
                "Combined Impressions": total_impressions,
                "Combined Likes": total_likes,
                "Combined Comments": total_comments,
                "Combined Engagement Rate": round(
                    combined_engagement_rate, 2
                ),
                "Combined CPM": round(combined_cpm, 2)
            })

    result_df = pd.DataFrame(results)

    if result_df.empty:
        return result_df

    if objective == "Brand Awareness":
        result_df = result_df.sort_values(
            by="Combined Impressions",
            ascending=False
        )

    elif objective == "Engagement":
        result_df = result_df.sort_values(
            by="Combined Engagement Rate",
            ascending=False
        )

    elif objective == "Cost Efficiency":
        result_df = result_df.sort_values(
            by="Combined CPM",
            ascending=True
        )

    return result_df
# 综合评分等级判断函数
def calculate_score_level(score):

    if score >= 90:
        return "Excellent"

    elif score >= 80:
        return "Good"

    elif score >= 70:
        return "Average"

    elif score >= 60:
        return "Below Average"

    else:
        return "Poor"
# 生成达人推荐理由
# 生成详细达人推荐理由
def generate_recommendation_reason(row):

    score_names = {
        "Scale Score": "audience scale",
        "Engagement Score": "engagement performance",
        "Content Quality Score": "content quality",
        "Cost Score": "cost efficiency",
        "Audience Fit Score": "audience fit"
    }

    strengths = []
    weaknesses = []

    for column, name in score_names.items():

        score = row[column]

        if pd.isna(score):
            continue

        if score >= 80:
            strengths.append(f"{name} ({score:.0f}/100)")

        elif score < 60:
            weaknesses.append(f"{name} ({score:.0f}/100)")

    if strengths:
        reason = (
            f"{row['Creator']} demonstrates strong performance in "
            + ", ".join(strengths)
            + "."
        )
    else:
        reason = (
            f"{row['Creator']} has no outstanding scoring dimension yet."
        )

    if weaknesses:
        reason += (
            " Areas for improvement include "
            + ", ".join(weaknesses)
            + "."
        )

    return reason
    # 生成达人风险提示
def generate_risk_alert(row):

    risks = []

    if row["Scale Score"] < 60:
        risks.append("Limited audience reach")

    if row["Engagement Score"] < 60:
        risks.append("Low engagement performance")

    if row["Content Quality Score"] < 60:
        risks.append("Content quality needs review")

    if row["Cost Score"] < 60:
        risks.append("High cost per impression")

    if row["Audience Fit Score"] < 60:
        risks.append("Poor audience fit")

    if risks:
        return "; ".join(risks)

    else:
        return "No significant risks identified"



# 计算互动率
df["Engagement Rate"] = (
    (df["Likes"] + df["Comments"]) / df["Followers"] * 100
)

# 计算 CPM
df["CPM"] = df["Cost"] / df["Impressions"] * 1000

# 侧边栏
st.sidebar.title("Navigation")

st.sidebar.title("InfluenceAI")
st.sidebar.caption("Creator Marketing Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Dashboard",
        "Creator Database",
        "AI Creator Scoring",
        "AI Marketing Copilot"
    ]
)

# Dashboard 页面
if page == "Dashboard":
    st.title("InfluenceAI")
    st.caption("Creator Intelligence & Campaign Optimization")
    st.subheader("Marketing Performance Dashboard")
    st.caption("Demo dataset — all creator data is simulated.")
    dashboard_df = st.session_state.get("creator_data", df).copy()
    # 平台筛选
    st.subheader("Platform Filter")

    selected_platform = st.selectbox(
        "Select a platform",
        ["All Platforms"] + sorted(
            dashboard_df["Platform"].dropna().unique().tolist()
        )
    )

    if selected_platform == "All Platforms":
        filtered_df = dashboard_df.copy()
    else:
        filtered_df = dashboard_df[
            dashboard_df["Platform"] == selected_platform
        ]
    
    if "creator_data" in st.session_state:
        st.info("Data Source: Uploaded CSV")
    else:
        st.info("Data Source: Demo Dataset")
    # 营销目标选择
    st.subheader("Campaign Objective")

    campaign_objective = st.selectbox(
        "What is your primary marketing objective?",
        [
            "Brand Awareness",
            "Engagement",
            "Cost Efficiency"
        ]
    )
    
    if campaign_objective == "Brand Awareness":
        st.info("Focus: Reach and impressions. Prioritize creators with strong audience reach.")

    elif campaign_objective == "Engagement":
        st.info("Focus: Audience interaction. Prioritize creators with high engagement rates.")

    else:
        st.info("Focus: Cost efficiency. Prioritize creators with lower CPM.")
    # 根据营销目标调整达人排序
    objective_df = filtered_df.copy()

    if campaign_objective == "Brand Awareness":
        objective_df = objective_df.sort_values(
            by="Impressions",
            ascending=False
        )

    elif campaign_objective == "Engagement":
        objective_df = objective_df.sort_values(
            by="Engagement Rate",
            ascending=False
        )

    else:
        objective_df = objective_df.sort_values(
            by="CPM",
            ascending=True
        )
    # Top 3 推荐达人
    st.subheader("Top 3 Recommended Creators")

    top_3_creators = objective_df.head(3)
    top_3_creators = top_3_creators.reset_index(drop=True)
    top_3_creators.insert(
        0,
        "Rank",
        ["Rank 1", "Rank 2", "Rank 3"][:len(top_3_creators)]
    )

    st.dataframe(
        top_3_creators[
            ["Rank", "Creator", "Platform", "Impressions",
            "Engagement Rate", "CPM"]
        ],
        use_container_width=True,
        hide_index=True
    )
    # Budget and Creator Combination Analysis
    st.divider()
    st.subheader("AI Creator Combination Analysis")

    dashboard_budget = st.number_input(
        "Campaign Budget ($)",
        min_value=0.0,
        value=5000.0,
        step=500.0
    )

    # Find the best affordable single creator
    affordable_single = filtered_df[
        filtered_df["Cost"] <= dashboard_budget
    ].copy()

    if not affordable_single.empty:

        if campaign_objective == "Brand Awareness":
            best_single = affordable_single.sort_values(
                by="Impressions",
                ascending=False
            ).iloc[0]

        elif campaign_objective == "Engagement":
            best_single = affordable_single.sort_values(
                by="Engagement Rate",
                ascending=False
            ).iloc[0]

        else:
            best_single = affordable_single.sort_values(
                by="CPM",
                ascending=True
            ).iloc[0]

        st.write("**Best Single-Creator Option**")

        st.metric(
            "Recommended Creator",
            best_single["Creator"]
        )

        st.write(
            f"Impressions: {best_single['Impressions']:,.0f}"
        )

        st.write(
            f"Cost: ${best_single['Cost']:,.0f}"
        )

        st.write(
            f"CPM: ${best_single['CPM']:.2f}"
        )

    else:
        st.warning("No single creator fits this budget.")

    # Calculate feasible creator combinations
    combination_df = calculate_creator_combinations(
        filtered_df,
        dashboard_budget,
        campaign_objective
    )

    if not combination_df.empty:



        best_combination = combination_df.iloc[0]
        st.subheader("Campaign Recommendation Summary")

        st.write("**Recommended Creator Combination**")
        st.success(
            best_combination["Creators"]
        )
        st.write("**Best Two-Creator Combination**")

        st.metric(
            "Recommended Combination",
            best_combination["Creators"]
        )

        st.write(
            f"Combined Impressions: "
            f"{best_combination['Combined Impressions']:,.0f}"
        )

        st.write(
            f"Total Cost: ${best_combination['Total Cost']:,.0f}"
        )

        st.write(
            f"Combined Engagement Rate: "
            f"{best_combination['Combined Engagement Rate']:.2f}%"
        )

        st.write(
            f"Combined CPM: ${best_combination['Combined CPM']:.2f}"
        )
        budget_usage = (
            best_combination["Total Cost"] / dashboard_budget * 100
            if dashboard_budget > 0 else 0
        )

        st.metric(
            "Budget Utilization",
            f"{budget_usage:.1f}%"
        )
        remaining_budget = (
            dashboard_budget - best_combination["Total Cost"]
        )

        st.metric(
            "Remaining Budget",
            f"${remaining_budget:,.0f}"
        )
        st.progress(min(budget_usage / 100, 1.0))
        st.write("**Why This Combination?**")

        if campaign_objective == "Brand Awareness":
            recommendation_reason = (
                f"This combination delivers "
                f"{best_combination['Combined Impressions']:,.0f} total impressions, "
                f"making it suitable for maximizing brand exposure."
            )

        elif campaign_objective == "Engagement":
            recommendation_reason = (
                f"This combination achieves a combined engagement rate of "
                f"{best_combination['Combined Engagement Rate']:.2f}%, "
                f"making it suitable for an engagement-focused campaign."
            )

        else:
            single_cpm = best_single["CPM"]
            combination_cpm = best_combination["Combined CPM"]

            if single_cpm < combination_cpm:
                recommendation_reason = (
                    f"{best_single['Creator']} is more cost-efficient "
                    f"with a CPM of ${single_cpm:.2f}, compared with "
                    f"${combination_cpm:.2f} for the two-creator combination. "
                    f"The single-creator strategy is recommended for lower cost per impression."
                )

            elif combination_cpm < single_cpm:
                recommendation_reason = (
                    f"The two-creator combination is more cost-efficient "
                    f"with a CPM of ${combination_cpm:.2f}, compared with "
                    f"${single_cpm:.2f} for the single-creator option."
                )

            else:
                recommendation_reason = (
                    f"Both strategies have the same CPM of ${single_cpm:.2f}."
                )

        st.info(recommendation_reason)
        comparison_df = pd.DataFrame({
            "Strategy": ["Best Single Creator", "Best Creator Combination"],
            "CPM": [
                best_single["CPM"] if not affordable_single.empty else 0,
                best_combination["Combined CPM"]
            ]
        })

        st.subheader("CPM Comparison")

        cpm_fig = px.bar(
            comparison_df,
            x="Strategy",
            y="CPM",
            color="Strategy",
            title="Single Creator vs. Creator Combination",
            labels={"CPM": "Cost per 1,000 Impressions ($)"},
            color_discrete_sequence=["#2457A7", "#35A58B"]
        )
        cpm_fig.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            font=dict(
                family="Arial",
                color="#183B72",
                size=13
            ),
            title_font=dict(
                size=18,
                color="#183B72"
            ),
            xaxis=dict(
                showgrid=False
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="#E5EAF2"
            ),
            margin=dict(l=20, r=20, t=60, b=20)
        )
        st.plotly_chart(cpm_fig, use_container_width=True)
        st.info(
            f"The recommended combination ({best_combination['Creators']}) "
            f"delivers {best_combination['Combined Impressions']:,.0f} impressions "
            f"within the ${dashboard_budget:,.0f} budget, using "
            f"{budget_usage:.1f}% of the available budget."
        )

        st.write("**All Feasible Combinations**")

        st.subheader("Creator Combination Performance")
        st.dataframe(
            combination_df,
            use_container_width=True,
            hide_index=True
        )
        st.caption(
            "Combination metrics include total impressions, "
            "likes, comments, engagement rate, and combined CPM."
        )

    else:
        st.warning("No feasible two-creator combinations.")

        st.subheader("Campaign Recommendation Summary")

        if not affordable_single.empty:
            st.write("**Recommended Single-Creator Option**")

            single_cost = best_single["Cost"]
            remaining_budget = dashboard_budget - single_cost

            budget_usage = (
                single_cost / dashboard_budget * 100
                if dashboard_budget > 0 else 0
            )

            st.metric(
                "Recommended Creator",
                best_single["Creator"]
            )

            st.metric(
                "Total Cost",
                f"${single_cost:,.0f}"
            )

            st.metric(
                "Remaining Budget",
                f"${remaining_budget:,.0f}"
            )

            st.metric(
                "Budget Utilization",
                f"{budget_usage:.1f}%"
            )

            st.progress(min(budget_usage / 100, 1.0))

        else:
            st.warning(
                "No affordable single creators or two-creator combinations."
            )

        st.write("**All Feasible Combinations**")

        st.info("No feasible two-creator combinations found.")

        st.dataframe(
            combination_df,
            use_container_width=True,
            hide_index=True
        )

    st.title("InfluenceAI")
    st.caption("Creator Intelligence & Campaign Optimization")
    st.subheader("Marketing Performance Dashboard")

    st.caption("Demo dataset — all creator data is simulated.")

    # 核心指标
    total_creators = len(filtered_df)
    avg_engagement = filtered_df["Engagement Rate"].mean()
    total_impressions = filtered_df["Impressions"].sum()
    total_cost = filtered_df["Cost"].sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Creators", total_creators)
    col2.metric("Avg. Engagement Rate", f"{avg_engagement:.2f}%")
    col3.metric("Total Impressions", f"{total_impressions:,}")
    col4.metric("Total Campaign Cost", f"${total_cost:,.0f}")

    st.divider()

    # 达人曝光量图表
    st.subheader("Creator Impressions")

    fig = px.bar(
        objective_df,
        x="Creator",
        y="Impressions",
        color="Platform",
        title="Impressions by Creator",
        labels={
            "Impressions": "Impressions",
            "Creator": "Influencer"
        },
        color_discrete_sequence=[
            "#2457A7",
            "#648BD0",
            "#8FB3E8"
        ]
    )
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(
            family="Arial",
            color="#183B72",
            size=13
        ),
        title_font=dict(
            size=18,
            color="#183B72"
        ),
        xaxis=dict(
            showgrid=False
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E5EAF2"
        ),
        margin=dict(l=20, r=20, t=60, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)

    # 平台数据对比
    st.subheader("Platform Performance")

    platform_data = filtered_df.groupby("Platform")[
        ["Impressions", "Cost", "Engagement Rate"]
    ].mean().reset_index()

    st.dataframe(
        platform_data,
        use_container_width=True,
        hide_index=True
    )
    
    # 平台平均互动率对比
    st.subheader("Average Engagement Rate by Platform")

    engagement_fig = px.bar(
        platform_data,
        x="Platform",
        y="Engagement Rate",
        color="Platform",
        title="Average Engagement Rate by Platform",
        labels={
            "Engagement Rate": "Engagement Rate (%)",
            "Platform": "Social Media Platform"
        },
        color_discrete_sequence=[
            "#2457A7",
            "#648BD0",
            "#8FB3E8"
        ]
    )
    engagement_fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(
            family="Arial",
            color="#183B72",
            size=13
        ),
        title_font=dict(
            size=18,
            color="#183B72"
        ),
        xaxis=dict(
            showgrid=False
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E5EAF2"
        ),
        margin=dict(l=20, r=20, t=60, b=20)
    )
    st.plotly_chart(
        engagement_fig,
        use_container_width=True
    )
    # CPM 成本效率分析
    st.subheader("CPM Analysis by Platform")

    cpm_data = filtered_df.groupby("Platform")[
        ["Cost", "Impressions"]
    ].sum().reset_index()

    cpm_data["CPM"] = (
        cpm_data["Cost"]
        / cpm_data["Impressions"].replace(0, float("nan"))
        * 1000
    )

    cpm_fig = px.bar(
        cpm_data,
        x="Platform",
        y="CPM",
        color="Platform",
        title="CPM by Platform",
        labels={
            "CPM": "Cost per 1,000 Impressions ($)",
            "Platform": "Social Media Platform"
        },
        color_discrete_sequence=[
            "#2457A7",
            "#648BD0",
            "#8FB3E8"
        ]
    )
    cpm_fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(
            family="Arial",
            color="#183B72",
            size=13
        ),
        title_font=dict(
            size=18,
            color="#183B72"
        ),
        xaxis=dict(
            showgrid=False
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E5EAF2"
        ),
        margin=dict(l=20, r=20, t=60, b=20)
    )
    st.plotly_chart(
        cpm_fig,
        use_container_width=True
    )

# 其他页面暂时保留基础框架

elif page == "Creator Database":
    st.title("👥 Creator Database")

    # 上传达人数据
    st.subheader("Upload Creator Data")

    uploaded_file = st.file_uploader(
        "Upload your creator database (CSV)",
        type=["csv"]
    )

    if uploaded_file is not None:
        uploaded_df = pd.read_csv(
            uploaded_file,
            encoding="utf-8-sig"
        )

        required_columns = [
            "Creator",
            "Platform",
            "Category",
            "Followers",
            "Likes",
            "Comments",
            "Impressions",
            "Cost"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in uploaded_df.columns
        ]

        if missing_columns:
            st.error(
                f"Missing columns: {missing_columns}"
            )
            creator_df = df.copy()
        else:
            creator_df = uploaded_df[required_columns].copy()

            numeric_columns = [
                "Followers", "Likes", "Comments",
                "Impressions", "Cost"
            ]

            for col in numeric_columns:
                creator_df[col] = pd.to_numeric(
                    creator_df[col],
                    errors="coerce"
                )

            creator_df = creator_df.dropna(
                subset=numeric_columns
            )

            creator_df["Engagement Rate"] = (
                (creator_df["Likes"] + creator_df["Comments"])
                / creator_df["Followers"].replace(0, float("nan"))
                * 100
            )

            creator_df["CPM"] = (
                creator_df["Cost"]
                / creator_df["Impressions"].replace(0, float("nan"))
                * 1000
            )

            st.success(
                f"Successfully loaded {len(creator_df)} creators!"
            )
            st.session_state["creator_data"] = creator_df.copy()
    else:
        creator_df = df.copy()
        st.session_state["creator_data"] = creator_df.copy()

    st.write("Explore and manage influencer profiles.")

    st.caption("Marketing performance insights based on the currently loaded creator dataset.")

    # 搜索达人
    search_name = st.text_input(
        "Search creator by name",
        placeholder="Enter creator name..."
    )

    selected_db_platform = st.selectbox(
        "Filter by platform",
        ["All Platforms"] + sorted(
            creator_df["Platform"].dropna().unique().tolist()
        )
    )



    # 根据条件筛选数据
    filtered_df = creator_df.copy()

    if search_name:
        filtered_df = filtered_df[
            filtered_df["Creator"].str.contains(
                search_name,
                case=False,
                na=False
            )
        ]

    if selected_db_platform != "All Platforms":
        filtered_df = filtered_df[
            filtered_df["Platform"] == selected_db_platform
    ]

    # 展示结果
    st.subheader(f"Creator Profiles ({len(filtered_df)})")

    display_columns = [
        "Creator",
        "Platform",
        "Category",
        "Followers",
        "Likes",
        "Comments",
        "Impressions",
        "Cost",
        "Engagement Rate",
        "CPM"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True,
        height="auto"
    )


elif page == "AI Creator Scoring":
    st.title("AI Creator Scoring")

    st.write("Evaluate creators based on multiple performance dimensions.")
    # 选择品牌投放目标
    st.subheader("Campaign Objective")

    campaign_objective = st.selectbox(
        "Select your campaign objective",
        [
            "Brand Awareness",
            "Engagement",
            "Cost Efficiency"
        ]
    )
    # 根据投放目标动态调整评分权重
    if campaign_objective == "Brand Awareness":
        weights = {
            "Scale Score": 0.30,
            "Engagement Score": 0.25,
            "Content Quality Score": 0.15,
            "Cost Score": 0.10,
            "Audience Fit Score": 0.20
        }

    elif campaign_objective == "Engagement":
        weights = {
            "Scale Score": 0.10,
            "Engagement Score": 0.35,
            "Content Quality Score": 0.25,
            "Cost Score": 0.10,
            "Audience Fit Score": 0.20
        }

    else:
        weights = {
            "Scale Score": 0.10,
            "Engagement Score": 0.15,
            "Content Quality Score": 0.15,
            "Cost Score": 0.35,
            "Audience Fit Score": 0.25
        }
    # 展示当前评分权重
    st.subheader("Scoring Weights")

    weight_df = pd.DataFrame({
        "Scoring Dimension": list(weights.keys()),
        "Weight": [f"{weight * 100:.0f}%" for weight in weights.values()]
    })

    st.dataframe(
        weight_df,
        use_container_width=True,
        hide_index=True
    )

    # 读取达人数据库
    creator_df = st.session_state.get("creator_data", df).copy()


    # 计算粉丝规模得分
    creator_df["Scale Score"] = creator_df["Followers"].apply(
        calculate_scale_score
    )

    # 计算互动表现得分
    creator_df["Engagement Score"] = creator_df["Engagement Rate"].apply(
        calculate_engagement_score
    )

    # 计算成本效率得分
    creator_df["Cost Score"] = creator_df["CPM"].apply(
        calculate_cost_score
    )
    # 内容质量评分（初始为空，等待评估）
    creator_df["Content Quality Score"] = None
    # 受众匹配度评分（初始为空，等待评估）
    creator_df["Audience Fit Score"] = None



    # 展示评分结果
    st.subheader("Creator Scoring Results")


    scoring_display_df = creator_df.copy().reset_index(drop=True)
    scoring_display_df.index = scoring_display_df.index + 1
    scoring_display_df.index.name = "Rank"
    edited_df = st.data_editor(
        scoring_display_df[[
            "Creator",
            "Platform",
            "Followers",
            "Scale Score",
            "Engagement Rate",
            "Engagement Score",
            "CPM",
            "Cost Score",
            "Content Quality Score",
            "Audience Fit Score"
        ]],
        column_config={
            "Content Quality Score": st.column_config.NumberColumn(
                "Content Quality Score",
                min_value=0,
                max_value=100,
                step=1,
                help="Manually evaluate the creator's content quality."
            ),
            "Audience Fit Score": st.column_config.NumberColumn(
                "Audience Fit Score",
                min_value=0,
                max_value=100,
                step=1,
                help="Evaluate how well the creator's audience matches the brand's target audience."
            )
        },
        disabled=[
            "Creator",
            "Platform",
            "Followers",
            "Scale Score",
            "Engagement Rate",
            "Engagement Score",
            "CPM",
            "Cost Score"
        ],
        use_container_width=True
    )

    # 五维加权综合评分
    score_columns = [
        "Scale Score",
        "Engagement Score",
        "Content Quality Score",
        "Cost Score",
        "Audience Fit Score"
    ]

    # 根据投放目标计算动态综合评分
    edited_df["Overall Score"] = edited_df[score_columns].apply(
        lambda row: sum(
            row[column] * weights[column]
            for column in score_columns
        ) if row.notna().all() else None,
        axis=1
    )
    # 根据综合评分判断等级
    edited_df["Score Level"] = edited_df["Overall Score"].apply(
        lambda score: calculate_score_level(score)
        if pd.notna(score) else None
    )
    # 按综合评分从高到低排序
    edited_df = edited_df.sort_values(
        by="Overall Score",
        ascending=False,
        na_position="last"
    )
    # 保存达人评分结果，供 AI Marketing Copilot 使用
    st.session_state["scored_creator_data"] = edited_df.copy()
    # 推荐综合评分最高的三位达人
    st.subheader("Top Recommended Creators")

    top_creators = edited_df.dropna(
        subset=["Overall Score"]
    ).head(3).copy()

    # 生成推荐理由
    top_creators["Recommendation Reason"] = top_creators.apply(
        generate_recommendation_reason,
        axis=1
    )
    # 生成风险提示
    top_creators["Risk Alert"] = top_creators.apply(
        generate_risk_alert,
        axis=1
    )

    # 展示推荐达人卡片
    for _, creator in top_creators.iterrows():

        st.markdown(f"### {creator['Creator']}")

        col1, col2 = st.columns(2)

        col1.metric("Overall Score", f"{creator['Overall Score']:.1f}")
        col2.metric("Score Level", creator["Score Level"])

        st.write("**Recommendation Reason:**")
        st.write(creator["Recommendation Reason"])

        st.write("**Risk Alert:**")
        st.write(creator["Risk Alert"])

        st.divider()



    # 展示全部达人的综合评分
    st.subheader("Overall Creator Score")

    score_display_df = edited_df[
        ["Creator", "Overall Score", "Score Level"]
    ].reset_index(drop=True)

    score_display_df.index = score_display_df.index + 1
    score_display_df.index.name = "Rank"

    st.dataframe(
        score_display_df,
        use_container_width=True,
        hide_index=False
    )


    # 判断五个评分维度是否全部完成
    score_columns = [
        "Scale Score",
        "Engagement Score",
        "Content Quality Score",
        "Cost Score",
        "Audience Fit Score"
    ]





     


elif page == "AI Marketing Copilot":

    st.title("AI Marketing Copilot")
    st.subheader("Your AI-powered marketing assistant")

    st.write(
        "Describe your campaign requirements, "
        "and get data-driven creator recommendations."
    )

    st.divider()

    # Campaign Information
    st.subheader("Campaign Information")

    st.caption("Set up your campaign details to generate AI-powered recommendations.")
    
    brand_name = st.text_input(
        "Brand Name",
        placeholder="e.g. Nike"
    )

    campaign_objective = st.selectbox(
        "Campaign Objective",
        [
            "Brand Awareness",
            "Engagement",
            "Cost Efficiency"
        ]
    )

    target_audience = st.text_input(
        "Target Audience",
        placeholder="e.g. Female, 18-30, interested in beauty"
    )

    campaign_budget = st.number_input(
        "Campaign Budget ($)",
        min_value=0,
        value=5000,
        step=500
    )

    campaign_description = st.text_area(
        "Campaign Description",
        placeholder="Describe your product and campaign requirements..."
    )
    st.divider()

    generate_button = st.button(
        "Generate Marketing Strategy",
        type="primary",
        use_container_width=True
    )
    if generate_button:

        if not brand_name.strip():
            st.warning("Please enter a brand name.")

        elif not target_audience.strip():
            st.warning("Please enter your target audience.")

        elif not campaign_description.strip():
            st.warning("Please describe your campaign.")

        elif campaign_budget <= 0:
            st.warning("Please enter a valid campaign budget.")

        else:
            scored_creator_data = st.session_state.get(
                "scored_creator_data"
            )

            creator_data = st.session_state.get(
                "creator_data", df
            ).copy()

            available_columns = [
                 col for col in [
                    "Creator", "Platform", "Category",
                    "Followers", "Likes", "Comments",
                    "Impressions", "Cost",
                    "Engagement Rate", "CPM"
                ]
                if col in creator_data.columns
            ]

            creator_database_text = creator_data[
                available_columns
            ].to_string(index=False)

            if scored_creator_data is not None:
                score_columns = [
                    "Scale Score",
                    "Engagement Score",
                    "Content Quality Score",
                    "Cost Score",
                    "Audience Fit Score",
                    "Overall Score",
                    "Score Level"
                ]

                available_score_columns = [
                    col for col in score_columns
                    if col in scored_creator_data.columns
                ]

                score_data = scored_creator_data[
                    ["Creator"] + available_score_columns
                ].copy()

                creator_data = creator_data.merge(
                    score_data,
                    on="Creator",
                    how="left"
                )

                creator_database_text = creator_data.to_string(
                    index=False
                )
            # Calculate all feasible two-creator combinations
            combination_df = calculate_creator_combinations(
                creator_data,
                campaign_budget,
                campaign_objective
            )

            if not combination_df.empty:
                combination_text = combination_df.to_string(
                    index=False
                )
            else:
                combination_text = "No feasible two-creator combinations."
            prompt = f"""
You are a professional influencer marketing strategist.

Please create a practical influencer marketing strategy
based on the following campaign information.

Campaign Information:
Brand Name: {brand_name}
Campaign Objective: {campaign_objective}
Target Audience: {target_audience}
Campaign Budget: ${campaign_budget}
Campaign Description: {campaign_description}

Creator Database:
{creator_database_text}

Feasible Two-Creator Combinations:
{combination_text}


IMPORTANT RULES:

DATABASE ACCURACY

1. Only recommend creators listed in the database. Never invent creator names, performance metrics, costs, or scoring results.

2. Use actual database values for followers, impressions, likes, comments, engagement rates, CPM, and creator costs.

3. Clearly distinguish database facts from professional suggestions. Do not present suggestions as verified database facts.

4. Do not assume audience age, interests, demographics, or audience fit unless supported by available data.

5. Treat impressions and engagement metrics as historical database figures, not guaranteed future campaign results.

6. Verify all quoted metrics, creator costs, scoring values, and budget calculations against the provided datasets.

7. If information is unavailable, explicitly state the limitation instead of inventing or estimating it.

OBJECTIVE-BASED CREATOR SELECTION

8. Match all creator selection and ranking decisions to the campaign objective:

   - Brand Awareness: Prioritize impressions. Use CPM as a secondary cost-efficiency consideration.
   - Engagement: Prioritize engagement rate.
   - Cost Efficiency: Prioritize lower CPM.

9. Apply the same objective-specific priorities when evaluating both individual creators and two-creator combinations.

10. For each objective, compare all individually affordable creators and all feasible two-creator combinations before making the final recommendation.

11. Do not use impressions as the primary selection criterion for Engagement campaigns or CPM as the primary selection criterion for Brand Awareness campaigns.

12. Compare the strongest affordable single-creator option with the strongest feasible two-creator combination. Explain the trade-offs without assuming that a combination is automatically better than a single creator.

13. If no feasible two-creator combination exists, recommend the best affordable single creator according to the campaign objective.

TWO-CREATOR COMBINATION ANALYSIS

14. Use the Python-generated feasible combination dataset as the authoritative source for all combination metrics.

15. Never independently recalculate, modify, or invent combination costs, impressions, engagement rates, or CPM values.

16. Evaluate every combination provided in the feasible combination dataset.

17. Use the following objective-specific ranking criteria:

   - Brand Awareness: Rank combinations by Combined Impressions in descending order. Compare Combined CPM as a secondary consideration.
   - Engagement: Rank combinations by Combined Engagement Rate in descending order. Use Combined CPM and impressions as supporting metrics.
   - Cost Efficiency: Rank combinations by Combined CPM in ascending order. Use impressions as a supporting metric.

18. FINAL CROSS-OPTION SELECTION:

After identifying the best affordable single creator
and the best feasible two-creator combination,
compare both options using the primary metric of
the campaign objective.

For Cost Efficiency:
- Select the option with the lowest CPM as the
  primary campaign recommendation, regardless
  of whether it is a single creator or a combination.
- If the best single creator has a lower CPM than
  every feasible combination, select that single
  creator as the primary plan.
- Present the best two-creator combination as
  an alternative option.
- Never prioritize higher impressions over a
  lower CPM in the final Cost Efficiency decision.
19. Distinguish the highest-impression combination from the highest-engagement combination and the lowest-CPM combination. They may be different options.

SCORING EVALUATION

20. Use the provided creator scoring results as supporting evidence. Consider all five dimensions: Scale Score, Engagement Score, Content Quality Score, Cost Score, and Audience Fit Score.

21. Use Overall Score and Score Level to explain creator quality, but never rely on Overall Score alone. Give greater importance to dimensions relevant to the campaign objective.

22. Copy all scoring values exactly from the scoring dataset. Never invent, estimate, or claim a score of 100 unless the database explicitly shows 100.

23. If scoring information is unavailable, evaluate creators using available database metrics without inventing scores.

RECOMMENDATION AND BUDGET CONSISTENCY

24. Clearly separate the Primary Campaign Plan from Alternative Options.

25. The primary recommendation table must contain only the creators selected for the primary campaign plan. Every recommended creator must have a corresponding detailed explanation.

26. The primary recommendation, detailed explanations, budget allocation, total cost, and performance metrics must all refer to exactly the same selected creators.

27. Verify that the total cost of the primary plan does not exceed the campaign budget. Calculate the remaining budget accurately.

28. Show any unallocated budget as a contingency reserve only when appropriate. Never claim that paid amplification or other spending guarantees a specific number of impressions or campaign results.

29. Never mix alternative creators into the primary budget allocation. Present alternative plans in a separate section labeled "Alternative Options".

30. Explain why the primary plan is preferred over alternatives, including relevant trade-offs in impressions, engagement, CPM, and total cost.

31. Do not claim cross-platform diversification unless the selected creators actually operate on different platforms. If they use the same platform, describe diversification across creators on the same platform.

FINAL OUTPUT AND VALIDATION

32. Before generating the final response, verify that:
   - All recommended creators exist in the database.
   - All performance and scoring metrics match the source data.
   - The selected creators match the campaign objective.
   - All combination metrics come from the Python-generated dataset.
   - The primary recommendation and budget allocation are consistent.
   - The total cost is within budget.
   - No contradictory recommendations or unsupported claims remain.

   Use clear, concise Markdown. Format monetary values consistently, such as $3,000 and $4,200. Do not use LaTeX, mathematical delimiters, or unsupported mathematical symbols. Output only the final verified strategy.
33. FINAL OUTPUT DATA VALIDATION:

Before generating the final response, verify every
creator name, cost, CPM, impression value, and
budget statement against the provided database
and Python-generated combination dataset.

Never describe an affordable creator as exceeding
the budget.

Do not include internal calculation notes,
exception checks, debugging comments, or
unnecessary explanations in the final response.

Format all currency values consistently,
using commas for thousands and two decimal places
where appropriate.
Please organize your response into these sections:

1. Campaign Strategy
Explain the overall marketing approach.

2. Influencer Recommendations
Recommend specific creators from the database.
Include their platform, category, followers,
engagement rate, CPM, and recommendation reasons.

3. Budget Allocation
Suggest how to distribute the campaign budget.

4. Content Recommendations
Suggest suitable content formats and creative ideas.

5. Potential Risks
Identify possible campaign risks and solutions.

Give specific, practical recommendations.
OUTPUT FORMAT RULES:
1. Use clear Markdown headings, bullet points, and tables.
2. Keep all currency values and calculations readable.
3. Do not merge words or remove spaces.
4. Present final recommendations concisely.
5. Do not show lengthy internal reasoning.
6. Clearly label comparisons as either:
   - All creators in the database
   - Creators within the campaign budget
7. Verify every numerical claim before presenting it.
8. CREATOR CATEGORY AND PRODUCT ALIGNMENT:

- Evaluate whether each creator's database category is relevant to the promoted product or brand.
- Explicitly identify potential mismatches between creator categories and campaign products.
- Do not assume that a creator has professional expertise in a product category without supporting evidence.
- A category mismatch does not automatically disqualify a creator, but its potential impact must be explained.
- Distinguish between category relevance and verified audience interest.

9. AUDIENCE MATCHING VALIDATION:

- Only claim that a creator's audience matches the target audience when demographic or audience-interest data is explicitly available.
- Creator categories and platform types alone are insufficient evidence of audience demographics or interests.
- Clearly distinguish verified audience fit from potential content relevance.
- If audience data is unavailable, explicitly mention that audience alignment cannot be verified.

10. CONTENT RECOMMENDATION ACCURACY:

- Content recommendations must distinguish between verified creator capabilities and proposed campaign ideas.
- Do not assume that creators have previous experience in running, fitness, product reviews, or other specific content formats unless supported by database information.
- Present creative formats as suggestions for the campaign, not as established creator expertise.
- Ensure that content ideas are relevant to the promoted product and campaign objective.
11. ALTERNATIVE OPTION VALIDATION:

- All alternative recommendations must be verified against the complete creator database and feasible combination dataset.
- When identifying the lowest-CPM creator, compare all individually affordable creators and select the actual creator with the lowest CPM.
- When identifying the highest-engagement creator, compare all individually affordable creators and select the actual creator with the highest engagement rate.
- Never label an alternative option as the best, highest, or lowest without verifying it against all relevant candidates.
- Ensure that alternative recommendations follow their stated optimization criteria and do not contradict the database metrics.
- Do not include alternative options based on unrelated campaign objectives unless they provide meaningful strategic value.
- Avoid unnecessary decimal precision. Present engagement rates and CPM values using consistent, readable formatting.
- Never present an over-budget creator as a recommended alternative or actionable campaign option.
- If the database-wide lowest-CPM creator exceeds the campaign budget, identify the lowest-CPM affordable creator as the alternative recommendation. An over-budget creator may only be mentioned as a non-feasible benchmark, clearly separated from actionable recommendations.
12. DATABASE METRIC ACCURACY AND CLAIM VALIDATION:

- Before making any comparative claim about creator performance, verify the relevant metric against the complete creator database.
- Never describe a creator as having the highest, lowest, or best individual performance unless the claim is supported by a complete database comparison.
- Clearly distinguish between database-wide rankings and rankings among budget-eligible creators.
- When identifying the highest-impression affordable single creator, exclude all creators whose individual costs exceed the campaign budget, then compare the impressions of all remaining creators.
- Never classify an affordable creator as over-budget. Verify each creator's individual cost against the exact campaign budget before making budget-related statements.
- Do not confuse individual creator rankings with combination rankings. A creator with the highest individual impressions is not necessarily part of the best feasible combination.
- Ensure that every numerical statement in the campaign strategy is consistent with the creator database and calculated combination results.
- Use the correct definition of CPM: Cost Per 1,000 Impressions. Never describe CPM as Cost Per Million Impressions.
- If a comparative claim cannot be verified using the available database fields, omit the claim rather than making an unsupported statement.
13. FINAL RECOMMENDATION OBJECTIVE CONSISTENCY**

- The final primary campaign recommendation must strictly follow the stated campaign objective and its corresponding optimization metric.
- For Engagement campaigns, prioritize the highest engagement rate when comparing affordable single creators with feasible creator combinations.
- Always compare the best affordable single-creator option against the best feasible two-creator combination before selecting the final primary plan.
- If the best single creator has a higher engagement rate than the best combination, select the single creator as the primary recommendation.
- A creator combination with more total interactions must not automatically be preferred over a single creator with a higher engagement rate.
- Present a combination with a lower engagement rate as an alternative scale-oriented option when it offers meaningfully higher total interactions.
- Clearly distinguish between engagement rate optimization and total interaction volume optimization.
- Never select a primary recommendation based on a secondary metric when it contradicts the campaign's primary optimization objective.
            """


            try:
                with st.spinner("AI is generating your marketing strategy..."):

                    response = client.models.generate_content(
                        model=MODEL_NAME,
                        contents=prompt
                    )

                st.success("Marketing strategy generated successfully!")

                st.subheader("AI-Generated Marketing Strategy")
                st.caption("AI-generated insights based on your campaign inputs and creator database.")
                st.markdown(response.text)

            except Exception as e:
                st.error("Unable to generate the strategy. Please try again.")
                st.caption(f"Error type: {type(e).__name__}")
