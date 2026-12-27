# Track-it: Habit Tracker


A habit tracker to build consistency and keep track of daily progress.

### Features
- User registration and JWT-based login.
- Create, edit, pause, resume and delete habits.
- Daily habit check-ins.
- Monthly calendar to view completed habits.
- Habit history with date filters
- Dashboard with current streak, best streak and completion rate.
- User-specific data access.

### Tech Stack
- **Backend:** Python, FastAPI
- **Frontend:** Streamlit
- **Database:** SQLite, SQLAlchemy
- **Authentication:** JWT, Argon2
- **Migrations:** Alembic
- **Testing:** Pytest, HTTPX

### Run Locally

Clone the repository:

```bash
git clone <repository-url>
cd track-it
```

Create a virtual environment and install dependencies:

```bash
python -m venv myenv
myenv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file and add your secret key:

```env
SECRET_KEY=your-secret-key
```

Run database migrations:

```bash
alembic upgrade head
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Start the frontend in another terminal:

```bash
streamlit run frontend/app.py
```

### API Documentation

Once the backend is running, visit:

`http://127.0.0.1:8000/docs`

---

