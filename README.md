# Bharat Sports Connect

A sports platform connecting athletes with coaches in India.

## Features

- Athlete registration and profiles
- Coach registration and profiles
- Dashboard for athletes and coaches
- Support system

## Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite
- **Frontend**: HTML, CSS, JavaScript

## Project Structure

```
bharat-sports-connect/
├── backend/
│   ├── app.py              # Main Flask application
│   ├── athletes.db         # SQLite database
│   ├── static/
│   │   ├── style.css       # Stylesheet
│   │   └── dashboard.js    # Dashboard JavaScript
│   └── templates/
│       ├── register.html           # Athlete registration
│       ├── coach_register.html     # Coach registration
│       ├── coaches.html            # Coaches listing
│       ├── dashboard.html          # User dashboard
│       └── support.html            # Support page
```

## Getting Started

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
cd backend
pip install -r requirements.txt
python app.py
```

The application will run on `http://localhost:5000`

## Routes

- `/` - Home page
- `/register` - Athlete registration
- `/coach_register` - Coach registration
- `/coaches` - View all coaches
- `/dashboard` - User dashboard
- `/support` - Support page

## License

MIT