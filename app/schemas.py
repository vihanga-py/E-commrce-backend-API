from datetime import date, datetime
from typing import Literal
from decimal import Decimal
from pydantic import (BaseModel, EmailStr, ConfigDict, Field)

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)

class UserResponse(BaseModel):
    id: int
    email: EmailStr 
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: int
    token_type: str= "bearer"

class TaskCreate(BaseModel):
    title: str= Field(min_length=1, max_length=200)
    description: str | None = None
    priority: Literal["low", "medium", "high"]= "medium"
    status: Literal["pending", "in progress", "completed"]= "in progress"
    due_date: date | None = None

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    priority: Literal["low", "medium", "high"] | None = None
    status: Literal["pending", "in progress", "completed"] | None = None
    due_date: date | None = None

class TaskResponse(BaseModel):
    id: int 
    user_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ProductCreate(BaseModel):
    name: str= Field(length=1, max_length=200)
    description: str | None = None
    category_id: int
    price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    stock_quantity: int = Field(ge=0)

class ProductResponse(BaseModel):
    id: int
    model_config = ConfigDict(from_attributes=True)
    