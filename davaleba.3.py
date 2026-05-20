products = []


def get_all_products(filters: dict):
    filtered_products = products

    min_price = filters.get("min_price")
    max_price = filters.get("max_price")
    limit = filters.get("limit")
    search = filters.get("search")

    if min_price is not None:
        filtered_products = [
            product for product in filtered_products
            if product["price"] >= min_price
        ]

    if max_price is not None:
        filtered_products = [
            product for product in filtered_products
            if product["price"] <= max_price
        ]

    if search:
        filtered_products = [
            product for product in filtered_products
            if search.lower() in product["name"].lower()
        ]

    if limit is not None:
        filtered_products = filtered_products[:limit]

    return filtered_products


def get_product_by_id(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

    return None


def add_product(new_data: dict, existing_data: list):
    new_product = {
        "id": len(existing_data) + 1,
        "name": new_data["name"],
        "price": float(new_data["price"])
    }

    existing_data.append(new_product)

    return new_product
def validate_product(data):
    errors = []

    name = data.get("name")
    price = data.get("price")

    if not name or name.strip() == "":
        errors.append("Name cannot be empty")

    elif len(name.strip()) < 2:
        errors.append("Name must contain at least 2 characters")

    try:
        price = float(price)

        if price < 0:
            errors.append("Price cannot be negative")

    except (ValueError, TypeError):
        errors.append("Price must be a number")

    return errors


def validate_filters(args):
    errors = []

    min_price = args.get("min_price")
    max_price = args.get("max_price")

    try:
        if min_price is not None:
            min_price = float(min_price)

        if max_price is not None:
            max_price = float(max_price)

        if (
            min_price is not None and
            max_price is not None and
            min_price > max_price
        ):
            errors.append(
                "min_price must be less than or equal to max_price"
            )

    except ValueError:
        errors.append("Prices must be numbers")

    return errors
from flask import request, jsonify

from services.product_service import (
    get_all_products,
    get_product_by_id,
    add_product,
    products
)

from validators.product_validator import (
    validate_product,
    validate_filters
)
@app.route("/products")
def get_products():
    errors = validate_filters(request.args)

    if errors:
        return jsonify({"errors": errors}), 400

    filters = {
        "min_price": float(request.args.get("min_price"))
        if request.args.get("min_price") else None,

        "max_price": float(request.args.get("max_price"))
        if request.args.get("max_price") else None,

        "limit": int(request.args.get("limit"))
        if request.args.get("limit") else None,

        "search": request.args.get("search")
    }

    result = get_all_products(filters)

    return jsonify(result), 200
@app.route("/products/<int:product_id>")
def get_product(product_id):
    product = get_product_by_id(product_id)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    return jsonify(product), 200
@app.route("/products", methods=["POST"])
def create_product():
    data = request.json

    errors = validate_product(data)

    if errors:
        return jsonify({"errors": errors}), 400

    new_product = add_product(data, products)

    return jsonify(new_product), 201
