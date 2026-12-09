# JobShield AI — Task 2 Prototype

Full-stack fake job and internship screening prototype: React, FastAPI, SQLite, JWT authentication, and TF-IDF + Logistic Regression.

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Copy .env.example to .env and change JWT_SECRET for deployment
uvicorn app.main:app --reload
```
API: http://127.0.0.1:8000 · API docs: http://127.0.0.1:8000/docs

### Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## Machine-learning dataset
The included `backend/data/demo_jobs.csv` is a small synthetic demonstration dataset. It allows the app to run immediately, but it is **not suitable for real-world decisions** and no accuracy is claimed.

For EMSCAD, download the dataset from https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction and put the CSV at `backend/data/emscad.csv`. Then run:
```bash
cd backend
python train_model.py
```
The script uses a stratified 20% held-out test split and prints measured accuracy, precision, recall, F1 and ROC-AUC. Report metrics only after running it.

## Included
Registration/login, hashed passwords, JWT-protected routes, SQLite user and analysis records, per-user history access, prediction results, warning indicators, dashboard, profile/password update, safety tips, sample inputs/outputs.

## Safety
Predictions are screening signals, not guarantees or legal findings. Verify employers independently. Change `JWT_SECRET` before deployment. `.env`, database files and virtual environments are excluded from Git.
