from flask import render_template, redirect, flash, request, abort
from forms import RegisterForm, ProductForm, LoginForm, AskForm
from models import Product, Comment, User, CartItem, Wishlist, Cart
from ext import app, db, client
from flask_login import login_user, logout_user, login_required, current_user
import os
import time


@app.route("/")
def home():
    # products = Product.query.filter(Product.price > 200, Product.name == "Product 1").all()
    products = Product.query.all()
    return render_template("main.html", products=products)


@app.route('/ask', methods=['GET', 'POST'])
def ai_page():
    form = AskForm()
    answer = None

    if form.validate_on_submit():
        question = form.question.data

        try:
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": question,
                    }
                ],
                model="llama-3.3-70b-versatile",
            )

            answer = chat_completion.choices[0].message.content

        except Exception as e:
            answer = f"შეცდომა: {str(e)}"

    return render_template('ask_ai.html', form=form, answer=answer)


@app.route("/register", methods=["POST", "GET"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        new_user = User(username=form.username.data, password=form.password.data)

        db.session.add(new_user)
        db.session.commit()

        flash("User successfully registered", "success")
        login_user(new_user)
        return redirect("/")

    return render_template("register.html", form=form)


@app.route("/login", methods=["POST", "GET"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter(User.username == form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)

            flash("You have successfully logged in", "success")
            return redirect("/")

    return render_template("login.html", form=form)


@app.route("/logout")
def logout():
    logout_user()

    flash("You have logged out", "info")
    return redirect("/")


@app.route("/create_product", methods=["GET", "POST"])
@login_required
def create_product():
    product_form = ProductForm()
    if product_form.validate_on_submit():
        new_product = Product(name=product_form.name.data, price=product_form.price.data)

        image = product_form.img.data
        img_location = os.path.join(app.root_path, "static", "images", image.filename)
        image.save(img_location)

        new_product.img = image.filename
        db.session.add(new_product)
        db.session.commit()

        flash("Product successfully created", "success")
        return redirect("/")

    return render_template("create_product.html", form=product_form)


@app.route("/edit_product/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):
    product = Product.query.get(product_id)
    form = ProductForm(name=product.name, price=product.price)
    if form.validate_on_submit():
        product.name = form.name.data
        product.price = form.price.data

        db.session.commit()
        flash("Product successfully updated", "success")
        return redirect("/")

    return render_template("create_product.html", form=form)


@app.route("/delete_product/<int:product_id>")
def delete_product(product_id):
    product = Product.query.get(product_id)

    db.session.delete(product)
    db.session.commit()

    flash("Product successfully deleted", "danger")
    return redirect("/")


@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    user_cart = current_user.cart

    if not user_cart:
        user_cart = Cart(user_id=current_user.id)
        db.session.add(user_cart)
        db.session.commit()

    cart_item = CartItem.query.filter_by(
        cart_id=user_cart.id,
        product_id=product_id
    ).first()

    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = CartItem(
            cart_id=user_cart.id,
            product_id=product_id,
            quantity=1
        )
        db.session.add(cart_item)

    db.session.commit()
    flash("Product successfully added to cart", "success")
    return redirect(request.referrer)


@app.route("/delete-from-cart/<int:cart_item_id>", methods=["POST"])
@login_required
def remove_from_cart(cart_item_id):
    cart_item = CartItem.query.get(cart_item_id)
    db.session.delete(cart_item)
    db.session.commit()
    flash("Product removed from cart", "danger")
    return redirect(request.referrer)


@app.route("/cart")
@login_required
def cart():
    # discount_codes = ["DISCOUNT10", "SUMMERSALE", "FREESHIP"]
    cart_items = CartItem.query.join(Cart).filter(
        Cart.user_id == current_user.id
    ).all()
    products_in_cart = [item.product for item in cart_items]
    quantity = len(products_in_cart)
    each_product_quantity = {item.product.id: item.quantity for item in cart_items}
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    return render_template("cart.html", cart_items=products_in_cart, total=cart_items, quantity=quantity,
                           total_price=total_price, each_product_quantity=each_product_quantity)


@app.route("/update-cart-item/<int:item_id>", methods=["POST"])
@login_required
def update_cart_item(item_id):
    action = request.form.get("action")

    cart_item = CartItem.query.get_or_404(item_id)

    if cart_item.carts.user_id != current_user.id:
        abort(403)

    if action == "increase":
        cart_item.quantity += 1

    elif action == "decrease":
        cart_item.quantity -= 1
        if cart_item.quantity <= 0:
            db.session.delete(cart_item)
            db.session.commit()
            return redirect("/cart")

    db.session.commit()
    return redirect("/cart")


@app.route("/add-to-wishlist/<int:product_id>", methods=["POST"])
@login_required
def add_to_wishlist(product_id):
    exists = Wishlist.query.filter_by(
        user_id=current_user.id,
        product_id=product_id
    ).first()

    if not exists:
        wishlist_item = Wishlist(
            user_id=current_user.id,
            product_id=product_id
        )
        db.session.add(wishlist_item)
        db.session.commit()
        flash("Product successfully added to wishlist", "success")
    else:
        flash("Product is already in your wishlist", "info")

    return redirect(request.referrer)


@app.route("/wishlist")
@login_required
def wishlist():
    wishlist_items = Wishlist.query.filter_by(user_id=current_user.id).all()
    products = [item.product for item in wishlist_items]
    return render_template("wishlist.html", wishlist_items=products)


@app.route("/delete-from-wishlist/<int:product_id>", methods=["POST"])
@login_required
def remove_from_wishlist(product_id):
    wishlist_item = Wishlist.query.filter_by(
        user_id=current_user.id,
        product_id=product_id
    ).first()
    if wishlist_item:
        db.session.delete(wishlist_item)
        db.session.commit()
        flash("Product removed from wishlist", "danger")
    return redirect(request.referrer)


@app.route("/detailed/<int:product_id>")
def detailed(product_id):
    product = Product.query.get(product_id)
    comments = Comment.query.filter(Comment.product_id == product.id).all()
    return render_template("detailed.html", product=product, comments=comments)

# @app.route("/profiles/<int:profile_id>")
# def profile(profile_id):
#     return render_template("profile.html", user=profiles[profile_id])


# @app.route("/contact")
# def contact():
#     return render_template("contact.html")
