# Number Game Solver

A web application that helps you solve a number game where you roll 3 dice (0-12) and need to find all possible numbers you can achieve using mathematical operations.

## Features

- Enter 3 dice numbers and calculate all possible results
- Visual board display with spiral layout (1 at center, spiraling outward)
- Highlights achievable numbers in green
- Shows equations for each achievable number
- Supports operations: +, -, *, /, ^ (exponentiation), ! (factorial)
- Prime splitting: Even numbers > 12 can be split into two primes

## Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Streamlit app:
```bash
streamlit run number_game_streamlit.py
```

## Deploy to Streamlit Cloud (Free)

1. **Push to GitHub:**
   - Create a new repository on GitHub
   - Push your code (make sure `number_game_streamlit.py` and `requirements.txt` are in the root)

2. **Deploy on Streamlit Cloud:**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with your GitHub account
   - Click "New app"
   - Select your repository
   - Set the main file path to: `number_game_streamlit.py`
   - Click "Deploy"

3. **Your app will be live at:** `https://your-app-name.streamlit.app`

## Alternative: Deploy to Other Platforms

### Railway (Free tier available)
- Connect your GitHub repo
- Set start command: `streamlit run number_game_streamlit.py --server.port $PORT`
- Add environment variable: `PORT=8501`

### Render (Free tier available)
- Connect your GitHub repo
- Set build command: `pip install -r requirements.txt`
- Set start command: `streamlit run number_game_streamlit.py --server.port $PORT --server.address 0.0.0.0`

### Fly.io (Free tier available)
- Install flyctl
- Run: `fly launch`
- Set start command in `fly.toml`

## Files

- `number_game.py` - Original desktop version (tkinter)
- `number_game_streamlit.py` - Web version (Streamlit)
- `requirements.txt` - Python dependencies

