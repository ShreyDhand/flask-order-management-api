# list of orders (sort by date, by ID, by total amount, completed / pending)

from flask import request, jsonify
from models import Order, db

def register_order_routes(app):
    @app.route("/orders", methods=["GET"])
    def show_orders():
        # Retrieve query string parameters
        sort = request.args.get("sort", "date")  # Default to sorting by 'date'
        status = request.args.get("status", "pending")  # Default to 'pending'

        # Build the base query to fetch orders
        statement = db.select(Order)

        # Filter by order status (completed or pending)
        if status == "completed":
            statement = statement.where(Order.status == "completed")
        elif status == "pending":
            statement = statement.where(Order.status == "pending")

        # Apply sorting based on query string parameters
        if sort == "date":
            statement = statement.order_by(Order.date)
        elif sort == "id":
            statement = statement.order_by(Order.id)
        elif sort == "total":
            statement = statement.order_by(Order.total_amount)

        # Execute the query
        orders = db.session.execute(statement).scalars()

        # Return the sorted list of orders as JSON
        return jsonify([order.to_dict() for order in orders])
