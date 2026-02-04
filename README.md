# 🌾 Crop Yield Forecasting & Decision Support System

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![Django](https://img.shields.io/badge/Django-6.0-green.svg)](https://djangoproject.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A comprehensive agricultural management platform that leverages AI/ML to predict crop yields, analyze farm performance, and provide intelligent decision support for farmers and agricultural professionals.

![Dashboard Preview](static/images/dashboard-preview.png)

---

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Configuration](#-configuration)
- [Project Structure](#-project-structure)
- [API Reference](#-api-reference)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

### 🏠 Dashboard & Analytics
- Real-time overview of all farm operations
- Performance trends with interactive charts
- Alerts and notifications system
- Quick access to all modules

### 🚜 Farm Management
- Complete CRUD operations for farms
- Track location, soil type, and area
- GPS coordinates support
- Soil health monitoring

### 🌱 Crop Management
- Manage crop varieties and types
- Track growing seasons and water requirements
- Optimal temperature ranges
- Growth duration tracking

### 📊 Yield Records
- Record and track actual yields
- Compare against expected yields
- Seasonal performance analysis
- Multi-year trend analysis

### 🤖 AI Prediction Engine
- Machine Learning-based yield predictions
- Random Forest algorithm
- Weather and soil factor integration
- Confidence scoring

### 📈 Analytics & Comparison
- Weather analytics with trend visualization
- Soil health analytics
- Yield comparison across farms
- Benchmark analysis
- Performance trends over time

### 🎯 Decision Support
- Crop recommendations based on conditions
- Planting calendar advisor
- Resource optimization
- Risk assessment tools

### 📄 PDF Reports
- Professional farm reports
- Crop analysis reports
- System summary reports
- Exportable and printable

---

## 🛠 Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.10+** | Backend programming |
| **Django 6.0** | Web framework |
| **SQLite** | Database (default) |
| **scikit-learn** | Machine Learning |
| **Chart.js** | Interactive charts |
| **ReportLab** | PDF generation |
| **Pillow** | Image processing |

---

## 📦 Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git (optional)

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/crop-yield-forecasting.git
cd crop-yield-forecasting
```

Or download and extract the ZIP file.

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Database Setup

```bash
python manage.py migrate
```

### Step 5: Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### Step 6: Load Sample Data (Optional)

```bash
python manage.py loaddata sample_data.json
```

### Step 7: Run the Server

```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## 🚀 Quick Start

1. **Access Dashboard**: Navigate to http://127.0.0.1:8000
2. **Add a Farm**: Go to Farms → Create New Farm
3. **Add Crops**: Go to Crops → Create New Crop
4. **Record Yields**: Go to Yield Records → Add New Record
5. **Get Predictions**: Go to AI Prediction → Enter parameters
6. **Generate Reports**: Go to Reports → Select report type

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

### Database Configuration

**SQLite (Default):**
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

**PostgreSQL (Production):**
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'crop_yield_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

---

## 📁 Project Structure

```
crop-yield-forecasting/
├── core/                       # Main application
│   ├── models.py              # Database models
│   ├── views.py               # View functions
│   ├── forms.py               # Form definitions
│   ├── urls.py                # URL routing
│   ├── prediction_views.py    # AI prediction logic
│   ├── analytics_views.py     # Analytics views
│   ├── comparison_views.py    # Comparison views
│   ├── decision_views.py      # Decision support
│   └── report_views.py        # PDF reports
├── templates/                  # HTML templates
│   ├── base.html              # Base template
│   ├── dashboard/             # Dashboard templates
│   ├── farms/                 # Farm templates
│   ├── crops/                 # Crop templates
│   ├── yields/                # Yield templates
│   ├── predictions/           # Prediction templates
│   ├── analytics/             # Analytics templates
│   ├── comparison/            # Comparison templates
│   ├── decision/              # Decision templates
│   └── reports/               # Report templates
├── static/                     # Static files
│   ├── css/                   # Stylesheets
│   └── images/                # Images
├── crop_yield_project/         # Project settings
│   ├── settings.py            # Configuration
│   └── urls.py                # Main URL config
├── manage.py                   # Django CLI
├── requirements.txt            # Dependencies
└── README.md                   # This file
```

---

## 🔌 API Reference

### Farm Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/farms/` | List all farms |
| GET | `/farms/<id>/` | Farm details |
| POST | `/farms/create/` | Create farm |
| POST | `/farms/<id>/edit/` | Update farm |
| POST | `/farms/<id>/delete/` | Delete farm |

### Crop Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/crops/` | List all crops |
| GET | `/crops/<id>/` | Crop details |
| POST | `/crops/create/` | Create crop |
| POST | `/crops/<id>/edit/` | Update crop |
| POST | `/crops/<id>/delete/` | Delete crop |

### Yield Record Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/yields/` | List all records |
| POST | `/yields/create/` | Create record |
| POST | `/yields/<id>/edit/` | Update record |
| POST | `/yields/<id>/delete/` | Delete record |

### Prediction Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/predict/` | Prediction form |
| POST | `/predict/` | Get prediction |

### Report Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/reports/` | Reports home |
| GET | `/reports/farm/<id>/pdf/` | Farm report PDF |
| GET | `/reports/crop/<id>/pdf/` | Crop report PDF |
| GET | `/reports/summary/pdf/` | System summary PDF |

---

## 🧪 Running Tests

```bash
python manage.py test
```

For coverage report:
```bash
pip install coverage
coverage run manage.py test
coverage report
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 👨‍💻 Author

**Your Name**  
- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com


---

<p align="center">
  Made with ❤️ for the agricultural community
</p>
