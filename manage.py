from db import db  # Import db object from db.py
from models import Category, Product, Customer, Order, ProductOrder  # Import your models
from app import app 
from sqlalchemy import select, func
import csv
from datetime import datetime as dt
from datetime import timedelta
import random
from random import randint
def create():
    with app.app_context():  #app context is active
        db.create_all()

def drop():
    with app.app_context():  #app context is active
        db.drop_all()  

# Add customers from CSV
def add_customers():
    with app.app_context():  # Ensure app context is active
        with open("customers (3).csv", "r") as file:
            csv_reader = csv.DictReader(file)

            for row in csv_reader:
                # Create a new customer object and add to session
                customer = Customer(name=row['name'], phone=row['phone'])
                db.session.add(customer)

            db.session.commit()  # Commit the session to save all customers
            print("Customers added ")

def add_products():
    with app.app_context():  # Ensure app context is active
        with open("products (3).csv", "r") as file:
            csv_reader = csv.DictReader(file)

            for row in csv_reader:
                # Get or create the Category object
                category_name = row['category']
                category = Category.query.filter_by(name=category_name).first() 

                if not category:
                    # If category doesn't exist, create it
                    category = Category(name=category_name)
                    db.session.add(category)  # Add category
                    db.session.flush()  

                # Create the Product object and associate it with the category
                product = Product(
                    name=row['name'],
                    price=float(row['price']),
                    inventory=int(row['available']),
                    category_id=category.id  # Associate product with the category
                )
                db.session.add(product)

            db.session.commit()  # Commit the session to save all products
            print("Products and Categories added ")


def create_orders(orders=5):
    for i in range(orders):
        #Get a random customer
        random_customer = db.session.execute(select(Customer).order_by(func.random()).limit(1)).scalar()

        #Get Random 'created' date
        create = dt.now() - timedelta(days=random.randint(1, 3), hours=random.randint(0, 15), minutes=random.randint(0, 30))

        #Create a new Order for that customer
        order = Order(customer_id=random_customer.id, amount=0, created=create)
        db.session.add(order)
        db.session.commit()

        total_amount = 0

        #Gets a random number of products (between 4 and 6) from the database 
        num_prods = random.randint(4, 6)
        random_prods = db.session.execute(select(Product).order_by(func.random()).limit(num_prods)).scalars()
        for  prod in random_prods:
            #Get random quantity
            q = random.randint(1,10)

            product_order = ProductOrder(product_id=prod.id, order_id=order.id, quantity=q)
            db.session.add(product_order)

            #Now we have products we can get the actual amount:
            total_amount += prod.price * q
        #Add the total amount to the order table
        order.amount = total_amount
        db.session.commit()

        print(f"Order ID {order.id} created for Customer {random_customer.name} with {num_prods} products. Total Amount: {total_amount:.2f}")



if __name__ == "__main__":
    with app.app_context():
        create_orders(5) 