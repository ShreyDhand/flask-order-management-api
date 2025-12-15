# Flask Order Management API

A Flask-based order and inventory management system built with SQLAlchemy. This project models products, categories, customers, and orders, and provides both server-rendered HTML pages and REST API endpoints for interacting with the data.

The application simulates a small store backend with inventory-aware order processing and demonstrates backend development concepts such as relational data modeling, business logic enforcement, and API design.

## Features

- Product and category management
- Customer records with order history
- Order creation and completion workflows
- Inventory validation and adjustment strategies
- REST API endpoints for products and orders
- Server-rendered HTML views using Jinja2
- SQLite database using SQLAlchemy ORM

## Tech Stack

- Python
- Flask
- SQLAlchemy
- SQLite
- Jinja2
- CSV-based data seeding

## Project Structure

project/
├── app.py              Flask application entry point  
├── db.py               SQLAlchemy configuration  
├── models.py           ORM models and business logic  
├── manage.py           Database setup and CSV seeding  
├── routes/
│   └── api.py          REST API routes (Blueprint)  
├── templates/          Jinja2 HTML templates  
├── static/
│   └── style.css       Custom CSS styling  
└── instance/
    └── project.db      SQLite database (generated at runtime)

## Database Models

Category  
Represents product groupings.

Product  
Stores product name, price, inventory, and category.

Customer  
Stores customer information and order history.

Order  
Tracks order creation time, completion status, and total amount.

ProductOrder  
Join table representing products within orders and their quantities.

Relationships are defined using SQLAlchemy ORM, including one-to-many and many-to-many associations.

## How to Run

1. Install dependencies  
pip install flask flask-sqlalchemy

2. Initialize the database and seed data  
python manage.py

3. Start the application  
python app.py

4. Open the application in your browser  
http://localhost:8888

## API Endpoints

GET /api/products  
GET /api/products/<id>  
POST /api/products  
PUT /api/products/<name>  

GET /api/orders  
POST /api/orders  
PUT /api/orders/<order_id>  

All API endpoints return JSON responses generated from model serialization methods.

## Business Logic

- Orders cannot be completed if inventory is insufficient
- Multiple strategies exist for handling low inventory:
  - ignore: leave the order pending
  - adjust: reduce quantities to available stock
  - delete: remove unavailable items from the order
- Inventory levels are updated when orders are completed
- Orders are grouped and sorted by status (pending vs completed)

## Use Case

This project demonstrates backend development skills relevant to REST API design, database-backed applications, inventory management workflows, and Flask application structure. It is intended as a learning and portfolio project rather than a production system.

## Author

Built as a backend development and database modeling project using Flask and SQLAlchemy.
