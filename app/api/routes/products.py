from fastapi import APIRouter, HTTPException
from app.api.deps import SessionDep
from app.models.products import ProductOut, ProductUpdate, ProductCreate
from app.repositories.products import(
    get_product_by_id,
    create_product as create_product_repo,
    update_product as update_product_repo
)

router = APIRouter(prefix="/products", tags=["products"])

@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: int, session: SessionDep):
    product = await get_product_by_id(session, product_id)

    if product is None:
        raise HTTPException(status_code=404, detail=f"product with {product_id} not found")

    return product

@router.post("/", response_model=ProductOut)
async def create_product(product_data: ProductCreate, session: SessionDep):
    new_product = await create_product_repo(session=session, product_create=product_data)
    return new_product

@router.put("/{product_id}", response_model=ProductOut)
async def update_product(product_id: int, product_update: ProductUpdate, session: SessionDep):
    product = await get_product_by_id(session, product_id)

    if product is None:
        raise HTTPException(status_code=404, detail=f"product with id {product_id} not found")

    updated_product = await update_product_repo(session, product, product_update)

    return updated_product