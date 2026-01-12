from ext import db, app
from models import Product, Comment, User, Wishlist, CartItem, Cart

products = [
    {"name": "Product 1", "price": 100, "img": "rabbit.jpg"},
    {"name": "Product 2", "price": 250, "img": "puppy.jpg"},
    {"name": "Product 3", "price": 300, "img": "cat.jpg"},
    {"name": "Product 4", "price": 150, "img": "parrot.jpg"},
]

with app.app_context():

    db.drop_all()
    db.create_all()

    admin = User(username="admin", password="adminpass", role="Admin")
    def_user = User(username="user", password="userpass")
    db.session.add(admin)
    db.session.add(def_user)
    db.session.commit()

    for p in products:
        new_product = Product(name=p["name"], price=p["price"], img=p["img"])
        db.session.add(new_product)
    db.session.commit()

