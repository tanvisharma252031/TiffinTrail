# TiffinTrail – Food Delivery Order Management and Analytics System

## 1. Project Overview

TiffinTrail is a Python-based Food Delivery Order Management and Analytics System developed for a food-delivery startup operating in Bengaluru.

The system manages customers, restaurants, delivery partners, orders and order items. It also integrates historical weather data using the Open-Meteo API and performs business analytics to understand customer purchasing behaviour.

The project uses a synthetic dataset representing 25 cloud kitchens and 3,000 food orders across a 30-day period.

## 2. Problem Statement

Food-delivery businesses handle large amounts of customer, restaurant and order information. Managing these records manually makes it difficult to track transactions, understand customer behaviour and analyse delivery-related factors.

TiffinTrail addresses these challenges through a Python-based system with database management, ETL processing, weather integration and business analytics.

## 3. Objectives

- Manage customer, restaurant and delivery partner records.
- Store and manage food orders and order items.
- Maintain customer loyalty points through transactions.
- Perform ETL operations to extract and clean order data.
- Integrate historical weather information using Open-Meteo.
- Calculate the repeat-customer rate.
- Identify the top 10 customers by lifetime spending.
- Test transaction handling and database operations.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| SQLite | Database management |
| SQL | Data storage and querying |
| Pandas | Data cleaning and analysis |
| Faker | Synthetic data generation |
| Open-Meteo API | Historical weather data |
| Pytest | Automated testing |
| Flake8 | Code quality checking |

## 5. Database Entities

The system uses the following main entities:

- **Customer:** Stores customer details and loyalty points.
- **Restaurant:** Stores cloud kitchen information.
- **DeliveryPartner:** Stores delivery partner details.
- **Orders:** Stores order information and transaction status.
- **OrderItem:** Stores individual items included in each order.
- **Delivery:** Stores delivery-related information.
- **Weather:** Stores weather information associated with orders.

## 6. Project Features

### A. Order Management
- Create and manage customer records.
- Manage restaurant and delivery partner information.
- Place food orders.
- Calculate order totals.
- Update customer loyalty points.
- Use database transactions to maintain data consistency.

### B. ETL Pipeline
The ETL pipeline performs three main operations:

1. **Extract:** Retrieves order records from the database.
2. **Transform:** Cleans records and removes duplicate entries.
3. **Load:** Processes the cleaned data for further analysis.

### C. Weather Integration
The project integrates historical weather data from the Open-Meteo API.

Weather attributes include:
- Temperature
- Precipitation
- Weather code

Weather information is matched with orders using their date and time.

### D. Business Analytics

The project answers two important business questions:

1. What percentage of customers are repeat customers?
2. Who are the top 10 customers based on lifetime spending?

The analytics are implemented in a separate `analytics.py` file and can be executed whenever required.

## 7. Project Structure

```text
TiffinTrail/
│
├── database/
│   ├── schema.sql
│   └── tiffintrail.db
│
├── src/
│   ├── database.py
│   ├── services.py
│   └── main.py
│
├── etl/
│   ├── pipeline.py
│   └── weather.py
│
├── tests/
│   └── test_orders.py
│
├── seed.py
├── analytics.py
├── README.md
└── .gitignore
```

## 8. How to Run the Project

### Step 1: Clone the repository

```bash
git clone https://github.com/tanvisharma252031/TiffinTrail.git
cd TiffinTrail
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Mac/Linux:**
```bash
source venv/bin/activate
```

### Step 3: Install dependencies

Install the packages used by the project:

```bash
pip install pandas Faker requests pytest flake8
```

### Step 4: Initialize the database

```bash
python -m src.database
```

### Step 5: Generate synthetic data

```bash
python seed.py
```

### Step 6: Run the ETL pipeline

```bash
python -m etl.pipeline
```

### Step 7: Run weather integration

```bash
python -m etl.weather
```

### Step 8: Run business analytics

```bash
python analytics.py
```

### Step 9: Run automated tests

```bash
python -m pytest tests/ -v
```

### Step 10: Check code quality

```bash
python -m flake8 src etl tests seed.py
```

## 9. Final Execution Results

The following results were obtained during the final project verification.

| Metric | Result |
|---|---:|
| Customers | 250 |
| Restaurants | 25 |
| Delivery Partners | 30 |
| Orders | 3,000 |
| Order Items | 6,003 |
| Delivery Records | 3,000 |
| Orders Extracted | 3,000 |
| Orders Cleaned | 3,000 |
| Weather Matches | 3,000 |
| Missing Weather Records | 0 |
| Automated Tests Passed | 4/4 |

### Business Analytics Results

**Repeat Customer Analysis**

- Customers who placed orders: 250
- Repeat customers: 250
- Repeat-customer rate: 100%

**Top 10 Customers by Lifetime Spend**

| Customer | Lifetime Spend |
|---|---:|
| Shravya Savant | ₹10,530 |
| Reyansh Mutti | ₹10,520 |
| Vansha Thakkar | ₹10,220 |
| Pallavi Malhotra | ₹10,180 |
| Kamala Biswas | ₹10,160 |
| Nathaniel Sami | ₹9,680 |
| Januja Sankar | ₹9,040 |
| Simon Tata | ₹8,980 |
| Yash Pingle | ₹8,900 |
| Ayushman Chander | ₹8,880 |

*Note: The repeat-customer rate represents the generated synthetic dataset and is not a real-world industry benchmark.*

## 10. Testing and Validation

The project was tested using Pytest.

The following four tests passed:

1. Customer creation.
2. Order and loyalty transaction.
3. Transaction rollback.
4. Duplicate phone rejection.

Additional validation:
- Flake8 code quality check completed without reported issues.
- SQLite integrity check returned `ok`.
- Foreign key check returned no errors.
- Weather integration successfully matched all 3,000 orders.

## 11. Conclusion

TiffinTrail demonstrates how Python, SQLite, SQL, Pandas and API integration can be used to develop a food-delivery order management and analytics system.

The project successfully implements database operations, transactional order management, ETL processing, historical weather integration and customer analytics.

It provides useful insights into customer purchasing patterns and demonstrates the practical application of Python programming and relational database concepts.

## 12. Repository

GitHub: https://github.com/tanvisharma252031/TiffinTrail
