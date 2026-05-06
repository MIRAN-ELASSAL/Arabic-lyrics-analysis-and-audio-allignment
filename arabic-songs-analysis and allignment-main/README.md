# Lyrics Analysis & Alignment on Arabic Songs

---

## What it does

- Collects Arabic song metadata and lyrics from Genius and downloads audio.
- Analyzes lyrics (cleaning, tokenization, embeddings, emotion modeling, clustering).
- Produces time-aligned lyrics (SRT) by separating vocals, converting audio/text to phonemes, and forced-aligning them.

## Installation

```bash
# Clone the repo
git clone https://github.com/k1rowashere/arabic-song-analysis.git
cd arabic-song-analysis

# Install dependencies (uv is recommended)
uv venv
uv sync

# Set up environment variables
# Edit .env to add your Genius API token
cp .env.example .env
```

## Running

- Data collection: open and run `Dataset.ipynb`.
    - This fetches lyrics and song metadata from genius to `lyrics.csv`.
    - Downloads audio into `audio/`.
- Lyrics analysis: run the notebook or scripts that compute embeddings, emotion vectors, clustering, and visualizations.
- Lyrics alignment: run `Lyrics Alignment.ipynb`. It:
    - **Requires GPU with >= 2GB VRAM**.
    - Loads audio from `audio/` and resamples to 16 kHz.
    - Uses `demucs` to isolate vocals.
    - Uses a wav2vec2 CTC model to produce frame-level phonemes.
    - Phonemizes text with `phonemizer` and performs forced alignment.
    - Writes aligned subtitles to `out/` and copies the audio file there.

## Data & outputs

- Input lyrics CSVs: `lyrics.csv`, `lyrics_with_emotions.csv`
- Audio directory: `audio/` (downloaded files named by `<audio_id>.m4a`)
- Outputs: aligned subtitles and audio in `out/`

## Collaborators

<!-- readme: collaborators -start -->
<table>
	<tbody>
		<tr>
            <td align="center">
                <a href="https://github.com/k1rowashere">
                    <img src="https://avatars.githubusercontent.com/u/29287159?v=4" width="100;" alt="k1rowashere"/>
                    <br />
                    <sub><b>Kyrollos Youssef</b></sub>
                </a>
            </td>
            <td align="center">
                <a href="https://github.com/MIRAN-ELASSAL">
                    <img src="https://avatars.githubusercontent.com/u/140503323?v=4" width="100;" alt="MIRAN-ELASSAL"/>
                    <br />
                    <sub><b>MIRAN-ELASSAL</b></sub>
                </a>
            </td>
            <td align="center">
                <a href="https://github.com/malakaboouf">
                    <img src="https://avatars.githubusercontent.com/u/249101131?v=4" width="100;" alt="malakaboouf"/>
                    <br />
                    <sub><b>Malak Aboouf</b></sub>
                </a>
            </td>
		</tr>
	<tbody>
</table>
<!-- readme: collaborators -end -->
