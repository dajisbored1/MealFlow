from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException, Depends, Response
from models import (
    UserCreate,
    UserLogin,
    UserResponse,
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    IngredientCreate,
    IngredientUpdate,
    IngredientResponse,
    SupplierCreate,
    SupplierUpdate,
    SupplierResponse,
    PurchaseCreate,
    PurchaseUpdate,
    PurchaseResponse,
    PurchaseItemCreate,
    PurchaseItemResponse,
    RecipeCreate,
    RecipeUpdate,
    RecipeIngredientCreate,
    RecipeResponse,
    ProductionBatchCreate,
    ProductionBatchResponse,
    ProductionConsumptionCreate,
    ProductionConsumptionResponse,
    PackagingMaterialCreate,
    PackagingMaterialResponse,
    ProductionPackagingCreate
)
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    set_auth_cookie,
    clear_auth_cookie,
    get_current_user,
    require_role
)
from db_manager import DBManager
from pathlib import Path
from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.templating import Jinja2Templates  # <-- existing line in your main.py
from typing import Optional, Literal
from pydantic import BaseModel, Field


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    role: Optional[Literal["Admin", "Staff"]] = None
    password: Optional[str] = Field(None, min_length=6)


app = FastAPI(
    title="MealFlow API",
    description="Meal Production and Ingredient Inventory Management System",
    version="1.0.0"
)

# Frontend Configuration
BASE_DIR = Path(__file__).resolve().parent

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(directory=BASE_DIR / "templates")


db = DBManager()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {
        "message": "Welcome to MealFlow API",
        "status": "running"
    }


@app.get("/database-test")
def database_test():
    try:
        connection = db.get_connection()
        connection.close()

        return {
            "message": "MealFlow database connected successfully!"
        }

    except Exception as e:
        return {
            "message": "Database connection failed",
            "error": str(e)
        }


@app.post("/register", response_model=UserResponse)
def register_user(user: UserCreate):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT user_id FROM users WHERE username = %s",
                (user.username,)
            )

            if cursor.fetchone():
                raise HTTPException(
                    status_code=400,
                    detail="Username already exists"
                )

            hashed_password = hash_password(user.password)

            cursor.execute(
                """
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    user.username,
                    hashed_password,
                    user.full_name,
                    "Staff"
                )
            )

            connection.commit()
            user_id = cursor.lastrowid

            return {
                "user_id": user_id,
                "username": user.username,
                "full_name": user.full_name,
                "role": "Staff"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Registration failed"
        )

    finally:
        connection.close()


@app.post("/users", response_model=UserResponse)
def create_user(
    user: UserCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT user_id FROM users WHERE username = %s",
                (user.username,)
            )

            if cursor.fetchone():
                raise HTTPException(
                    status_code=400,
                    detail="Username already exists"
                )

            hashed_password = hash_password(user.password)

            cursor.execute(
                """
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    user.username,
                    hashed_password,
                    user.full_name,
                    user.role
                )
            )

            connection.commit()

            return {
                "user_id": cursor.lastrowid,
                "username": user.username,
                "full_name": user.full_name,
                "role": user.role
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create user"
        )

    finally:
        connection.close()



@app.get("/users", response_model=list[UserResponse])
def get_users(
        current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT user_id, username, full_name, role
                FROM users
                ORDER BY user_id
                """
            )
            return cursor.fetchall()

    finally:
        connection.close()


@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(
        user_id: int,
        user: UserUpdate,
        current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        updates = user.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT user_id FROM users WHERE user_id = %s",
                (user_id,)
            )
            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="User not found"
                )

            if "username" in updates and updates["username"]:
                cursor.execute(
                    "SELECT user_id FROM users WHERE username = %s AND user_id != %s",
                    (updates["username"], user_id)
                )
                if cursor.fetchone():
                    raise HTTPException(
                        status_code=400,
                        detail="Username already exists"
                    )

            db_updates = {}
            if "username" in updates and updates["username"] is not None:
                db_updates["username"] = updates["username"]
            if "full_name" in updates and updates["full_name"] is not None:
                db_updates["full_name"] = updates["full_name"]
            if "role" in updates and updates["role"] is not None:
                db_updates["role"] = updates["role"]
            if "password" in updates and updates["password"]:
                db_updates["password_hash"] = hash_password(updates["password"])

            if not db_updates:
                raise HTTPException(
                    status_code=400,
                    detail="No valid fields provided for update"
                )

            set_clause = ", ".join(f"{field} = %s" for field in db_updates)
            values = list(db_updates.values()) + [user_id]

            cursor.execute(
                f"UPDATE users SET {set_clause} WHERE user_id = %s",
                values
            )
            connection.commit()

            cursor.execute(
                """
                SELECT user_id, username, full_name, role
                FROM users
                WHERE user_id = %s
                """,
                (user_id,)
            )
            return cursor.fetchone()

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update user"
        )

    finally:
        connection.close()


@app.delete("/users/{user_id}")
def delete_user(
        user_id: int,
        current_user: dict = Depends(require_role("Admin"))
):
    if int(user_id) == int(current_user["user_id"]):
        raise HTTPException(
            status_code=400,
            detail="You cannot delete your own active account"
        )

    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM users WHERE user_id = %s",
                (user_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="User not found"
                )

            connection.commit()
            return {"message": "User deleted successfully"}

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete user because they are linked to existing records."
        )

    finally:
        connection.close()




# FRONTEND LOGIN PAGE
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )

@app.post("/login")
def login_user(user: UserLogin, response: Response):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT user_id, username, password_hash, full_name, role
                FROM users
                WHERE username = %s
                """,
                (user.username,)
            )

            db_user = cursor.fetchone()

            if not db_user or not verify_password(
                user.password,
                db_user["password_hash"]
            ):
                raise HTTPException(
                    status_code=401,
                    detail="Invalid username or password"
                )

            token = create_access_token({
                "user_id": db_user["user_id"],
                "username": db_user["username"],
                "role": db_user["role"]
            })

            set_auth_cookie(response, token)

            return {
                "message": "Login successful",
                "user": {
                    "user_id": db_user["user_id"],
                    "username": db_user["username"],
                    "full_name": db_user["full_name"],
                    "role": db_user["role"]
                }
            }

    finally:
        connection.close()


@app.post("/logout")
def logout_user(response: Response):
    clear_auth_cookie(response)

    return {
        "message": "Logout successful"
    }


@app.get("/me")
def get_user_profile(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Authenticated successfully",
        "user": current_user
    }

# FRONTEND DASHBOARD PAGE
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"user": current_user}
    )

# FRONTEND INGREDIENTS PAGE
@app.get("/ingredients-page", response_class=HTMLResponse)
def ingredients_page(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    return templates.TemplateResponse(
        request=request,
        name="ingredients.html",
        context={"user": current_user}
    )

# FRONTEND CATEGORIES PAGE
@app.get("/categories-page", response_class=HTMLResponse)
def categories_page(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    return templates.TemplateResponse(
        request=request,
        name="categories.html",
        context={"user": current_user}
    )

# FRONTEND PACKAGING MATERIALS PAGE
@app.get("/packaging-materials-page", response_class=HTMLResponse)
def packaging_materials_page(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    return templates.TemplateResponse(
        request=request,
        name="packaging_materials.html",
        context={"user": current_user}
    )

# FRONTEND SUPPLIERS PAGE
@app.get("/suppliers-page", response_class=HTMLResponse)
def suppliers_page(
    request: Request,
    current_user: dict = Depends(require_role("Admin"))
):
    return templates.TemplateResponse(
        request=request,
        name="suppliers.html",
        context={"user": current_user}
    )

# FRONTEND PURCHASES PAGE
@app.get("/purchases-page", response_class=HTMLResponse)
def purchases_page(
    request: Request,
    current_user: dict = Depends(require_role("Admin"))
):
    return templates.TemplateResponse(
        request=request,
        name="purchases.html",
        context={"user": current_user}
    )

# FRONTEND RECIPES PAGE
@app.get("/recipes-page", response_class=HTMLResponse)
def recipes_page(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    return templates.TemplateResponse(
        request=request,
        name="recipes.html",
        context={"user": current_user}
    )

# FRONTEND PRODUCTION BATCHES PAGE
@app.get("/production-batches-page", response_class=HTMLResponse)
def production_batches_page(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    return templates.TemplateResponse(
        request=request,
        name="production_batches.html",
        context={"user": current_user}
    )

# FRONTEND PRODUCTION BATCHES PAGE  # <-- existing block in your main.py
@app.get("/production-batches-page", response_class=HTMLResponse)
def production_batches_page(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    return templates.TemplateResponse(
        request=request,
        name="production_batches.html",
        context={"user": current_user}
    )


# FRONTEND USER MANAGEMENT PAGE
@app.get("/user-management-page", response_class=HTMLResponse)
def user_management_page(
    request: Request,
    current_user: dict = Depends(require_role("Admin"))
):
    return templates.TemplateResponse(
        request=request,
        name="user_management.html",
        context={"user": current_user}
    )

@app.post("/categories", response_model=CategoryResponse)
def create_category(
    category: CategoryCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO categories (category_name, description)
                VALUES (%s, %s)
                """,
                (category.category_name, category.description)
            )

            connection.commit()
            category_id = cursor.lastrowid

            cursor.execute(
                "SELECT * FROM categories WHERE category_id = %s",
                (category_id,)
            )

            return cursor.fetchone()

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create category. Check if the category already exists."
        )

    finally:
        connection.close()


@app.get("/categories", response_model=list[CategoryResponse])
def get_categories(
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM categories ORDER BY category_id")
            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/categories/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM categories WHERE category_id = %s",
                (category_id,)
            )

            category = cursor.fetchone()

            if not category:
                raise HTTPException(
                    status_code=404,
                    detail="Category not found"
                )

            return category

    finally:
        connection.close()


@app.put("/categories/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category: CategoryUpdate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        updates = category.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )

        allowed_fields = {"category_name", "description"}

        if not set(updates).issubset(allowed_fields):
            raise HTTPException(
                status_code=400,
                detail="Invalid update fields"
            )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT category_id FROM categories WHERE category_id = %s",
                (category_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Category not found"
                )

            set_clause = ", ".join(
                f"{field} = %s" for field in updates
            )

            values = list(updates.values()) + [category_id]

            cursor.execute(
                f"UPDATE categories SET {set_clause} WHERE category_id = %s",
                values
            )

            connection.commit()

            cursor.execute(
                "SELECT * FROM categories WHERE category_id = %s",
                (category_id,)
            )

            return cursor.fetchone()

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update category"
        )

    finally:
        connection.close()


@app.delete("/categories/{category_id}")
def delete_category(
    category_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM categories WHERE category_id = %s",
                (category_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Category not found"
                )

            connection.commit()

            return {
                "message": "Category deleted successfully"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete category because it may be linked to existing ingredients."
        )

    finally:
        connection.close()



@app.post("/ingredients", response_model=IngredientResponse)
def create_ingredient(
    ingredient: IngredientCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO ingredients
                (category_id, ingredient_name, unit, reorder_level)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    ingredient.category_id,
                    ingredient.ingredient_name,
                    ingredient.unit,
                    ingredient.reorder_level
                )
            )

            connection.commit()
            ingredient_id = cursor.lastrowid

            cursor.execute(
                "SELECT * FROM ingredients WHERE ingredient_id = %s",
                (ingredient_id,)
            )

            return cursor.fetchone()

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create ingredient. Check the category and ingredient details."
        )

    finally:
        connection.close()


@app.get("/ingredients", response_model=list[IngredientResponse])
def get_ingredients(
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM ingredients ORDER BY ingredient_id"
            )
            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/ingredients/{ingredient_id}", response_model=IngredientResponse)
def get_ingredient(
    ingredient_id: int,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM ingredients WHERE ingredient_id = %s",
                (ingredient_id,)
            )

            ingredient = cursor.fetchone()

            if not ingredient:
                raise HTTPException(
                    status_code=404,
                    detail="Ingredient not found"
                )

            return ingredient

    finally:
        connection.close()


@app.put("/ingredients/{ingredient_id}", response_model=IngredientResponse)
def update_ingredient(
    ingredient_id: int,
    ingredient: IngredientUpdate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        updates = ingredient.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ingredient_id FROM ingredients WHERE ingredient_id = %s",
                (ingredient_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Ingredient not found"
                )

            set_clause = ", ".join(
                f"{field} = %s" for field in updates
            )

            values = list(updates.values()) + [ingredient_id]

            cursor.execute(
                f"""
                UPDATE ingredients
                SET {set_clause}
                WHERE ingredient_id = %s
                """,
                values
            )

            connection.commit()

            cursor.execute(
                "SELECT * FROM ingredients WHERE ingredient_id = %s",
                (ingredient_id,)
            )

            return cursor.fetchone()

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update ingredient. Check the supplied details."
        )

    finally:
        connection.close()


@app.delete("/ingredients/{ingredient_id}")
def delete_ingredient(
    ingredient_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM ingredients WHERE ingredient_id = %s",
                (ingredient_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Ingredient not found"
                )

            connection.commit()

            return {
                "message": "Ingredient deleted successfully"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete ingredient because it may be linked to existing records."
        )

    finally:
        connection.close()


@app.post("/suppliers", response_model=SupplierResponse)
def create_supplier(
    supplier: SupplierCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO suppliers
                (supplier_name, contact_person, phone, email, address)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    supplier.supplier_name,
                    supplier.contact_person,
                    supplier.phone,
                    supplier.email,
                    supplier.address
                )
            )

            connection.commit()
            supplier_id = cursor.lastrowid

            cursor.execute(
                "SELECT * FROM suppliers WHERE supplier_id = %s",
                (supplier_id,)
            )

            return cursor.fetchone()

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create supplier. Check the supplier details."
        )

    finally:
        connection.close()


@app.get("/suppliers", response_model=list[SupplierResponse])
def get_suppliers(
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM suppliers ORDER BY supplier_id"
            )
            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/suppliers/{supplier_id}", response_model=SupplierResponse)
def get_supplier(
    supplier_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM suppliers WHERE supplier_id = %s",
                (supplier_id,)
            )

            supplier = cursor.fetchone()

            if not supplier:
                raise HTTPException(
                    status_code=404,
                    detail="Supplier not found"
                )

            return supplier

    finally:
        connection.close()


@app.put("/suppliers/{supplier_id}", response_model=SupplierResponse)
def update_supplier(
    supplier_id: int,
    supplier: SupplierUpdate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        updates = supplier.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT supplier_id FROM suppliers WHERE supplier_id = %s",
                (supplier_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Supplier not found"
                )

            set_clause = ", ".join(
                f"{field} = %s" for field in updates
            )

            values = list(updates.values()) + [supplier_id]

            cursor.execute(
                f"""
                UPDATE suppliers
                SET {set_clause}
                WHERE supplier_id = %s
                """,
                values
            )

            connection.commit()

            cursor.execute(
                "SELECT * FROM suppliers WHERE supplier_id = %s",
                (supplier_id,)
            )

            return cursor.fetchone()

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update supplier. Check the supplied details."
        )

    finally:
        connection.close()


@app.delete("/suppliers/{supplier_id}")
def delete_supplier(
    supplier_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM suppliers WHERE supplier_id = %s",
                (supplier_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Supplier not found"
                )

            connection.commit()

            return {
                "message": "Supplier deleted successfully"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete supplier because it may be linked to existing purchases."
        )

    finally:
        connection.close()


@app.post("/purchases", response_model=PurchaseResponse)
def create_purchase(
    purchase: PurchaseCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO purchases (supplier_id, user_id, status)
                VALUES (%s, %s, %s)
                """,
                (
                    purchase.supplier_id,
                    current_user["user_id"],
                    purchase.status
                )
            )

            connection.commit()
            purchase_id = cursor.lastrowid

            cursor.execute(
                "SELECT * FROM purchases WHERE purchase_id = %s",
                (purchase_id,)
            )

            return cursor.fetchone()

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create purchase. Check the supplier ID."
        )

    finally:
        connection.close()


@app.get("/purchases", response_model=list[PurchaseResponse])
def get_purchases(
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM purchases ORDER BY purchase_id"
            )
            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/purchases/{purchase_id}", response_model=PurchaseResponse)
def get_purchase(
    purchase_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM purchases WHERE purchase_id = %s",
                (purchase_id,)
            )

            purchase = cursor.fetchone()

            if not purchase:
                raise HTTPException(
                    status_code=404,
                    detail="Purchase not found"
                )

            return purchase

    finally:
        connection.close()


@app.put("/purchases/{purchase_id}", response_model=PurchaseResponse)
def update_purchase(
    purchase_id: int,
    purchase: PurchaseUpdate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        updates = purchase.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT purchase_id FROM purchases WHERE purchase_id = %s",
                (purchase_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Purchase not found"
                )

            cursor.execute(
                """
                UPDATE purchases
                SET status = %s
                WHERE purchase_id = %s
                """,
                (updates["status"], purchase_id)
            )

            connection.commit()

            cursor.execute(
                "SELECT * FROM purchases WHERE purchase_id = %s",
                (purchase_id,)
            )

            return cursor.fetchone()

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update purchase"
        )

    finally:
        connection.close()


@app.delete("/purchases/{purchase_id}")
def delete_purchase(
    purchase_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM purchases WHERE purchase_id = %s",
                (purchase_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Purchase not found"
                )

            connection.commit()

            return {"message": "Purchase deleted successfully"}

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete purchase because it may contain linked purchase items."
        )

    finally:
        connection.close()


@app.post("/purchase-items", response_model=PurchaseItemResponse)
def create_purchase_item(
    item: PurchaseItemCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT purchase_id, status
                FROM purchases
                WHERE purchase_id = %s
                """,
                (item.purchase_id,)
            )

            purchase = cursor.fetchone()

            if not purchase:
                raise HTTPException(
                    status_code=404,
                    detail="Purchase not found"
                )

            if purchase["status"] != "Received":
                raise HTTPException(
                    status_code=400,
                    detail="Purchase must be marked as Received before adding items"
                )

            cursor.execute(
                """
                INSERT INTO purchase_items (
                    purchase_id,
                    ingredient_id,
                    lot_code,
                    quantity_received,
                    quantity_remaining,
                    unit_cost,
                    expiration_date
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    item.purchase_id,
                    item.ingredient_id,
                    item.lot_code,
                    item.quantity_received,
                    item.quantity_received,
                    item.unit_cost,
                    item.expiration_date
                )
            )

            connection.commit()
            item_id = cursor.lastrowid

            cursor.execute(
                """
                SELECT *
                FROM purchase_items
                WHERE purchase_item_id = %s
                """,
                (item_id,)
            )

            return cursor.fetchone()

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create purchase item. Check the ingredient ID and supplied values."
        )

    finally:
        connection.close()


@app.get("/purchase-items", response_model=list[PurchaseItemResponse])
def get_purchase_items(
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM purchase_items
                ORDER BY purchase_item_id
                """
            )

            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/purchase-items/{item_id}", response_model=PurchaseItemResponse)
def get_purchase_item(
    item_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM purchase_items
                WHERE purchase_item_id = %s
                """,
                (item_id,)
            )

            item = cursor.fetchone()

            if not item:
                raise HTTPException(
                    status_code=404,
                    detail="Purchase item not found"
                )

            return item

    finally:
        connection.close()


@app.delete("/purchase-items/{item_id}")
def delete_purchase_item(
    item_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM purchase_items
                WHERE purchase_item_id = %s
                """,
                (item_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Purchase item not found"
                )

            connection.commit()

            return {"message": "Purchase item deleted successfully"}

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete purchase item because it may have linked production consumption records."
        )

    finally:
        connection.close()


@app.post("/recipes", response_model=RecipeResponse)
def create_recipe(
    recipe: RecipeCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO recipes (
                    recipe_name, description, serving_size, status
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    recipe.recipe_name,
                    recipe.description,
                    recipe.serving_size,
                    recipe.status
                )
            )

            connection.commit()
            recipe_id = cursor.lastrowid

            cursor.execute(
                "SELECT * FROM recipes WHERE recipe_id = %s",
                (recipe_id,)
            )

            return cursor.fetchone()

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create recipe"
        )

    finally:
        connection.close()


@app.get("/recipes", response_model=list[RecipeResponse])
def get_recipes(
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM recipes ORDER BY recipe_id"
            )
            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/recipes/{recipe_id}", response_model=RecipeResponse)
def get_recipe(
    recipe_id: int,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM recipes WHERE recipe_id = %s",
                (recipe_id,)
            )

            recipe = cursor.fetchone()

            if not recipe:
                raise HTTPException(
                    status_code=404,
                    detail="Recipe not found"
                )

            return recipe

    finally:
        connection.close()


@app.put("/recipes/{recipe_id}", response_model=RecipeResponse)
def update_recipe(
    recipe_id: int,
    recipe: RecipeUpdate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        updates = recipe.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )

        allowed_fields = {
            "recipe_name", "description", "serving_size", "status"
        }

        for field, value in updates.items():
            if field not in allowed_fields or value is None:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid update value"
                )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT recipe_id FROM recipes WHERE recipe_id = %s",
                (recipe_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Recipe not found"
                )

            set_clause = ", ".join(
                f"{field} = %s" for field in updates
            )

            values = list(updates.values()) + [recipe_id]

            cursor.execute(
                f"UPDATE recipes SET {set_clause} WHERE recipe_id = %s",
                values
            )

            connection.commit()

            cursor.execute(
                "SELECT * FROM recipes WHERE recipe_id = %s",
                (recipe_id,)
            )

            return cursor.fetchone()

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update recipe"
        )

    finally:
        connection.close()


@app.delete("/recipes/{recipe_id}")
def delete_recipe(
    recipe_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM recipes WHERE recipe_id = %s",
                (recipe_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Recipe not found"
                )

            connection.commit()

            return {"message": "Recipe deleted successfully"}

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete recipe because it may have linked ingredients or production batches."
        )

    finally:
        connection.close()


@app.post("/recipe-ingredients")
def add_recipe_ingredient(
    item: RecipeIngredientCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT recipe_id FROM recipes WHERE recipe_id = %s",
                (item.recipe_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Recipe not found"
                )

            cursor.execute(
                "SELECT ingredient_id FROM ingredients WHERE ingredient_id = %s",
                (item.ingredient_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Ingredient not found"
                )

            cursor.execute(
                """
                INSERT INTO recipe_ingredients (
                    recipe_id, ingredient_id, quantity_required
                )
                VALUES (%s, %s, %s)
                """,
                (
                    item.recipe_id,
                    item.ingredient_id,
                    item.quantity_required
                )
            )

            connection.commit()

            return {
                "message": "Ingredient added to recipe successfully",
                "recipe_id": item.recipe_id,
                "ingredient_id": item.ingredient_id,
                "quantity_required": item.quantity_required
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not add ingredient. It may already exist in this recipe."
        )

    finally:
        connection.close()


@app.get("/recipes/{recipe_id}/ingredients")
def get_recipe_ingredients(
    recipe_id: int,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    ri.recipe_ingredient_id,
                    ri.recipe_id,
                    ri.ingredient_id,
                    i.ingredient_name,
                    i.unit,
                    ri.quantity_required
                FROM recipe_ingredients ri
                JOIN ingredients i
                    ON ri.ingredient_id = i.ingredient_id
                WHERE ri.recipe_id = %s
                ORDER BY ri.recipe_ingredient_id
                """,
                (recipe_id,)
            )

            return cursor.fetchall()

    finally:
        connection.close()


@app.delete("/recipe-ingredients/{recipe_ingredient_id}")
def delete_recipe_ingredient(
    recipe_ingredient_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM recipe_ingredients
                WHERE recipe_ingredient_id = %s
                """,
                (recipe_ingredient_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Recipe ingredient not found"
                )

            connection.commit()

            return {
                "message": "Ingredient removed from recipe successfully"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not remove recipe ingredient"
        )

    finally:
        connection.close()


@app.post("/production-batches")
def create_production_batch(
    batch: ProductionBatchCreate,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT recipe_id FROM recipes WHERE recipe_id = %s",
                (batch.recipe_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Recipe not found"
                )

            cursor.execute(
                """
                INSERT INTO production_batches (
                    recipe_id, user_id, planned_quantity,
                    produced_quantity, status
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    batch.recipe_id,
                    current_user["user_id"],
                    batch.planned_quantity,
                    batch.produced_quantity,
                    batch.status
                )
            )

            batch_id = cursor.lastrowid
            connection.commit()

            cursor.execute(
                """
                SELECT * FROM production_batches
                WHERE batch_id = %s
                """,
                (batch_id,)
            )

            return cursor.fetchone()

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create production batch"
        )

    finally:
        connection.close()


# GET ALL PRODUCTION BATCHES
@app.get("/production-batches")
def get_production_batches(
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    pb.*,
                    r.recipe_name,
                    u.full_name AS assigned_user
                FROM production_batches pb
                JOIN recipes r ON pb.recipe_id = r.recipe_id
                JOIN users u ON pb.user_id = u.user_id
                ORDER BY pb.batch_id DESC
                """
            )

            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/production-batches/{batch_id}")
def get_production_batch(
    batch_id: int,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    pb.*,
                    r.recipe_name,
                    u.full_name AS assigned_user
                FROM production_batches pb
                JOIN recipes r ON pb.recipe_id = r.recipe_id
                JOIN users u ON pb.user_id = u.user_id
                WHERE pb.batch_id = %s
                """,
                (batch_id,)
            )

            batch = cursor.fetchone()

            if not batch:
                raise HTTPException(
                    status_code=404,
                    detail="Production batch not found"
                )

            return batch

    finally:
        connection.close()


@app.put("/production-batches/{batch_id}")
def update_production_batch(
    batch_id: int,
    batch: ProductionBatchCreate,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT batch_id FROM production_batches WHERE batch_id = %s",
                (batch_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Production batch not found"
                )

            cursor.execute(
                "SELECT recipe_id FROM recipes WHERE recipe_id = %s",
                (batch.recipe_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Recipe not found"
                )

            cursor.execute(
                """
                UPDATE production_batches
                SET recipe_id = %s,
                    planned_quantity = %s,
                    produced_quantity = %s,
                    status = %s
                WHERE batch_id = %s
                """,
                (
                    batch.recipe_id,
                    batch.planned_quantity,
                    batch.produced_quantity,
                    batch.status,
                    batch_id
                )
            )

            connection.commit()

            return {
                "message": "Production batch updated successfully"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update production batch"
        )

    finally:
        connection.close()


@app.delete("/production-batches/{batch_id}")
def delete_production_batch(
    batch_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM production_batches
                WHERE batch_id = %s
                """,
                (batch_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Production batch not found"
                )

            connection.commit()

            return {
                "message": "Production batch deleted successfully"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not delete production batch. It may have existing production records."
        )

    finally:
        connection.close()


@app.post("/production-consumption")
def record_production_consumption(
    item: ProductionConsumptionCreate,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT batch_id, recipe_id, status
                FROM production_batches
                WHERE batch_id = %s
                FOR UPDATE
                """,
                (item.batch_id,)
            )

            batch = cursor.fetchone()

            if not batch:
                raise HTTPException(
                    status_code=404,
                    detail="Production batch not found"
                )

            if batch["status"] == "Completed" or batch["status"] == "Cancelled":
                raise HTTPException(
                    status_code=400,
                    detail="Cannot record consumption for a completed or cancelled batch"
                )

            cursor.execute(
                """
                SELECT
                    pi.purchase_item_id,
                    pi.ingredient_id,
                    pi.quantity_remaining,
                    i.unit
                FROM purchase_items pi
                JOIN ingredients i
                    ON pi.ingredient_id = i.ingredient_id
                WHERE pi.purchase_item_id = %s
                FOR UPDATE
                """,
                (item.purchase_item_id,)
            )

            stock = cursor.fetchone()

            if not stock:
                raise HTTPException(
                    status_code=404,
                    detail="Purchase item not found"
                )

            if item.quantity_used > float(stock["quantity_remaining"]):
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient ingredient stock"
                )

            cursor.execute(
                """
                SELECT ingredient_id
                FROM recipe_ingredients
                WHERE recipe_id = %s AND ingredient_id = %s
                """,
                (batch["recipe_id"], stock["ingredient_id"])
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=400,
                    detail="This ingredient is not part of the batch recipe"
                )

            cursor.execute(
                """
                INSERT INTO production_consumption (
                    batch_id, purchase_item_id, quantity_used
                )
                VALUES (%s, %s, %s)
                """,
                (
                    item.batch_id,
                    item.purchase_item_id,
                    item.quantity_used
                )
            )

            consumption_id = cursor.lastrowid

            cursor.execute(
                """
                UPDATE purchase_items
                SET quantity_remaining = quantity_remaining - %s
                WHERE purchase_item_id = %s
                """,
                (item.quantity_used, item.purchase_item_id)
            )

            connection.commit()

            return {
                "message": "Ingredient consumption recorded successfully",
                "consumption_id": consumption_id,
                "batch_id": item.batch_id,
                "purchase_item_id": item.purchase_item_id,
                "quantity_used": item.quantity_used,
                "remaining_stock": float(stock["quantity_remaining"]) - item.quantity_used,
                "unit": stock["unit"]
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not record ingredient consumption"
        )

    finally:
        connection.close()


@app.get("/production-consumption")
def get_production_consumption(
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    pc.consumption_id,
                    pc.batch_id,
                    pc.purchase_item_id,
                    pi.ingredient_id,
                    i.ingredient_name,
                    i.unit,
                    pc.quantity_used,
                    pb.recipe_id,
                    r.recipe_name
                FROM production_consumption pc
                JOIN purchase_items pi
                    ON pc.purchase_item_id = pi.purchase_item_id
                JOIN ingredients i
                    ON pi.ingredient_id = i.ingredient_id
                JOIN production_batches pb
                    ON pc.batch_id = pb.batch_id
                JOIN recipes r
                    ON pb.recipe_id = r.recipe_id
                ORDER BY pc.consumption_id DESC
                """
            )

            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/production-consumption/{consumption_id}")
def get_production_consumption_by_id(
    consumption_id: int,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    pc.consumption_id,
                    pc.batch_id,
                    pc.purchase_item_id,
                    pi.ingredient_id,
                    i.ingredient_name,
                    i.unit,
                    pc.quantity_used,
                    pb.recipe_id,
                    r.recipe_name
                FROM production_consumption pc
                JOIN purchase_items pi
                    ON pc.purchase_item_id = pi.purchase_item_id
                JOIN ingredients i
                    ON pi.ingredient_id = i.ingredient_id
                JOIN production_batches pb
                    ON pc.batch_id = pb.batch_id
                JOIN recipes r
                    ON pb.recipe_id = r.recipe_id
                WHERE pc.consumption_id = %s
                """,
                (consumption_id,)
            )

            record = cursor.fetchone()

            if not record:
                raise HTTPException(
                    status_code=404,
                    detail="Consumption record not found"
                )

            return record

    finally:
        connection.close()


@app.post("/packaging-materials")
def create_packaging_material(
    material: PackagingMaterialCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO packaging_materials (
                    material_name, unit, quantity_on_hand, reorder_level
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    material.material_name,
                    material.unit,
                    material.quantity_on_hand,
                    material.reorder_level
                )
            )

            packaging_id = cursor.lastrowid
            connection.commit()

            return {
                "message": "Packaging material created successfully",
                "packaging_id": packaging_id
            }

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create packaging material"
        )

    finally:
        connection.close()


@app.get("/packaging-materials")
def get_packaging_materials(
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM packaging_materials
                ORDER BY packaging_id
                """
            )

            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/packaging-materials/{packaging_id}")
def get_packaging_material(
    packaging_id: int,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM packaging_materials
                WHERE packaging_id = %s
                """,
                (packaging_id,)
            )

            material = cursor.fetchone()

            if not material:
                raise HTTPException(
                    status_code=404,
                    detail="Packaging material not found"
                )

            return material

    finally:
        connection.close()


@app.put("/packaging-materials/{packaging_id}")
def update_packaging_material(
    packaging_id: int,
    material: PackagingMaterialCreate,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT packaging_id
                FROM packaging_materials
                WHERE packaging_id = %s
                """,
                (packaging_id,)
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Packaging material not found"
                )

            cursor.execute(
                """
                UPDATE packaging_materials
                SET material_name = %s,
                    unit = %s,
                    quantity_on_hand = %s,
                    reorder_level = %s
                WHERE packaging_id = %s
                """,
                (
                    material.material_name,
                    material.unit,
                    material.quantity_on_hand,
                    material.reorder_level,
                    packaging_id
                )
            )

            connection.commit()

            return {
                "message": "Packaging material updated successfully"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update packaging material"
        )

    finally:
        connection.close()


@app.delete("/packaging-materials/{packaging_id}")
def delete_packaging_material(
    packaging_id: int,
    current_user: dict = Depends(require_role("Admin"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM packaging_materials
                WHERE packaging_id = %s
                """,
                (packaging_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Packaging material not found"
                )

            connection.commit()

            return {
                "message": "Packaging material deleted successfully"
            }

    except HTTPException:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not delete packaging material. It may already be used in production."
        )

    finally:
        connection.close()


@app.post("/production-packaging")
def create_production_packaging(
    data: ProductionPackagingCreate,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            # Check production batch
            cursor.execute(
                """
                SELECT batch_id, status, produced_quantity
                FROM production_batches
                WHERE batch_id = %s
                FOR UPDATE
                """,
                (data.batch_id,)
            )
            batch = cursor.fetchone()

            if not batch:
                raise HTTPException(status_code=404, detail="Production batch not found")

            if batch["status"] in ["Completed", "Cancelled"]:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot record packaging for a completed or cancelled batch"
                )

            # Check packaging material and available stock
            cursor.execute(
                """
                SELECT packaging_id, material_name, unit, quantity_on_hand
                FROM packaging_materials
                WHERE packaging_id = %s
                FOR UPDATE
                """,
                (data.packaging_id,)
            )
            packaging = cursor.fetchone()

            if not packaging:
                raise HTTPException(status_code=404, detail="Packaging material not found")

            if packaging["quantity_on_hand"] < data.quantity_used:
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient packaging stock"
                )

            # Record packaging usage
            cursor.execute(
                """
                INSERT INTO production_packaging
                (batch_id, packaging_id, quantity_used)
                VALUES (%s, %s, %s)
                """,
                (data.batch_id, data.packaging_id, data.quantity_used)
            )

            production_packaging_id = cursor.lastrowid

            # Deduct packaging stock
            cursor.execute(
                """
                UPDATE packaging_materials
                SET quantity_on_hand = quantity_on_hand - %s
                WHERE packaging_id = %s
                """,
                (data.quantity_used, data.packaging_id)
            )

            connection.commit()

            return {
                "message": "Production packaging recorded successfully",
                "production_packaging_id": production_packaging_id,
                "batch_id": data.batch_id,
                "packaging_id": data.packaging_id,
                "quantity_used": data.quantity_used,
                "remaining_stock": float(packaging["quantity_on_hand"]) - data.quantity_used,
                "unit": packaging["unit"]
            }

    except HTTPException:
        connection.rollback()
        raise
    except Exception as e:
        connection.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        connection.close()



@app.get("/production-packaging")
def get_production_packaging(
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    pp.production_packaging_id,
                    pp.batch_id,
                    r.recipe_name,
                    pp.packaging_id,
                    pm.material_name,
                    pm.unit,
                    pp.quantity_used
                FROM production_packaging pp
                JOIN production_batches pb
                    ON pp.batch_id = pb.batch_id
                JOIN recipes r
                    ON pb.recipe_id = r.recipe_id
                JOIN packaging_materials pm
                    ON pp.packaging_id = pm.packaging_id
                ORDER BY pp.production_packaging_id
            """)

            records = cursor.fetchall()
            return records

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        connection.close()


@app.get("/production-packaging/{production_packaging_id}")
def get_production_packaging_by_id(
    production_packaging_id: int,
    current_user: dict = Depends(require_role("Admin", "Staff"))
):
    connection = db.get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    pp.production_packaging_id,
                    pp.batch_id,
                    r.recipe_name,
                    pp.packaging_id,
                    pm.material_name,
                    pm.unit,
                    pp.quantity_used
                FROM production_packaging pp
                JOIN production_batches pb
                    ON pp.batch_id = pb.batch_id
                JOIN recipes r
                    ON pb.recipe_id = r.recipe_id
                JOIN packaging_materials pm
                    ON pp.packaging_id = pm.packaging_id
                WHERE pp.production_packaging_id = %s
            """, (production_packaging_id,))

            record = cursor.fetchone()

            if not record:
                raise HTTPException(
                    status_code=404,
                    detail="Production packaging record not found"
                )

            return record

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        connection.close()
