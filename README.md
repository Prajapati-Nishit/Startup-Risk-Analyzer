# 🚀 Startup Risk Analyzer

A **Django-based machine learning web application** that analyzes startup business data and predicts the potential risk of startup failure or success.

The system uses **Machine Learning models, business metrics, data visualization, and historical analysis** to provide startup founders and analysts with actionable insights.

---

## 📌 Overview

Startup Risk Analyzer helps evaluate the potential success or failure of a startup based on important business factors such as:

* Revenue and growth
* Burn rate
* Runway
* Market penetration
* Business performance
* Industry-related metrics
* Other startup-specific factors

The application processes the submitted information through trained machine learning models and presents the results through an interactive dashboard.

---

## ✨ Features

### 🤖 Machine Learning

* **Risk Prediction** – Predict startup success/failure risk.
* **Multiple ML Models** – Uses:

  * Linear Regression
  * Random Forest
* **Feature Engineering** – Processes business metrics into meaningful predictive features.
* **Model Management** – Supports model training and updating.
* **Performance Monitoring** – Track model prediction performance.

### 📊 Business Intelligence

* Risk categorization:

  * 🟢 Low Risk
  * 🟡 Medium Risk
  * 🟠 High Risk
  * 🔴 Very High Risk
* Success probability estimation
* Business performance analysis
* Startup health indicators
* Industry benchmarking
* Personalized recommendations

### 📈 Data Visualization

* Interactive charts
* Risk indicators
* Progress bars
* Startup performance visualization
* Historical analysis charts
* Industry comparison visualizations

### 🗂️ Historical Tracking

* Store previous startup analyses
* View historical predictions
* Filter past analyses
* Compare previous results

### 🎨 User Experience

* Responsive Bootstrap interface
* Mobile-friendly design
* Interactive forms
* Validation and user guidance
* Easy-to-understand risk indicators
* Admin dashboard

---

## 🛠️ Technology Stack

| Category            | Technology                         |
| ------------------- | ---------------------------------- |
| Backend             | Python, Django                     |
| Machine Learning    | Scikit-learn                       |
| Data Processing     | Pandas, NumPy                      |
| Visualization       | Matplotlib, Seaborn                |
| Frontend            | HTML5, CSS3, JavaScript            |
| UI Framework        | Bootstrap 5                        |
| Database            | SQLite                             |
| Production Database | PostgreSQL                         |
| Deployment          | Vercel / Django-compatible hosting |

---

## 🏗️ Project Structure

```text
startup-risk-analyzer/
│
├── startup_risk_analyzer/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── ...
│
├── templates/
│   └── ...
│
├── ml_model/
│   ├── train_model.py
│   └── ...
│
├── media/
│   └── charts/
│
├── logs/
│   └── django.log
│
├── manage.py
├── requirements.txt
├── db.sqlite3
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/Prajapati-Nishit/Startup-Risk-Analyzer.git
cd Startup-Risk-Analyzer
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows CMD:**

```cmd
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🗄️ Database Setup

Run Django migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

Create an admin user:

```bash
python manage.py createsuperuser
```

Follow the prompts to create your administrator account.

---

## 🤖 Train the Machine Learning Model

The project includes a machine learning training script.

Run:

```bash
python ml_model/train_model.py
```

The trained model can then be used by the Django application for startup risk prediction.

> **Note:** The exact model input features depend on the implementation inside `train_model.py`.

---

## ▶️ Run the Application

Start the Django development server:

```bash
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

---

## 🔄 How It Works

```text
              ┌─────────────────────┐
              │   User Input        │
              │ Startup Information │
              └──────────┬──────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │ Django Application  │
              │ Data Validation     │
              └──────────┬──────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │ Feature Engineering │
              └──────────┬──────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │ ML Prediction       │
              │ Random Forest /     │
              │ Linear Regression   │
              └──────────┬──────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │ Risk Analysis       │
              │ & Recommendations   │
              └──────────┬──────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │ Charts & Dashboard  │
              └─────────────────────┘
```

---

## 📊 Risk Analysis

The application converts the machine learning prediction into an understandable risk category.

| Risk Level   | Meaning                               |
| ------------ | ------------------------------------- |
| 🟢 Low       | Relatively strong business indicators |
| 🟡 Medium    | Some areas require attention          |
| 🟠 High      | Significant business risks detected   |
| 🔴 Very High | Critical risk indicators detected     |

---

## 🧠 Machine Learning Models

### Linear Regression

Used to estimate continuous business outcomes and establish a baseline prediction model.

### Random Forest

Used to capture complex relationships between startup features and risk-related outcomes.

Random Forest can combine multiple decision trees to produce a more robust prediction than relying on a single tree.

---

## 📈 Visual Analytics

The application generates charts to make predictions easier to understand.

Examples include:

* Risk analysis charts
* Business metric comparisons
* Industry benchmarking
* Historical performance
* Startup health indicators

Generated chart files are stored under:

```text
media/charts/
```

---

## 🔐 Admin Dashboard

Django's administration system can be used to manage application data.

Create an admin account:

```bash
python manage.py createsuperuser
```

Then access:

```text
http://127.0.0.1:8000/admin/
```

---

## 🚀 Future Improvements

* [ ] Add more advanced ML models
* [ ] Improve prediction accuracy
* [ ] Add XGBoost / Gradient Boosting
* [ ] Add user authentication
* [ ] Add startup comparison functionality
* [ ] Add downloadable PDF reports
* [ ] Add real-time analytics
* [ ] Add industry-specific prediction models
* [ ] Add cloud database support
* [ ] Deploy production version
* [ ] Add automated ML model retraining

---

## 👨‍💻 Author

**Nishit Prajapati**

GitHub: [Prajapati-Nishit](https://github.com/Prajapati-Nishit)

---

## ⭐ Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository
2. Create a new branch

```bash
git checkout -b feature/new-feature
```

3. Make your changes
4. Commit your changes

```bash
git add .
git commit -m "Add new feature"
```

5. Push the branch

```bash
git push origin feature/new-feature
```

6. Open a Pull Request

---

## 📄 License

This project is intended for educational and portfolio purposes.
