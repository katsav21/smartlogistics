# SmartLogistics - Inventory & Warehouse Management System
A comprehensive Full-Stack logistics solution designed to streamline warehouse operations, track inventory health, and manage financial performance. Built with **Python** and **Django**, this project demonstrates a professional approach to data management and real-time visualization.

## Key Features
* **Interactive Dashboard**: Real-time analytics showing total inventory, low-stock alerts, and cumulative profit.
* **Live Search (AJAX)**: Instant product and location lookup for efficient warehouse navigation.
* **Dynamic Data Visualization**: Integrated **Chart.js** to visualize stock levels and identify urgent restock needs.
* **Automated Invoicing**: Professional PDF invoice generation using **WeasyPrint** for every order.
* **Inventory Logic**: Smart triggers for stock deduction upon shipment and validation to prevent overselling.
* **Internationalization**: Fully localized to English with a clean, modern LTR (Left-to-Right) interface.

## Tech Stack
* **Backend**: Python 3.x, Django Framework
* **Database**: SQLite (Development)
* **Frontend**: Bootstrap 5, JavaScript (ES6), Chart.js
* **PDF Engine**: WeasyPrint

## Installation & Setup
1. **Clone the repository**:
```bash
   git clone https://github.com/katsav21/smartlogistics.git
   cd smartlogistics

2.**Create and activate a virtual environment**:
    python -m venv venv
    # Windows:
    venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate

3.**Install dependencies**:
    pip install -r requirements.txt

4. **Initialize Database**:
    python manage.py migrate

5.**Seed Sample Data (Optional)**:
    Populate the system with professional English sample data:
    python manage.py seed_data

6.**Run Server**:
    python manage.py runserver


## The Motivation
This project was inspired by a close friend who operates a warehouse and was paying significant subscription fees for enterprise inventory platforms. Seeing an opportunity to help, I decided to build a custom, lightweight, and efficient solution tailored to his specific needs,managing stock, tracking profitability, and generating automated invoices. This project represents my transition from theoretical academic studies to building practical, real-world software solutions.
