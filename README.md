# InfluenceAI — Influencer Marketing Analytics Platform

An AI-powered influencer marketing analytics platform designed to support creator evaluation, campaign optimization, and data-driven marketing decisions.

## Project Overview

InfluenceAI is an interactive analytics demo that helps marketers evaluate social media creators and develop influencer marketing strategies based on campaign objectives and budget constraints.

The platform combines data analytics, multi-dimensional creator scoring, budget optimization, and generative AI to support more informed influencer selection and campaign planning.

**Note:** This project uses simulated creator data for demonstration purposes. It is not connected to real influencer accounts or advertising platforms.

## Key Features

### 1. Marketing Performance Dashboard
- Track key metrics, including impressions, engagement rate, and campaign costs.
- Visualize creator and platform performance.
- Rank creators dynamically based on campaign objectives.

### 2. Creator Database
- Upload and explore creator datasets.
- Filter and search creators by platform and other attributes.
- Calculate engagement rate and Cost Per 1,000 Impressions (CPM).

### 3. AI Creator Scoring
- Evaluate creators across five dimensions:
  - Engagement Performance
  - Audience Fit
  - Content Quality
  - Cost Efficiency
  - Audience Scale
- Generate objective-based scores and recommendations.
- Identify potential risks in creator selection.

### 4. AI Marketing Copilot
- Generate campaign strategies using the Gemini API.
- Recommend creators based on campaign objectives and budget.
- Compare individual creators with feasible creator combinations.
- Provide budget allocation, content suggestions, and potential risk analysis.

## Campaign Optimization Objectives

The platform supports three marketing objectives:

| Objective | Primary Optimization Metric |
|---|---|
| Brand Awareness | Impressions |
| Engagement | Engagement Rate |
| Cost Efficiency | CPM |

The recommendation logic also considers budget constraints when evaluating individual creators and creator combinations.

## Technology Stack

- **Programming Language:** Python
- **Frontend & Application Framework:** Streamlit
- **Data Processing:** Pandas
- **Data Visualization:** Plotly
- **Generative AI:** Google Gemini API
- **Deployment:** Streamlit Community Cloud
- **Version Control:** Git & GitHub

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/MissYolandaW/influencer-analytics-ai.git
cd influencer-analytics-ai
```

### 2. Install Dependencies

```bash
pip install streamlit pandas plotly python-dotenv google-genai
```

### 3. Configure Gemini API Key

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_api_key_here
```

For Streamlit Community Cloud, configure the API key through the app's Secrets settings.

**Security:** Never commit your API key or `.env` file to GitHub.

### 4. Run the Application

```bash
streamlit run app.py
```

## Project Links

- **GitHub Repository:** https://github.com/MissYolandaW/influencer-analytics-ai
- **Live Demo:** https://influencer-analytics-ai-xxv2rnddegvdbraqqz6mbc.streamlit.app/?utm_source=chatgpt.com

## Project Scope

This project demonstrates the application of Python-based analytics and generative AI in influencer marketing workflows. Creator metrics are simulated, and generated recommendations are intended for demonstration rather than actual campaign execution.