from typing import Optional
from fastapi import FastAPI
from pydantic import BaseModel
import connection as database

app = FastAPI(title="Product API - MySQL", version="1.0.0")


class ProductCreate(BaseModel):
    name: str
    price: int


class ProductUpdate(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    price: Optional[int] = None


@app.get("/")
def home():
    return {"home": "api has been started successfully"}


# Badha products + optional name search
@app.get("/product")
def get_products(name: Optional[str] = None):
    cursor = database.connect.cursor(dictionary=True)
    if name:
        sql = "select id,name,price from product_2 where name like %s order by id asc"
        cursor.execute(sql, (f"%{name}%",))
    else:
        sql = "select id,name,price from product_2 order by id asc"
        cursor.execute(sql)

    rows = cursor.fetchall()
    cursor.close()
    return rows


# Single product ni price
@app.get("/product/{id}/price")
def get_price(id: int):
    sql = "select price from product_2 where id = %s"
    cursor = database.connect.cursor(dictionary=True)
    cursor.execute(sql, [id])
    table = cursor.fetchall()
    cursor.close()

    if len(table) == 0:
        return {"error": "Product not found", "price": 0}
    return {"id": id, "price": table[0]["price"]}


# Navo product add karva (JSON body ya query params)
@app.post("/product")
def add_product(
    product: Optional[ProductCreate] = None,
    name: Optional[str] = None,
    price: Optional[int] = None,
):
    prod_name = product.name if product else name
    prod_price = product.price if product else price

    if not prod_name or prod_price is None:
        return {
            "error": "Missing required fields: 'name' and 'price' must be provided"
        }

    sql = "insert into product_2 (name,price) values (%s,%s)"
    values = [prod_name, prod_price]

    cursor = database.connect.cursor()
    cursor.execute(sql, values)
    database.connect.commit()
    new_id = cursor.lastrowid
    cursor.close()

    return {
        "message": "product inserted",
        "product": {
            "id": new_id,
            "name": prod_name,
            "price": prod_price,
        },
    }


# Product update karva (JSON body ya query params)
@app.put("/product")
def update_product(
    product: Optional[ProductUpdate] = None,
    id: Optional[int] = None,
    name: Optional[str] = None,
    price: Optional[int] = None,
):
    prod_id = product.id if product else id
    prod_name = product.name if product else name
    prod_price = product.price if product else price

    if prod_id is None or not prod_name or prod_price is None:
        return {
            "error": "Missing required fields: 'id', 'name' and 'price' must be provided"
        }

    sql = "update product_2 set name=%s,price=%s where id=%s"
    values = [prod_name, prod_price, prod_id]

    cursor = database.connect.cursor()
    cursor.execute(sql, values)
    database.connect.commit()
    affected = cursor.rowcount
    cursor.close()

    if affected != 0:
        return {"message": "product updated"}
    return {"message": "Product not found"}


# Product delete karva
@app.delete("/product")
def delete_product(id: Optional[int] = None):
    if id is None:
        return {"error": "Missing required field: 'id' must be provided"}

    sql = "delete from product_2 where id=%s"
    values = [id]

    cursor = database.connect.cursor()
    cursor.execute(sql, values)
    database.connect.commit()
    affected = cursor.rowcount
    cursor.close()

    if affected != 0:
        return {"message": "product deleted"}
    return {"message": "product not found"}