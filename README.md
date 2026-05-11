# YouTube Analytics Dashboard

[![pytest](https://github.com/actions/labeler/workflows/pytest/badge.svg)](https://github.com/actions/labeler/actions/workflows/pytest.yml)
[![black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Comprehensive YouTube analytics dashboard with Streamlit, MySQL, error handling & testing.

## 🚀 Quick Start

1. **Setup Environment**:
```
git clone <repo>
cd yoututbe_dashboard
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

2. **Configure**:
- `.env`: `YOUTUBE_API_KEY=your_key`
- MySQL: Create `youtube_db`, run database/create_tables.py

3. **Run**:
```
streamlit run app.py
```

## 📊 Features
- **Data Collection** (Task 8): Fetch channels/videos
- **Analytics** (Tasks 9-17): Metrics, viz, reports
- **Task 18 UX**: Validation, loading, responsive, help
- **Task 19 Quality**: pytest 90%+, PEP8, docs

## 🧪 Testing
```
pytest tests/ --cov=. --cov-report=html
black .
flake8 .
```

## 📱 Screenshots
**Dashboard Home**:
```
[Main nav sidebar, welcome, task list]
```

**Task 11 Channel Overview**:
```
[Metrics cards responsive, recent videos expander]
```

**Task 18 Help**:
```
[Tabs: Usage, Metrics tooltip demo, Responsive test]
```

## 🛠 Structure
```
├── app.py (main nav)
├── pages/app_task*.py (UI pages)
├── data_processing/ (API/DB safe)
├── utils/error_handler.py (central safe/validate)
├── tests/ (pytest unit/integration)
├── database/ (models/db)
├── requirements*.txt
└── docs/ (coming)
```

## 🔧 Development
```
pre-commit install
black .
isort .
pylint youtubte_dashboard/
```

## Known Issues
- Streamlit testing limited (manual UI)
- API quota during CI (mocked)
- Screenshots text (no capture tool)

## Future
- Docker
- CI/CD GitHub Actions
- Real-time updates
- ML predictions

**License**: MIT

