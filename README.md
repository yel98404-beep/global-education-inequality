# Global Education Inequality

**Live Interactive Dashboard:**

https://global-education-inequality.onrender.com/

The dashboard is publicly accessible without installing Python
or downloading the project files.

## 1. Project Overview

Global Education Inequality is an end-to-end data science
project developed for HUDM 5001.

The project investigates disparities in secondary and tertiary
school enrollment across geographic regions and income groups
from 2000 to 2023 using publicly available World Bank data.

The interactive dashboard enables researchers, educators,
policymakers, and non-technical users to explore educational
inequality and its relationship with economic development.

## 2. Research Questions

1. How have secondary and tertiary enrollment rates changed
   globally between 2000 and 2023?
2. How do enrollment rates differ across income groups and
   geographic regions?
3. What is the relationship between GDP per capita and
   educational enrollment?
4. How does educational inequality vary across economies
   and over time?

## 3. Data Sources

Data were collected programmatically from the World Bank
Indicators API using Python's requests library.

- Provider: World Bank
- API base URL: https://api.worldbank.org/v2/
- Study period: 2000-2023
- Authentication: Not required

### API Endpoints

Country metadata:

https://api.worldbank.org/v2/country

Indicator endpoint structure:

https://api.worldbank.org/v2/country/all/indicator/{indicator_code}

| Indicator | World Bank Code |
|---|---|
| Secondary school enrollment (gross %) | SE.SEC.ENRR |
| Tertiary school enrollment (gross %) | SE.TER.ENRR |
| GDP per capita (constant 2015 US$) | NY.GDP.PCAP.KD |

Requests use JSON responses, year-range parameters,
pagination, HTTP status verification, and error handling.

Example indicator request:

https://api.worldbank.org/v2/country/all/indicator/SE.SEC.ENRR?date=2000:2023&format=json&per_page=1000

## 4. System Architecture

```mermaid
flowchart TD
    A[World Bank REST API] --> B[Python Requests and JSON Parsing]
    B --> C[Pandas and NumPy Data Cleaning]
    C --> D[Feature Engineering]
    D --> E[SQLite Relational Database]
    E --> F[SQL Queries]
    F --> G[Plotly Interactive Visualizations]
    G --> H[Dash Web Application]
    I[User Interface Controls] --> J[Reactive Callbacks]
    J --> H
    H --> K[Gunicorn Web Server]
    K --> L[Render Cloud Hosting]
    L --> M[Public Dashboard Access]
```

## 5. Data Cleaning and Transformation

The data preparation process includes:

- Identifying missing values and duplicate records.
- Removing regional and aggregate entities.
- Standardizing text and numeric data types.
- Integrating educational indicators with country metadata.
- Reshaping indicator data into a country-year dataset.
- Calculating enrollment gaps and log-transformed GDP.
- Validating the cleaned dataset before database storage.

Missing observations are excluded from calculations where
the corresponding indicators are required rather than
being replaced with unsupported estimates.

### Final Dataset

| Metric | Value |
|---|---:|
| Raw indicator records | 19,152 |
| Integrated country-year records | 5,046 |
| Economies represented | 216 |
| Geographic regions | 7 |
| Income groups | 4 |
| Study period | 2000-2023 |

## 6. SQLite Database

The cleaned data are stored in global_education.db.

The relational database contains two tables:

- countries: country codes, country names, regions,
  and income group classifications.
- education_indicators: annual educational and economic
  indicators and derived features.

The tables are linked through country_code.

SQL queries, including SELECT, JOIN, and GROUP BY,
are used to retrieve and summarize data.

Database integrity, foreign key consistency, and data
persistence were validated during development.

## 7. Interactive Dashboard

The dashboard was developed using Dash and Plotly,
with a custom CSS stylesheet.

### Interactive Controls

- Geographic region dropdown
- Income group dropdown
- Education level selector
- Year range slider

### Interactive Visualizations

1. Global enrollment trends (line chart)
2. Enrollment by income group (grouped bar chart)
3. Geographic enrollment distribution (choropleth map)
4. GDP per capita and enrollment (scatter plot)
5. Enrollment variability by income group (box plot)

Reactive callbacks dynamically update the relevant charts
and summary indicators when users change their selections.

Geographic region, income group, and year-range selections
update the KPIs and all five visualizations.

The education level selector updates the choropleth map,
scatter plot, and box plot. The trend chart, grouped bar
chart, and KPI cards retain both education levels for
comparison.

Empty datasets and insufficient observations are handled
without crashing the application.

## 8. Key Analytical Findings

### Enrollment Inequality

| Income Group | Secondary Enrollment | Tertiary Enrollment |
|---|---:|---:|
| Low income | 32.95% | 6.02% |
| Lower middle income | 59.67% | 16.92% |
| Upper middle income | 86.96% | 39.96% |
| High income | 102.92% | 60.15% |

Average tertiary enrollment in high-income economies is
approximately ten times that of low-income economies.

The difference between these groups is approximately
54.13 percentage points.

### Economic Development and Education

The Pearson correlation between log-transformed GDP per
capita and tertiary enrollment is approximately 0.67,
based on 3,034 valid country-year observations.

This indicates a positive association, but does not
establish a causal relationship.

## 9. Repository Structure

```text
global-education-inequality/
├── Global_Education_Inequality.ipynb
├── Global_Education_Poster.pdf
├── app.py
├── global_education.db
├── requirements.txt
├── countries_backup.csv
├── indicators_backup.csv
├── README.md
├── .gitignore
├── assets/
│   └── style.css
└── screenshots/
    ├── dashboard_overview.png
    ├── dashboard_map.png
    ├── dashboard_analysis.png
    └── dashboard_filtered.png
```

## 10. Installation and Local Execution

The standalone dashboard was successfully tested on macOS
using Python 3.12.16 in an isolated Conda environment.

### Step 1: Clone the Repository

```bash
git clone https://github.com/yel98404-beep/global-education-inequality.git
cd global-education-inequality
```

### Step 2: Create a Python Environment

```bash
conda create -n education-dashboard python=3.12 -y
conda activate education-dashboard
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Run the Dashboard

```bash
python app.py
```

### Step 5: Open the Dashboard

Open the following address in a web browser:

http://127.0.0.1:8050

Keep the terminal running while using the dashboard.

To stop the application, press Ctrl+C in the terminal.

The included SQLite database allows the standalone
dashboard to run without repeating the API extraction
and data cleaning process.

Alternatively, users can access the deployed dashboard
directly through the public Render URL:

https://global-education-inequality.onrender.com/

## 11. Dashboard Screenshots

### Dashboard Overview

![Dashboard Overview](screenshots/dashboard_overview.png)

### Geographic Enrollment Distribution

![Geographic Distribution](screenshots/dashboard_map.png)

### Economic Relationships and Enrollment Variability

![Economic Analysis](screenshots/dashboard_analysis.png)

### Interactive Filtering

![Interactive Filtering](screenshots/dashboard_filtered.png)

## 12. Testing and Validation

The following components were validated during development:

- API response processing
- Dataset integrity
- SQLite database persistence
- SQL query functionality
- KPI calculations
- Combined filter selections
- Empty-data handling
- Callback registration
- CSS stylesheet availability
- Standalone application initialization
- Local browser access
- Successful Render cloud deployment
- Public dashboard access
- Cloud-based year-range filtering
- Cloud-based KPI updates

## 13. Limitations

- Missing observations vary across indicators, economies,
  and years.
- Income groups reflect the metadata retrieved from the
  World Bank rather than historical annual classifications.
- Group averages are unweighted country-year averages,
  not population-weighted global estimates.
- Gross enrollment rates may exceed 100 percent.
- Enrollment gaps do not directly measure educational
  transition or completion rates.
- Observed economic relationships are associative,
  not causal.
- The free Render instance may spin down after periods
  of inactivity, resulting in a longer initial loading time.
- The deployed application uses a prepared SQLite database
  rather than automatically refreshing data from the API.

## 14. Cloud Deployment

The standalone Dash application was successfully deployed
to Render using the public GitHub repository.

The deployment allows users to access the interactive
dashboard without installing Python, downloading the
project files, or running a local server.

### Deployment Configuration

| Configuration | Value |
|---|---|
| Hosting platform | Render |
| Runtime | Python 3.12.12 |
| Region | Ohio (US East) |
| Instance type | Free |
| CPU | 0.1 CPU |
| Memory | 512 MB RAM |
| Database | SQLite |
| Web server | Gunicorn |
| Git branch | main |

### Build Command

```bash
pip install -r requirements.txt
```

### Start Command

```bash
gunicorn app:server --bind 0.0.0.0:$PORT --workers 1 --timeout 120
```

### Environment Variable

```text
PYTHON_VERSION=3.12.12
```

### Live Dashboard

https://global-education-inequality.onrender.com/

The cloud deployment was successfully completed on
December 10, 2026.

Public dashboard access, year-range filtering, and
corresponding KPI updates were verified.

The cloud deployment improves accessibility and allows
educators, researchers, policymakers, and other users
to explore educational inequality directly through
a web browser.

The free hosting instance may require additional time
to restart after periods of inactivity.

## 15. Project Repository

https://github.com/yel98404-beep/global-education-inequality

### Project Resources

- [Live Interactive Dashboard](https://global-education-inequality.onrender.com/)
- [Google Colab Notebook](https://colab.research.google.com/drive/1fENYNK013LRVEPQMpdCvkC1__rAn4_yt?usp=sharing)
- [Digital Poster](Global_Education_Poster.pdf)

Developed as the final project for HUDM 5001,
Teachers College, Columbia University.
