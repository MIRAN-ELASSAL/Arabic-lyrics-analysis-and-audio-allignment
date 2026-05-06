import streamlit as st
import pandas as pd


# 1. CONFIGURATION & STYLE

st.set_page_config(
    page_title="Arabic Lyrics Emotion Analyzer",
    layout="wide"
)

st.markdown("""
<style>
    .rtl {
        direction: rtl;
        text-align: right;
        font-family: 'Arial', sans-serif;
    }

    .lyrics-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-right: 5px solid #ff4b4b;
        font-size: 18px;
        line-height: 2.0;
        max-height: 600px;
        overflow-y: auto;
        white-space: pre-line;   /* ⭐ KEY FIX: show lyrics line-by-line */
    }

    .big-font {
        font-size: 20px !important;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


# 2. EMOTION LABELS
RAW_LABELS = [
    'admiration', 'amusement', 'anger', 'annoyance', 'approval', 'caring',
    'confusion', 'curiosity', 'desire', 'disappointment', 'disapproval', 'disgust',
    'embarrassment', 'excitement', 'fear', 'gratitude', 'grief', 'joy', 'love',
    'nervousness', 'optimism', 'pride', 'sadness', 'surprise', 'neutral',
    'amusement_2', 'realization', 'relief'
]


# 3. LOAD DATA

@st.cache_data
def load_data():
    df = pd.read_pickle("processed_songs.pkl")

    # Fix embeddings if stored as strings
    def parse_embedding(x):
        if isinstance(x, str):
            x = x.replace('[', '').replace(']', '').replace('\n', ' ')
            return [float(v) for v in x.split() if v.strip()]
        return x

    if 'emotion_embeddings' in df.columns:
        if isinstance(df['emotion_embeddings'].iloc[0], str):
            df['emotion_embeddings'] = df['emotion_embeddings'].apply(parse_embedding)

        emb_df = pd.DataFrame(df['emotion_embeddings'].tolist(), columns=RAW_LABELS)
        df = pd.concat([df.reset_index(drop=True), emb_df.reset_index(drop=True)], axis=1)

        df['dominant_vibe'] = emb_df.idxmax(axis=1)
        df['vibe_score'] = emb_df.max(axis=1)

    # Lyrics column safety
    if 'full_lyrics' not in df.columns and 'lyrics' in df.columns:
        df['full_lyrics'] = df['lyrics']

    return df


df = load_data()

if df.empty:
    st.error("Could not load data.")
    st.stop()


# 4. SIDEBAR FILTERS

st.sidebar.header("🔍 Filter Songs")

artists = ['All'] + sorted(df['artist'].unique().tolist())
selected_artist = st.sidebar.selectbox("Select Artist", artists)

MAIN_EMOTIONS = ['joy', 'sadness', 'love', 'anger', 'fear', 'surprise']
other_emotions = sorted([e for e in RAW_LABELS if e not in MAIN_EMOTIONS])

emotion_order = MAIN_EMOTIONS + other_emotions
emotion_filter = ['All'] + [e.capitalize() for e in emotion_order]

selected_vibe = st.sidebar.selectbox("Primary Emotion", emotion_filter)


# 5. FILTER DATA

filtered_df = df.copy()

if selected_artist != 'All':
    filtered_df = filtered_df[filtered_df['artist'] == selected_artist]

if selected_vibe != 'All':
    filtered_df = filtered_df[
        filtered_df['dominant_vibe'] == selected_vibe.lower()
    ].sort_values(by='vibe_score', ascending=False)



st.title("🎵 Arabic Lyrics Emotion Analyzer")
st.write(f"Showing **{len(filtered_df)}** songs")

col1, col2 = st.columns([1, 2])

# ---------------- LEFT COLUMN ----------------
with col1:
    st.subheader("📚 Song List")

    if not filtered_df.empty:
        display_list = [
            f"{row['title']} - {row['artist']}"
            for _, row in filtered_df.iterrows()
        ]

        selected_song = st.selectbox(
            "Select a song:",
            display_list,
            index=None,
            placeholder="Choose a song..."
        )

        if selected_song:
            title, artist = selected_song.split(" - ", 1)
            song_data = df[
                (df['title'] == title) &
                (df['artist'] == artist)
            ].iloc[0]
    else:
        st.warning("No songs found.")
        selected_song = None

# ---------------- RIGHT COLUMN ----------------
with col2:
    if selected_song:
        st.subheader(f"🎧 {song_data['title']}")
        st.caption(f"Artist: {song_data['artist']} | Year: {song_data['year']}")

        main_vibe = song_data['dominant_vibe']

        vibe_color = "black"
        if main_vibe in ['joy', 'love', 'optimism', 'admiration']:
            vibe_color = "green"
        elif main_vibe in ['sadness', 'grief', 'disappointment']:
            vibe_color = "blue"
        elif main_vibe in ['anger', 'annoyance', 'disgust']:
            vibe_color = "red"

        st.markdown(
            f"<h3 style='color:{vibe_color}'>Vibe: {main_vibe.capitalize()}</h3>",
            unsafe_allow_html=True
        )

        st.divider()

        tab_lyrics, tab_similar = st.tabs(["📜 Lyrics", "🔗 Similar Songs"])

        # -------- Lyrics Tab --------
        with tab_lyrics:
            if pd.notna(song_data.get('full_lyrics', '')):
                raw = str(song_data['full_lyrics']).strip()

                # Step 1: split on strong separators → new verse
                verses = (
                    raw
                    .replace("؟", "؟\n\n")
                    .replace("!", "!\n\n")
                    .replace(".", ".\n\n")
                )

                # Step 2: split commas into lyric lines
                verses = verses.replace("،", "،\n")

                # Step 3: clean spacing
                verses = "\n".join(
                    line.strip()
                    for line in verses.splitlines()
                    if line.strip() != ""
                )

                # Step 4: re-add stanza spacing
                verses = verses.replace("\n\n\n", "\n\n")

                st.markdown(
                    f"<div class='lyrics-box rtl'>{verses}</div>",
                    unsafe_allow_html=True
                )
            else:
                st.info("No lyrics available.")

        # -------- Similar Songs Tab --------
        with tab_similar:
            if 'emotion_cluster' in df.columns:
                cluster = song_data['emotion_cluster']
                recs = df[
                    (df['emotion_cluster'] == cluster) &
                    (df['title'] != song_data['title'])
                ]

                if not recs.empty:
                    for _, row in recs.sample(min(5, len(recs))).iterrows():
                        st.markdown(f"**{row['title']}** — {row['artist']}")
                        st.caption(f"Vibe: {row['dominant_vibe'].capitalize()}")
                        st.divider()
                else:
                    st.info("No similar songs found.")
            else:
                st.warning("Cluster data not available.")
    else:
        st.info("👈 Please select a song to view details.")
