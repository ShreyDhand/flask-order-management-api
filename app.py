from models import Category, Product, Customer, Order, ProductOrder
from flask import Flask, render_template, redirect, url_for, Blueprint
from pathlib import Path
from db import db 
from datetime import datetime as dt
from datetime import timedelta
from routes.api import api_bp

# Initialize the Flask application
app = Flask(__name__) 
# everytime you make a link with api_bp it automatically sets /api for you, so @aip_bp("test") is actally /api/test
app.register_blueprint(api_bp, url_prefix="/api")


#make flask use sqlite db
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db" #will be used to create an engine
#make flask store the db file in provided path 
app.instance_path = Path("instance").resolve() # path to the folder where the database file (among others) will be looked up

db.init_app(app)


@app.route("/")
def home():
    return render_template("home.html")

# Add the home route with HTML content
@app.route("/products")
def products():
    statement = db.select(Product).order_by(Product.name)
    results = db.session.execute(statement).scalars()
    return render_template("products.html", products=results)

@app.route("/categories")
def categories():
    statement = db.select(Category).order_by(Category.name)
    results = db.session.execute(statement).scalars()
    return render_template("categories.html", categories=results)

@app.route("/customers")
def customers():
    statement = db.select(Customer).order_by(Customer.name)  
    results = db.session.execute(statement).scalars()  
    return render_template("customers.html", customers=results)

@app.route("/categories/<string:name>")
def category_detail(name):
    stmt = db.select(Category).where(Category.name==name)
    # find category with name "name"
    category = db.session.execute(stmt).scalar()
    if category:
        products = category.product
        return render_template("category_detail.html", category=category, products=products)
    else:
        return "category not found"

@app.route("/customers/<int:id>")
def customer_detail(id):
    # find the customer with the ID
    stmt = db.select(Customer).where(Customer.id == id)
    customer = db.session.execute(stmt).scalar()  
    return render_template("customer_detail.html", customer=customer)

@app.route("/products/<int:id>")
def product_detail(id):
    stmt = db.select(Product).where(Product.id == id)
    product = db.session.execute(stmt).scalar()  
    return render_template("product_detail.html", product=product)

@app.route("/orders")
def orders():
    stmt = db.select(Order)
    orders = db.session.execute(stmt).scalars()
    return render_template("orders.html", orders=orders)


@app.route("/orders/<int:order_id>") 
def order_detail(order_id):
    stmt = db.select(Order).where(Order.id == order_id)
    order = db.session.execute(stmt).scalar() 
    return render_template("order_detail.html", order=order)

@app.route("/orders/<int:id>/complete", methods=["POST"])
def complete_order(id):
    stmt = db.select(Order).where(Order.id == id)
    order = db.session.execute(stmt).scalar()

    try:
        order.complete()
        db.session.add(order)
        db.session.commit()
        return redirect(url_for('orders', order_id=order.id))
    except ValueError as e:
        return render_template("error.html", message=f"{e}"), 409

if __name__ == "__main__":
    app.run(debug=True, port=8888)