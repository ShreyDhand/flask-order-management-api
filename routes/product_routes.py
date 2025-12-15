#list of products (sort by inventory, name, price)

from flask import request, jsonify, render_template
from models import Product, db

def register_product_routes(app):
    @app.route("/products")
    def show_products():
        # Retrieve query string parameters using request.args.get()
        sort = request.args.get("sort")  # Gets the value of 'sort' (e.g., 'name' or 'price')
        price_order = request.args.get("price", "asc")  # Default to "asc" if no price is given

        # Build the query to fetch products
        statement = db.select(Product)

        # Apply sorting based on query string parameters
        if sort == "name":
            statement = statement.order_by(Product.name)
        elif sort == "price":
            if price_order == "desc":
                statement = statement.order_by(Product.price.desc())  # Descending order
            else:
                statement = statement.order_by(Product.price)  # Ascending order
        elif sort == "inventory":
            statement = statement.order_by(Product.inventory)

        # Execute the query
        products = db.session.execute(statement).scalars()

        # Return the sorted list of products (e.g., in an HTML template)
        return render_template("products.html", data=products)
