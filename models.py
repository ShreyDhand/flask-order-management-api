from sqlalchemy.orm import relationship
from sqlalchemy import String, Integer, DECIMAL, DATETIME, Float, ForeignKey, func
from db import db 

# Product model
class Product(db.Model):
    __tablename__ = "product"

    id = db.Column(Integer, primary_key=True)
    name = db.Column(String)
    price = db.Column(DECIMAL(10, 2))
    inventory = db.Column(Integer, default=0)
    category_id = db.Column(Integer, ForeignKey("categories.id"))  # Foreign key

    category = relationship('Category', back_populates='product')  # Relationship with Category
    orders = relationship('ProductOrder', back_populates='product')  

    def __str__(self):
        return f"name: {self.name}, price: {self.price}, inv: {self.inventory}, category: {self.category}"
    
    # make a json object of all products:
    def to_dict(self):
        return{
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "inventory": self.inventory,
            "category_id": self.category_id
        }

class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(Integer, primary_key=True)
    name = db.Column(String)

    product = relationship("Product", back_populates="category")


class Customer(db.Model):
    __tablename__ = 'customer'
    id = db.Column(Integer, primary_key=True)
    name = db.Column(String)
    phone = db.Column(String, unique=True, nullable=False)

    orders = db.relationship("Order", back_populates="customer")  # Corrected "orders"

    def pending(self):
        pending = []
        for order in self.orders:
            if order.completed is None:
                pending.append(order)

        return sorted(
            pending,
            key=lambda o: o.created
        )

    def completed(self):
        completed = []
        for order in self.orders:
            if order.completed is not None:
                completed.append(order)

        return sorted(
            completed,
            key=lambda o: o.completed,
            reverse=True
        )

    
    def to_json(self):
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "completed_orders": [order.to_dict() for order in self.completed()],
            "pending_orders": [order.to_dict() for order in self.pending()]
        }

class Order(db.Model):
    __tablename__ = 'order'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    created = db.Column(db.DateTime, nullable=False, default=func.now())
    completed = db.Column(db.DateTime, nullable=True, default=None)
    amount = db.Column(db.DECIMAL(6, 2), nullable=True, default=None)

    customer_id = db.Column(db.Integer, db.ForeignKey("customer.id"))
    customer = db.relationship('Customer', back_populates='orders')

    items = db.relationship('ProductOrder', back_populates='order')

    def estimate(self):
        total = 0
        for po in self.items:
            one = po.product.price * po.quantity
            total = total + one
        return total

    def complete(self, strategy=None):
        total = 0
        for item in self.items:
            product = item.product

            # If item is deleted skip inventory check NO ERRORS PLEASEEE
            if item not in self.items:
                continue

            if product.inventory < item.quantity:
                # Only error if the strategy isn't "delete"
                if strategy != "delete":
                    raise ValueError(f"Not enough stock: {product.name}")
        
            # Adjust inventory or delete
            if strategy == "adjust" and product.inventory < item.quantity:
                item.quantity = product.inventory  # Adjust the quantity to match available stock
        
            if strategy == "delete" and product.inventory < item.quantity:
                db.session.delete(item)  # Delete the product from the order
                continue  # Skip further processing for this item

            # Decrease product inventory and calculate cost for non-deleted items
            if strategy != "delete":  # and we dont want to delete inv if the product was deleted 
                product.inventory -= item.quantity
            total += product.price * item.quantity

        self.amount = total  # Update the total amount
        self.completed = db.func.now()  # Mark as completed with current time
        db.session.commit()  # Commit the changes to the database



    def to_dict(self):
        if self.completed is None or not self.completed:
            return{
                "id": self.id,
                "created": self.created.strftime("%a, %d %b %Y %H:%M:%S GMT"),
                "estimated_total": str(self.estimate()),
                "customer": self.customer.name,
                "completed": False,
                "products": [
                                {
                                    "name": item.product.name,
                                    "price": str(item.product.price), 
                                     "quantity": item.quantity,
                                    "inventory": item.product.inventory 
                                }
                                for item in self.items
                           ]
                }
        
        else:
            return{
                "id": self.id,
                "created": self.created.strftime("%a, %d %b %Y %H:%M:%S GMT"),
                "amount": str(self.amount),
                "customer": self.customer.name,
                "completed": True,
                "completed_date": self.completed.strftime("%a, %d %b %Y %H:%M:%S GMT"),
                "products": [
                {
                    "name": item.product.name,
                    "price": str(item.product.price),  
                    "quantity": item.quantity
                }
                for item in self.items  
            ]
            }



class ProductOrder(db.Model):
    __tablename__ = 'ProductOrder'

    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)

    product = db.relationship('Product', back_populates='orders')  
    order = db.relationship('Order', back_populates='items')  

