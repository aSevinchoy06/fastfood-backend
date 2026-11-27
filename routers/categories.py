
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import models

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


@router.get("/")
def get_categories(db: Session = Depends(get_db)):
    return db.query(models.Category).all()


@router.post("/")
def create_category(
    name: str,
    description: str = "",
    image: str = "",
    db: Session = Depends(get_db)
):
    category = models.Category(
        name=name,
        description=description,
        image=image
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return category


@router.put("/{category_id}")
def update_category(
    category_id: int,
    name: str,
    description: str = "",
    image: str = "",
    is_active: bool = True,
    db: Session = Depends(get_db)
):
    category = db.query(models.Category).filter(
        models.Category.id == category_id
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    category.name = name
    category.description = description
    category.image = image
    category.is_active = is_active

    db.commit()
    db.refresh(category)

    return category


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    category = db.query(models.Category).filter(
        models.Category.id == category_id
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    db.delete(category)
    db.commit()

    return {"message": "Category deleted successfully"}
