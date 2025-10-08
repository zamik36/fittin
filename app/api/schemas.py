"""
Pydantic schemas for API request/response validation.
"""
from datetime import datetime, timezone
from typing import Optional, List, Dict
from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str
    username: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class CategoryBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    parent_id: Optional[int] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryInProductResponse(CategoryBase):
    id: int

    model_config = {"from_attributes": True}


class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime
    children: List['CategoryResponse'] = []
    
    model_config = {"from_attributes": True}


class ProductCharacteristicResponse(BaseModel):
    key: str
    value: str
    
    model_config = {"from_attributes": True}


class ProductBase(BaseModel):
    name: str
    description: str
    price: float = Field(..., gt=0)
    category_id: int
    stock_quantity: int = Field(default=0, ge=0)
    is_active: bool = True


class ProductCreate(ProductBase):
    slug: str
    characteristics: Optional[Dict[str, str]] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: int
    slug: str
    category: Optional[CategoryInProductResponse] = None
    characteristics: List[ProductCharacteristicResponse] = []
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    id: int
    name: str
    slug: str
    price: float
    image_url: Optional[str] = None
    is_active: bool
    stock_quantity: int
    
    model_config = {"from_attributes": True}


class ProductFilter(BaseModel):
    category_id: Optional[int] = None
    min_price: Optional[float] = Field(None, ge=0)
    max_price: Optional[float] = Field(None, ge=0)
    search: Optional[str] = None
    sort_by: str = Field(default="created_at", pattern="^(price|name|created_at)$")
    sort_desc: bool = True
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    
    @field_validator('max_price')
    @classmethod
    def validate_price_range(cls, v, info):
        if v is not None and info.data.get('min_price') is not None:
            if v < info.data['min_price']:
                raise ValueError('max_price must be greater than min_price')
        return v


class PaginatedResponse(BaseModel):
    items: List[ProductListResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class CartItemAdd(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=0)


class CartItemResponse(BaseModel):
    product_id: int
    product_name: str
    price: float
    quantity: int
    subtotal: float


class CartResponse(BaseModel):
    items: List[CartItemResponse]
    total: float
    items_count: int


class OrderCreate(BaseModel):
    delivery_address: str = Field(..., min_length=10)
    delivery_city: str = Field(..., min_length=2)
    delivery_postal_code: str = Field(..., min_length=5)
    delivery_country: str = "Russia"
    contact_phone: str = Field(..., pattern=r"^\+?[0-9]{10,15}$")
    contact_email: EmailStr
    customer_notes: Optional[str] = None


class OrderItemResponse(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    price_at_purchase: float
    subtotal: float


class OrderResponse(BaseModel):
    id: int
    order_number: str
    total_amount: float
    status: str
    payment_status: str
    payment_url: Optional[str] = None
    delivery_address: str
    delivery_city: str
    items: List[OrderItemResponse] = []
    created_at: datetime
    
    model_config = {"from_attributes": True}


class RecommendationResponse(BaseModel):
    products: List[ProductListResponse]
    strategy: str


class AssistantQuery(BaseModel):
    question: str = Field(..., min_length=5, max_length=500)
    context: Optional[Dict] = None


class AssistantResponse(BaseModel):
    answer: str
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ProductDescriptionGenerate(BaseModel):
    product_name: str
    category: str
    characteristics: Dict[str, str]


class AddressSuggestion(BaseModel):
    value: str
    postal_code: Optional[str]
    city: Optional[str]
    street: Optional[str]