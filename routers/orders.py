
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
import models
from telegram_notify import send_order_notification

router = APIRouter(prefix="/orders", tags=["Orders"])


class OrderItemInput(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)


class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=7, max_length=30)
    address: str = Field(min_length=3, max_length=300)
    items: list[OrderItemInput] = Field(min_length=1)


@router.get("/")
def get_orders(db: Session = Depends(get_db)):
    return (
        db.query(models.Order)
        .order_by(models.Order.id.desc())
        .all()
    )


@router.get("/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = (
        db.query(models.Order)
        .filter(models.Order.id == order_id)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Buyurtma topilmadi"
        )

    return order


@router.post("/")
async def create_order(
    data: OrderCreate,
    db: Session = Depends(get_db)
):
    quantities = {}

    for item in data.items:
        quantities[item.product_id] = (
            quantities.get(item.product_id, 0) + item.quantity
        )

    order_products = []
    total_price = 0

    for product_id, quantity in quantities.items():
        product = (
            db.query(models.Product)
            .filter(
                models.Product.id == product_id,
                models.Product.is_available == True
            )
            .first()
        )

        if not product:
            raise HTTPException(
                status_code=404,
                detail=f"Mahsulot topilmadi: ID {product_id}"
            )

        total_price += product.price * quantity
        order_products.append((product, quantity))

    try:
        order = models.Order(
            customer_name=data.customer_name.strip(),
            phone=data.phone.strip(),
            address=data.address.strip(),
            total_price=total_price,
            status="new"
        )

        db.add(order)
        db.flush()

        for product, quantity in order_products:
            db.add(
                models.OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    price=product.price
                )
            )

        db.commit()
        db.refresh(order)

    except Exception as error:
        db.rollback()
        print("BUYURTMA BAZA XATOSI:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Buyurtmani bazaga saqlashda xatolik"
        )

    telegram_sent = await send_order_notification(
        order,
        order_products
    )

    return {
        "success": True,
        "message": "Buyurtma qabul qilindi!",
        "order_id": order.id,
        "total_price": order.total_price,
        "status": order.status,
        "telegram_sent": telegram_sent
    }


@router.put("/{order_id}/status")
def update_order_status(
    order_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    allowed_statuses = [
        "new",
        "preparing",
        "delivering",
        "completed",
        "cancelled"
    ]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Buyurtma holati noto'g'ri"
        )

    order = (
        db.query(models.Order)
        .filter(models.Order.id == order_id)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Buyurtma topilmadi"
        )

    order.status = status
    db.commit()
    db.refresh(order)

    return order


@router.delete("/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    order = (
        db.query(models.Order)
        .filter(models.Order.id == order_id)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Buyurtma topilmadi"
        )

    db.delete(order)
    db.commit()

    return {
        "success": True,
        "message": "Buyurtma o'chirildi"
    }
