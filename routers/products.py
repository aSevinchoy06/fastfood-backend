
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import models

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


@router.get("/")
def get_products(db: Session = Depends(get_db)):
    return db.query(models.Product).all()


@router.get("/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


@router.post("/")
def create_product(
    name: str,
    price: float,
    category_id: int,
    description: str = "",
    image: str = "",
    db: Session = Depends(get_db)
):
    if price < 0:
        raise HTTPException(status_code=400, detail="Invalid price")

    category = db.query(models.Category).filter(
        models.Category.id == category_id
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    product = models.Product(
        name=name,
        price=price,
        category_id=category_id,
        description=description,
        image=image
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product


@router.put("/{product_id}")
def update_product(
    product_id: int,
    name: str,
    price: float,
    category_id: int,
    description: str = "",
    image: str = "",
    is_available: bool = True,
    db: Session = Depends(get_db)
):
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if price < 0:
        raise HTTPException(status_code=400, detail="Invalid price")

    category = db.query(models.Category).filter(
        models.Category.id == category_id
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    product.name = name
    product.price = price
    product.category_id = category_id
    product.description = description
    product.image = image
    product.is_available = is_available

    db.commit()
    db.refresh(product)

    return product


@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()

    return {"message": "Product deleted successfully"}
