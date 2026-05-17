# NASA Space Explorer

An interactive data visualisation app that lets you explore three real NASA datasets through charts, filters, and an AI assistant — no coding knowledge required to use it.

---

## What does it do?

The app is split into four sections, each accessible from the left-hand sidebar:

### ☄️ Asteroids
Explore **2,000 near-Earth asteroids** tracked by NASA's Jet Propulsion Laboratory.

- **Home** — overview of the dataset with key stats and orbit type breakdowns
- **Dashboard** — charts showing size distribution, brightness, orbital shape, and the asteroids scientists watch most closely
- **Explorer** — search and filter all 2,000 asteroids by name, orbit type, size, or hazard status; click any row to get a detailed profile of that object
- **3D Orbits** — a three-dimensional interactive map showing asteroid orbits around the Sun, with Earth and Mars for scale

### 🌍 NEO Close Approaches
Dig into **90,836 recorded close approach events** — every time a near-Earth object has passed (or is projected to pass) within a meaningful distance of our planet.

- **Overview** — top-line stats, miss distance distributions, and record holders
- **Speed & Danger Analysis** — scatter plots showing how size, speed, and proximity combine; a ranked leaderboard using a composite danger score
- **Explorer** — filter approach events by date, speed, distance, or hazard status

### ⭐ Stars
Browse **240 classified stars** from a stellar classification dataset spanning six star types — from tiny brown dwarfs to hypergiants larger than Saturn's orbit.

- **Home** — introduction to star types and the spectral classification system (OBAFGKM)
- **HR Diagram** — the Hertzsprung-Russell diagram, the most important chart in stellar astronomy; plots every star's temperature against its luminosity, revealing the entire lifecycle of stars
- **Explorer** — filter by star type, spectral class, or temperature and get an AI-generated profile for any star you select

### 🤖 Ask the AI
A chat interface powered by **Llama 3.2** running locally on your machine. The AI has been briefed on all three datasets and can answer questions about asteroids, close approaches, or stars in plain English. No data leaves your machine.

---

## Requirements

Before you start, you need two things installed:

### 1. Docker Desktop
Docker is the easiest way to run the app — it handles all the Python dependencies automatically.

- Download from [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
- Install and make sure it's running (you should see the Docker icon in your taskbar/menu bar)

### 2. Ollama (for the AI chat)
Ollama lets you run AI models locally on your own machine.

- Download from [ollama.com](https://ollama.com/)
- Install it, then open a terminal and run:

```
ollama pull llama3.2
```

This downloads the Llama 3.2 model (~2 GB). You only need to do this once.

> **Note:** The AI chat requires Ollama to be running. The rest of the app works fine without it.

---

## Running the app

### Step 1 — Clone the repository

If you have Git installed:

```
git clone https://github.com/KJH91/nasa_information.git
cd nasa_information
```

Or click the green **Code** button on this page and choose **Download ZIP**, then unzip it.

### Step 2 — Start Ollama

Open a terminal and run:

```
ollama serve
```

Leave this terminal open in the background. Ollama needs to be running for the AI chat to work.

### Step 3 — Start the app

Open a new terminal window, navigate to the project folder, and run:

```
docker compose up --build
```

The first time you run this it will take a few minutes to download and set up everything. Subsequent starts are much faster.

### Step 4 — Open the app

Once you see a line in the terminal that says something like `You can now view your Streamlit app in your browser`, open your browser and go to:

```
http://localhost:8501
```

That's it — the app is running.

---

## Stopping the app

Go back to the terminal where Docker is running and press `Ctrl + C`. To also remove the containers:

```
docker compose down
```

---

## Running without Docker

If you prefer to run it directly with Python (Python 3.11 or later required):

```
pip install -r requirements.txt
streamlit run app/main.py
```

---

## Folder structure

```
nasa_information/
├── app/
│   ├── main.py                  # App entry point and navigation
│   ├── pages/
│   │   ├── asteroids/           # Asteroid section pages
│   │   ├── neo/                 # Close approach section pages
│   │   ├── stars/               # Stars section pages
│   │   └── ai_chat.py           # Unified AI chat page
│   └── utils/
│       ├── data.py              # Asteroid data loading and processing
│       ├── neo_data.py          # NEO data loading and processing
│       ├── star_data.py         # Star data loading and processing
│       ├── ollama_client.py     # Ollama AI connection
│       └── styles.py            # Shared design system
├── asteroids_data.csv           # NASA JPL asteroid dataset
├── neo_v2.csv                   # NEO close approach dataset
├── Stars.csv                    # Stellar classification dataset
├── docker-compose.yml           # Docker setup
├── Dockerfile                   # Docker build instructions
└── requirements.txt             # Python dependencies
```

---

## Data sources

| Dataset | Source | Records |
|---|---|---|
| Near-Earth Asteroids | NASA JPL Small Body Database | 2,000 asteroids |
| Close Approach Events | NASA NeoWs API | 90,836 events |
| Stellar Classification | Stellar Classification Dataset | 240 stars |

---

## Troubleshooting

**The app won't start**
Make sure Docker Desktop is open and running before you run `docker compose up --build`.

**The AI chat says "Ollama is not reachable"**
Make sure you've run `ollama serve` in a separate terminal and that it's still running.

**The page loads but charts are blank**
Try refreshing the browser. If the problem persists, stop and restart with `docker compose up --build`.

**On Linux, Ollama can't be reached from Docker**
This is handled automatically by the `host-gateway` setting in `docker-compose.yml`. If you still have issues, make sure Ollama is bound to `0.0.0.0` rather than `127.0.0.1` — you can check with `ollama serve` and look at the address it prints.
