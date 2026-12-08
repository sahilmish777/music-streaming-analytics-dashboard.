# Music Streaming Analytics Dashboard

A professional, interactive dashboard built with **Python, Streamlit, Pandas and Plotly** using five related CSV datasets.

## Dashboard features

- KPI cards: total streams, unique listeners, listening hours, artists streamed and average play time
- Sidebar filters for date range, genre, listener country, device and subscription plan
- Monthly streaming trend and genre distribution
- Top 10 artists and tracks
- Subscription-plan, device and country insights
- Listening activity by hour
- Average track audio features: danceability, energy and valence
- Filtered stream table with CSV download

## Project structure

```text
music-streaming-dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── data/
    ├── albums.csv
    ├── artists.csv
    ├── streams.csv
    ├── tracks.csv
    └── users.csv
```

## Run locally

1. Install Python 3.10 or newer.
2. Open this project folder in VS Code or a terminal.
3. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv venv
   ```

   Windows:
   ```bash
   venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   source venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

6. Open the local URL shown in the terminal (usually http://localhost:8501).

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and upload this project, keeping the `data/` folder.
2. Sign in to Streamlit Community Cloud.
3. Choose **Create app**, select your repository and branch.
4. Set the main file path to `app.py`.
5. Deploy.

## Data notes

The app joins the CSV files using these keys:

- `streams.user_id` → `users.user_id`
- `streams.track_id` → `tracks.track_id`
- `tracks.album_id` → `albums.album_id`
- `albums.artist_id` → `artists.artist_id`

The dashboard calculates listening hours from `ms_played` and uses the selected stream date range for its analysis.

## GitHub privacy note

Only publish datasets that you are permitted to share. If these CSVs contain real or personal user information, remove or anonymize that information before making the repository public.
