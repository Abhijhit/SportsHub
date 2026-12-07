# SportsHub – Cricket Tournament Management System

SportsHub is a cricket-only MCA project prototype built with HTML, CSS, JavaScript, Python Flask and MongoDB.

## Features
- Admin registration and login
- Team management
- Player registration linked to a selected team, with team-wise player filtering
- Match scheduling with selectable overs per innings (5–50)
- Team 1 bats first; innings automatically changes after the selected legal-ball limit or 10 wickets
- Second innings target and automatic match result
- Team score, wickets, overs, run rate, extras and delivery history
- Undo last delivery (including rebuilding the score)
- MongoDB persistence

## Requirements
- Python 3.10 or later
- MongoDB Community Server running locally, or a MongoDB Atlas connection

## Setup (Windows PowerShell)
Run these commands from the folder containing `backend` and `frontend`:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set your MongoDB connection:

```env
MONGO_URI=mongodb://127.0.0.1:27017/
MONGO_DB=sportshub
SECRET_KEY=replace-with-a-long-random-secret
```

Start the application:

```powershell
python -m backend.app
```

Open `http://127.0.0.1:5000/`. Do not use Live Server; Flask serves the frontend and API together.

## First use
1. Register an admin account and log in.
2. Create teams.
3. Register players and assign each player to a team.
4. Open Players and filter the list by team.
5. Schedule a match, select teams and overs. Team 1 bats first.
6. Open the scoreboard and record every delivery.

## Scoring rules in this prototype
- Legal ball: dot, 1/2/3/4/6, wicket, bye and leg-bye.
- Wide and no-ball add at least one run and do not count as legal balls.
- Innings end at 10 wickets or the selected number of overs.
- Team 2 wins as soon as it reaches the target. Otherwise the result is calculated when its innings ends.
- This is a manual team-total scorer. It does not yet maintain individual batter/bowler scorecards, strike rotation, bowling changes, run-out variants, penalty runs or DLS.

## API base
`http://127.0.0.1:5000/api`
- `POST /auth/register`, `POST /auth/login`
- `GET/POST /teams`
- `GET/POST /players`
- `GET/POST /matches`
- `POST /scoring/<match_id>/delivery`
- `POST /scoring/<match_id>/undo`

The app is an educational prototype. Use a fresh match to test the updated overs configuration; older matches default to 20 overs if they do not contain an `overs_limit` field.
