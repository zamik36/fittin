"""
Database models following 3NF normalization and SOLID principles.
"""
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import (
    Boolean, Column, DateTime, Enum, Float, ForeignKey, 
    Integer, Numeric, String, Table, Text, UniqueConstraint, Index
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import enum


class Base(DeclarativeBase):
    """Base class for all models."""
    pass


cart_items = Table(
    'cart_items',
    Base.metadata,
    Column('id', Integer, primary_key=True),
    Column('cart_id', Integer, ForeignKey('carts.id', ondelete='CASCADE'), nullable=False),
    Column('product_id', Integer, ForeignKey('products.id', ondelete='CASCADE'), nullable=False),
    Column('quantity', Integer, nullable=False, default=1),
    Column('created_at', DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)),
    Column('updated_at', DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)),
    UniqueConstraint('cart_id', 'product_id', name='uq_cart_product'),
    Index('idx_cart_items_cart', 'cart_id'),
    Index('idx_cart_items_product', 'product_id')
)


order_items = Table(
    'order_items',
    Base.metadata,
    Column('id', Integer, primary_key=True),
    Column('order_id', Integer, ForeignKey('orders.id', ondelete='CASCADE'), nullable=False),
    Column('product_id', Integer, ForeignKey('products.id', ondelete='RESTRICT'), nullable=False),
    Column('quantity', Integer, nullable=False),
    Column('price_at_purchase', Numeric(10, 2), nullable=False),
    Column('created_at', DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)),
    Index('idx_order_items_order', 'order_id'),
    Index('idx_order_items_product', 'product_id')
)


product_images = Table(
    'product_images',
    Base.metadata,
    Column('id', Integer, primary_key=True),
    Column('product_id', Integer, ForeignKey('products.id', ondelete='CASCADE'), nullable=False),
    Column('image_url', String(500), nullable=False),
    Column('is_primary', Boolean, default=False),
    Column('order', Integer, default=0),
    Column('created_at', DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)),
    Index('idx_product_images_product', 'product_id'),
    Index('idx_product_images_primary', 'product_id', 'is_primary')
)


class OrderStatus(str, enum.Enum):
    """Order status enumeration."""
    PENDING = "pending"
    PROCESSING = "processing"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PaymentStatus(str, enum.Enum):
    """Payment status enumeration."""
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class User(Base):
    """User model with authentication support."""
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[Optional[str]] = mapped_column(String(100), unique=True, index=True)
    hashed_password: Mapped[Optional[str]] = mapped_column(String(255))
    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # OAuth fields
    oauth_provider: Mapped[Optional[str]] = mapped_column(String(50))
    oauth_id: Mapped[Optional[str]] = mapped_column(String(255))
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    
    # Relationships
    cart: Mapped[Optional["Cart"]] = relationship("Cart", back_populates="user", uselist=False, cascade="all, delete-orphan")
    orders: Mapped[List["Order"]] = relationship("Order", back_populates="user", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_users_oauth', 'oauth_provider', 'oauth_id'),
    )


class Category(Base):
    """Hierarchical category model supporting nested categories."""
    __tablename__ = 'categories'
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(200), unique=True, index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    
    # Self-referential for hierarchy
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey('categories.id', ondelete='CASCADE'))
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationships
    parent: Mapped[Optional["Category"]] = relationship("Category", remote_side=[id], back_populates="children")
    children: Mapped[List["Category"]] = relationship("Category", back_populates="parent", cascade="all, delete-orphan")
    products: Mapped[List["Product"]] = relationship("Product", back_populates="category")
    
    __table_args__ = (
        Index('idx_categories_parent', 'parent_id'),
    )


class Product(Base):
    """Product model with characteristics and pricing."""
    __tablename__ = 'products'
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(300), unique=True, index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, index=True)
    
    # Inventory
    stock_quantity: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    
    # Foreign keys
    category_id: Mapped[int] = mapped_column(ForeignKey('categories.id', ondelete='RESTRICT'), nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationships
    category: Mapped["Category"] = relationship("Category", back_populates="products")
    characteristics: Mapped[List["ProductCharacteristic"]] = relationship("ProductCharacteristic", back_populates="product", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_products_category', 'category_id'),
        Index('idx_products_price', 'price'),
        Index('idx_products_active', 'is_active'),
    )


class ProductCharacteristic(Base):
    """Product characteristics in key-value format (normalized)."""
    __tablename__ = 'product_characteristics'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    key: Mapped[str] = mapped_column(String(100), nullable=False)
    value: Mapped[str] = mapped_column(String(500), nullable=False)
    
    # Relationships
    product: Mapped["Product"] = relationship("Product", back_populates="characteristics")
    
    __table_args__ = (
        Index('idx_characteristics_product', 'product_id'),
        Index('idx_characteristics_key', 'key'),
    )


class Cart(Base):
    """Shopping cart model."""
    __tablename__ = 'carts'
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="cart")
    
    __table_args__ = (
        Index('idx_carts_user', 'user_id'),
    )


class Order(Base):
    """Order model with payment information."""
    __tablename__ = 'orders'
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    order_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'), nullable=False)
    
    # Order details
    total_amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, values_callable=lambda x: [e.value for e in x]), 
        default=OrderStatus.PENDING.value
    )
    
    # Delivery information
    delivery_address: Mapped[str] = mapped_column(Text, nullable=False)
    delivery_city: Mapped[str] = mapped_column(String(100), nullable=False)
    delivery_postal_code: Mapped[str] = mapped_column(String(20), nullable=False)
    delivery_country: Mapped[str] = mapped_column(String(100), default="Russia")
    
    # Contact
    contact_phone: Mapped[str] = mapped_column(String(20), nullable=False)
    contact_email: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Payment
    payment_status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, values_callable=lambda x: [e.value for e in x]),
        default=PaymentStatus.PENDING.value
    )
    payment_id: Mapped[Optional[str]] = mapped_column(String(255))
    payment_url: Mapped[Optional[str]] = mapped_column(String(500))
    
    # Notes
    customer_notes: Mapped[Optional[str]] = mapped_column(Text)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="orders")
    
    __table_args__ = (
        Index('idx_orders_user', 'user_id'),
        Index('idx_orders_status', 'status'),
        Index('idx_orders_created', 'created_at'),
    )


class RecommendationLog(Base):
    """Log for tracking recommendations and their effectiveness."""
    __tablename__ = 'recommendation_logs'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    recommended_product_id: Mapped[int] = mapped_column(ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    strategy: Mapped[str] = mapped_column(String(50), nullable=False)
    score: Mapped[float] = mapped_column(Float)
    was_clicked: Mapped[bool] = mapped_column(Boolean, default=False)
    was_purchased: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    __table_args__ = (
        Index('idx_rec_logs_user', 'user_id'),
        Index('idx_rec_logs_product', 'product_id'),
    )


class ProductView(Base):
    """Track product views for analytics and recommendations."""
    __tablename__ = 'product_views'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    session_id: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    
    __table_args__ = (
        Index('idx_views_user', 'user_id'),
        Index('idx_views_product', 'product_id'),
        Index('idx_views_session', 'session_id'),
    )