from flask import Blueprint, jsonify, request
from db import db
from models import Product, Order, Customer, ProductOrder, Category
from sqlalchemy import select
#A Blueprint is like a "mini-Flask" application. Once a blueprint is created, you can create routes using @api_bp.route. 
api_bp = Blueprint("api", __name__)

# route to display list of products (remember: from models import Product)
@api_bp.route("/products")
def get_products():
    all_products = db.select(Product)
    result = db.session.execute(all_products)
    products = result.scalars().all()
    #gets to_dict method from models and lists them all
    return jsonify([product.to_dict() for product in products])

# display a single product
@api_bp.route("/products/<int:id>", methods=["GET"])
def one_product(id):
    one_product = Product.query.get(id)
    
    if not one_product:
        return jsonify({"message": "ID not found"}), 404
    else:
        return jsonify(one_product.to_dict())

# display a list of orders:
@api_bp.route("/orders")
def get_orders():
    all_orders = db.select(Order)
    result = db.session.execute(all_orders)  
    orders = result.scalars().all() 
    return jsonify([order.to_dict() for order in orders])

@api_bp.route("/orders/<int:id>")
def one_order(id):
    one_order = Order.query.get(id)
    if not one_order:
        return jsonify({"message": "ID not found"}), 404
    else:
        return jsonify(one_order.to_dict())

# update product inventory or price
@api_bp.route("/products/<string:name>", methods=["PUT"])
def update_product(name):
    stmt = select(Product).filter_by(name=name)
    result = db.session.execute(stmt)
    product = result.scalars().first()  # Get the first matching product or None

    if not product:
        return jsonify({"message": "Product not found"}), 404
    
    # Get data from the JSON payload in the PUT request
    data = request.json
    if not data:
        return jsonify({"message": "Invalid JSON"}), 400

    if "price" in data:
        price = data["price"]
        if not isinstance(price, (float, int)) or price <= 0:
            return jsonify({"message": "Price must be a strictly positive float"}), 400
        product.price = price

    if "inventory" in data:
        inventory = data["inventory"]
        if not isinstance(inventory, int) or inventory <= 0:
            return jsonify({"message": "Inventory must be a positive number"}), 400
        product.inventory = inventory

    if "category_id" in data:
        product.category_id = data["category_id"]

    # Commit the changes to the database
    db.session.commit()
    # Return the updated product as a JSON response
    return jsonify(product.to_dict()), 200

# Make an api to complete orders and fix isseues with 'not enough inv'
@api_bp.route("/orders/<int:order_id>", methods=["PUT"])
def complete_order(order_id):
    stmt = select(Order).where(Order.id == order_id)
    order = db.session.execute(stmt).scalar()

    if not order:
        return jsonify({"message": "Order not found"}), 404
    
    data = request.json
    if not data:
        return jsonify({"message": "Invalid JSON"}), 400

    strategy = data.get("strategy")

    if not strategy:
        return jsonify({"message": "Invalid JSON"}), 400

    order_completed = False  # Use this to track if an order should be complete 

    # Loop through all items in the order
    for item in order.items:
        product = item.product

        if product.inventory < item.quantity:
            if strategy == "ignore":
                # If ignore and not enough stock order remains pending and move on 
                continue

            if strategy == "adjust":
                # If adjust, make all quantities match inventory
                item.quantity = product.inventory
                order_completed = True  # make completed ture

            if strategy == "delete":
                # If delete, remove product from the order
                db.session.delete(item)
                order_completed = True  # make completed true 
        else:
            # If there is enough stock
            if strategy == "ignore":
                # If If there is enough stock and strat is ignore the order is complete 
                order_completed = True 

    # Complete the order if order_complete is true 
    if order_completed:
        # Call the complete method to complete 
        order.complete(strategy)

        return jsonify(order.to_dict()), 200


#Create a new order uding POST
@api_bp.route("/orders", methods=["POST"])
def create_order():
    data = request.json
    if not data or "customer_phone" not in data or "items" not in data:
        return jsonify({"message": "Invalid request: Missing required data."}), 400
    
    # Find the customer by phone number
    stmt = select(Customer).where(Customer.phone == data["customer_phone"])
    result = db.session.execute(stmt)
    customer = result.scalar()

    if not customer:
        return jsonify({"message": "Customer not found"}), 400
    
    #create the new order
    new_order = Order(customer_id=customer.id)
    # Loop through the items in the request
    #the loop is unpacking the tuple into two separate variables: product_name and quantity
    for product_name, quantity in data["items"]: 
        if quantity < 0:
            return jsonify({"message": f"Invalid quantity (must be >=0 )"}), 400
        
        # Find the product by name
        product = Product.query.filter_by(name=product_name).first()
        if not product:
            return jsonify({"message": f"Product {product_name} not found"}), 400
        
        product_order = ProductOrder(order=new_order, product=product, quantity=quantity)
        db.session.add(product_order)

    # Commit the changes to the database
    db.session.add(new_order)
    db.session.commit()

    # The to_dict() method is needed to convert SQLAlchemy objects into a JSON-serializable dictionary format for easy conversion to JSON responses.
    return jsonify(new_order.to_dict()), 201

@api_bp.route("/products", methods=["POST"])
def create_product():
    data = request.json
    if not data or "name" not in data or "price" not in data or "category" not in data:
        return jsonify({"message": "Invalid request: Missing required data."}), 400

    price = float(data["price"])
    if price <= 0:
        return jsonify({"message": "Price must be a positive value."}), 400
    
    inventory = int(data["inventory"])
    if inventory < 0:
        return jsonify({"message": "Inventory must be a positive integer."}), 400
     # Query by category name
    stmt = select(Category).where(Category.name == data["category"]) 
    result = db.session.execute(stmt)
    category = result.scalar()  # Get the first matching category

    if not category:
        #If category does not exist, create a new category
        category = Category(name=data["category"])

        db.session.add(category)
        db.session.commit()

    new_product = Product(
        name=data["name"],
        price=price,
        category_id=category.id,
        inventory=inventory
    )

    db.session.add(new_product)
    db.session.commit()
    #The to_dict() method is needed to convert SQLAlchemy objects into a JSON-serializable dictionary format for easy conversion to JSON responses.
    return jsonify(new_product.to_dict()), 201 