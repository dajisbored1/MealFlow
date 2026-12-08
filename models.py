from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal
from datetime import date


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=1, max_length=100)
    role: Literal["Admin", "Staff"] = "Staff"


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    user_id: int
    username: str
    full_name: str
    role: Literal["Admin", "Staff"]

    model_config = ConfigDict(from_attributes=True)


class CategoryCreate(BaseModel):
    category_name: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None


class CategoryUpdate(BaseModel):
    category_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = None


class CategoryResponse(BaseModel):
    category_id: int
    category_name: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class IngredientCreate(BaseModel):
    category_id: int
    ingredient_name: str = Field(min_length=1, max_length=100)
    unit: str = Field(min_length=1, max_length=30)
    reorder_level: float = Field(default=0, ge=0)


class IngredientUpdate(BaseModel):
    category_id: Optional[int] = None
    ingredient_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    unit: Optional[str] = Field(default=None, min_length=1, max_length=30)
    reorder_level: Optional[float] = Field(default=None, ge=0)


class IngredientResponse(BaseModel):
    ingredient_id: int
    category_id: int
    ingredient_name: str
    unit: str
    reorder_level: float

    model_config = ConfigDict(from_attributes=True)


class SupplierCreate(BaseModel):
    supplier_name: str = Field(min_length=1, max_length=100)
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None


class SupplierUpdate(BaseModel):
    supplier_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None


class SupplierResponse(BaseModel):
    supplier_id: int
    supplier_name: str
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class PurchaseCreate(BaseModel):
    supplier_id: int
    status: Literal["Pending", "Received", "Cancelled"] = "Pending"


class PurchaseUpdate(BaseModel):
    status: Optional[Literal["Pending", "Received", "Cancelled"]] = None


class PurchaseResponse(BaseModel):
    purchase_id: int
    supplier_id: int
    user_id: int
    purchase_date: Optional[date | str] = None
    status: Literal["Pending", "Received", "Cancelled"]

    model_config = ConfigDict(from_attributes=True)


class PurchaseItemCreate(BaseModel):
    purchase_id: int
    ingredient_id: int
    lot_code: Optional[str] = None
    quantity_received: float = Field(gt=0)
    unit_cost: float = Field(ge=0)
    expiration_date: Optional[str] = None


class PurchaseItemResponse(BaseModel):
    purchase_item_id: int
    purchase_id: int
    ingredient_id: int
    lot_code: Optional[str] = None
    quantity_received: float
    quantity_remaining: float
    unit_cost: float
    expiration_date: Optional[date] = None
    model_config = ConfigDict(from_attributes=True)



class RecipeCreate(BaseModel):
    recipe_name: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None
    serving_size: int = Field(gt=0)
    status: Literal["Active", "Inactive"] = "Active"


class RecipeUpdate(BaseModel):
    recipe_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = None
    serving_size: Optional[int] = Field(default=None, gt=0)
    status: Optional[Literal["Active", "Inactive"]] = None


class RecipeIngredientCreate(BaseModel):
    recipe_id: int
    ingredient_id: int
    quantity_required: float = Field(gt=0)


class RecipeResponse(BaseModel):
    recipe_id: int
    recipe_name: str
    description: Optional[str] = None
    serving_size: int
    status: Literal["Active", "Inactive"]
    model_config = ConfigDict(from_attributes=True)




class ProductionBatchCreate(BaseModel):
    recipe_id: int
    planned_quantity: int = Field(gt=0)
    produced_quantity: int = Field(default=0, ge=0)
    status: Literal["Planned", "In Progress", "Completed", "Cancelled"] = "Planned"



class ProductionBatchResponse(BaseModel):
    batch_id: int
    recipe_id: int
    planned_quantity: int
    produced_quantity: int
    production_date: Optional[str] = None
    status: Literal["Planned", "In Progress", "Completed", "Cancelled"]

    model_config = ConfigDict(from_attributes=True)


class ProductionConsumptionCreate(BaseModel):
    batch_id: int
    purchase_item_id: int
    quantity_used: float = Field(gt=0)


class PackagingMaterialCreate(BaseModel):
    material_name: str = Field(min_length=1, max_length=100)
    unit: str = Field(min_length=1, max_length=30)
    quantity_on_hand: float = Field(ge=0)
    reorder_level: float = Field(ge=0)


class PackagingMaterialResponse(BaseModel):
    packaging_id: int
    material_name: str
    unit: str
    quantity_on_hand: float
    reorder_level: float

    model_config = ConfigDict(from_attributes=True)


class ProductionPackagingCreate(BaseModel):
    batch_id: int
    packaging_id: int
    quantity_used: float = Field(gt=0)


class ProductionConsumptionResponse(BaseModel):
    consumption_id: int
    batch_id: int
    purchase_item_id: int
    quantity_used: float
    model_config = ConfigDict(from_attributes=True)

