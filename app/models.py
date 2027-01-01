from sqlalchemy import (Column, Integer, String, Text, ForeignKey, Date, DateTime, CheckConstraint, UniqueConstraint, func)
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    hashed_passwoed = Column(String(255), nullable=False)
    role = Column(String(255), default="customer", nullable=False)

    created_at= Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__= (
        CheckConstraint("role IN ('customer', 'adimn')")
    )

class Category(Base):
    __tablename__ ="categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(150), unique=True, nullable=False)

class Product(Base):
    __tablename__= "products"

    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    price = Column(Numeric(12, 2), nullable=False)
    stock_quantity = Column(Integer, default=0, nullable=False)

    created_at= Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    
    __table_args__= (
        CheckConstraint("price >= 0"),
        CheckConstraint("stock_quantity >= 0")
    )

class CartItem(Base):
    __tablename__= "cart_items"

    id = Column(Integer, primary_key=True),
    used_id= Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    product_id= Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity= Column(Integer, nullable=False)

    __table_args__= (
        UniqueConstraint("product_id", "user_id"),
        CheckConstraint("quantity >= 0")
    )

class Order(Base):
    __tablename__= "order"

    id= Column(Integer, primary_key=True)
    user_id= Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    total_amount= Column(Numeric(12, 2), nullable=False)
    status= Column(String(30), default="payment pending", nullable=False)

    created_at= Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint("total_amount >= 0"),
        CheckConstraint(
            "status IN ('pending_payment', 'paid', "
            "'shipped', 'delivered', 'cancelled')"
        ),
    )

class OrderItem(Base):
    __tablename__= "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("order.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("product.id"), nullable=False,)
    unit_price = Column(Numeric(12, 2), nullable=False)
    quantity = Column(Integer, nullable=False)

    created_at= Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint("quantity >= 0"),
        CheckConstraint("unit_price >= 0")
    )

class Payment(Base):
    __tablename__= "payments"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("order.id"), nullable=False, index=True)
    provider = Column(String(30), nullable=False, default="payhere")
    provider_payment_id = Column(String(200), nullable=True)
    amount = Column(String(3), default="LKR", nullable=False)
    status = Column(String(30), default="pending", nullable=False)

    created_at= Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint("provider", "provider_payment_id"),
        CheckConstraint("amount >= 0"),
        CheckConstraint(
            "status IN ('pending', 'paid', 'failed', "
            "'cancelled', 'refunded')"
        )
    )
