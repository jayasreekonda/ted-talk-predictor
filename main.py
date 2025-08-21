import streamlit as st
from recommender import TEDRecommender
import pandas as pd
import ast
import random

# Load recommender
recommender = TEDRecommender()
df = recommender.df

# Streamlit UI controls
st.set_page_config(page_title="TED Talk Recommender", layout="wide")
st.title("🎤 TED Talk Recommender")

# Random TED Talk Button
if st.button("🎲 Surprise Me with a Random TED Talk!"):
    random_row = df.sample(1).iloc[0]
    st.markdown("## 🎁 Here's a Random Pick:")
    st.markdown(f"### 🎤 {random_row['title']}")
    st.markdown(f"**👤 Speaker:** {random_row['main_speaker']}")
    st.markdown(f"**🎉 Event:** {random_row['event']}")
    st.markdown(f"**👁️ Views:** {random_row['views']}")
    st.markdown(f"**⏱️ Duration:** {random_row['duration']} seconds")
    st.markdown(f"**📅 Published:** {random_row['published_date']}")
    st.markdown(f"**🏷️ Tags:** {', '.join(ast.literal_eval(random_row['tags']))}")
    st.markdown(f"**📝 Description:** {random_row['description']}")
    if pd.notna(random_row['url']):
        st.markdown(f"[▶️ Watch Talk on TED]({random_row['url']})", unsafe_allow_html=True)
    st.markdown("---")

# User inputs
query = st.text_input("🔍 Search TED Talks by Keyword (e.g., education, science):")
selected_title = st.selectbox("🎬 Or select a TED Talk you liked:", [""] + sorted(df['title'].unique()))

# Optional filters
with st.expander("🔍 Advanced Filters"):
    speakers = sorted(df['main_speaker'].dropna().unique())
    selected_speaker = st.selectbox("🎙️ Filter by speaker (optional):", ["All"] + speakers)

    all_tags = set()
    for tags in df['tags'].dropna():
        try:
            all_tags.update(ast.literal_eval(tags))
        except:
            pass
    selected_tag = st.selectbox("🏷️ Filter by tag (optional):", ["All"] + sorted(all_tags))

    sort_by = st.selectbox("📊 Sort recommendations by:", ["Relevance", "Views", "Published Date"])

# --- Logic ---

# 1. Keyword Search
if query and not selected_title:
    recommendations = recommender.search_by_keyword(query)
    if recommendations is not None and not recommendations.empty:
        st.subheader(f"🎯 TED Talks related to '{query}'")
    else:
        st.warning("😕 No TED Talks found for your search. Try refining your keyword.")
        recommendations = pd.DataFrame()

# 2. Title-based Recommendations
elif selected_title and not query:
    talk = df[df['title'] == selected_title].iloc[0]
    st.subheader("🎬 Selected TED Talk")
    st.markdown(f"### 🎤 {talk['title']}")
    st.markdown(f"**👤 Speaker:** {talk['main_speaker']}")
    st.markdown(f"**🎉 Event:** {talk['event']}")
    st.markdown(f"**👁️ Views:** {talk['views']}")
    st.markdown(f"**⏱️ Duration:** {talk['duration']} seconds")
    st.markdown(f"**📅 Published:** {talk['published_date']}")
    st.markdown(f"**🏷️ Tags:** {', '.join(ast.literal_eval(talk['tags']))}")
    st.markdown(f"**📝 Description:** {talk['description']}")
    if pd.notna(talk['url']):
        st.markdown(f"[🔗 Watch Talk on TED]({talk['url']})", unsafe_allow_html=True)
    st.markdown("---")

    recommendations = recommender.recommend(selected_title)

# 3. Speaker/Tag-only Filtering (no query or title)
elif not query and not selected_title and (selected_speaker != "All" or selected_tag != "All"):
    recommendations = df.copy()
    st.subheader("🎯 Filtered TED Talks")

else:
    recommendations = pd.DataFrame()

# --- Apply Filters if any results exist ---
if not recommendations.empty:

    if selected_speaker != "All":
        recommendations = recommendations[recommendations['main_speaker'] == selected_speaker]

    if selected_tag != "All":
        recommendations = recommendations[recommendations['tags'].apply(
            lambda t: selected_tag in ast.literal_eval(t)
        )]

    # Sorting
    if sort_by == "Views":
        recommendations = recommendations.sort_values(by="views", ascending=False)
    elif sort_by == "Published Date":
        recommendations = recommendations.sort_values(by="published_date", ascending=False)
    else:
        recommendations = recommendations.sort_values(by="views", ascending=False)

    # Display Results
    if not recommendations.empty:
        for _, row in recommendations.iterrows():
            st.markdown(f"### 🎤 {row['title']}")
            st.markdown(f"**👤 Speaker:** {row['main_speaker']}")
            st.markdown(f"**🎉 Event:** {row['event']}")
            st.markdown(f"**👁️ Views:** {row['views']}")
            st.markdown(f"**⏱️ Duration:** {row['duration']} seconds")
            st.markdown(f"**📅 Published:** {row['published_date']}")
            st.markdown(f"**🏷️ Tags:** {', '.join(ast.literal_eval(row['tags']))}")
            st.markdown(f"**📝 Description:** {row['description']}")
            if pd.notna(row['url']):
                st.markdown(f"[▶️ Watch Talk on TED]({row['url']})", unsafe_allow_html=True)
            st.markdown("---")
    else:
        st.warning("😕 No talks matched the selected filters.")
elif not query and not selected_title and selected_speaker == "All" and selected_tag == "All":
    st.info("🔎 Enter a keyword, select a TED Talk title, or apply a filter to get started.")
elif query and selected_title:
    st.warning("⚠️ Please use either **Keyword Search** or **Title Recommendation**, not both at once.")
 