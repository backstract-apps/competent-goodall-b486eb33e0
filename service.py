from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """602sCKmtMf6gACFDcoz1GJUkQEEbI0x5hxQeG7-kwfk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """602sCKmtMf6gACFDcoz1GJUkQEEbI0x5hxQeG7-kwfk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_customers(
    request: Request,
    db: Session,
):

    query = db.query(models.Customers)

    customers_all = query.all()
    customers_all = (
        [new_data.to_dict() for new_data in customers_all]
        if customers_all
        else customers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_all": customers_all},
    }
    return res


async def get_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    customers_one = query.first()

    customers_one = (
        (
            customers_one.to_dict()
            if hasattr(customers_one, "to_dict")
            else vars(customers_one)
        )
        if customers_one
        else customers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_one": customers_one},
    }
    return res


async def post_customers(
    request: Request,
    db: Session,
    raw_data: schemas.PostCustomers,
):
    name: str = raw_data.name
    contact_number: str = raw_data.contact_number
    email: str = raw_data.email
    address: str = raw_data.address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "address": address,
        "created_at_dt": created_at_dt,
        "contact_number": contact_number,
    }
    new_customers = models.Customers(**record_to_be_added)
    db.add(new_customers)
    db.commit()
    db.refresh(new_customers)
    customers_inserted_record = new_customers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_inserted_record": customers_inserted_record},
    }
    return res


async def put_customers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCustomersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    contact_number: str = raw_data.contact_number
    email: str = raw_data.email
    address: str = raw_data.address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))
    customers_edited_record = query.first()

    if customers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "address": address,
            "created_at_dt": created_at_dt,
            "contact_number": contact_number,
        }.items():
            setattr(customers_edited_record, key, value)

        db.commit()

        db.refresh(customers_edited_record)

        customers_edited_record = (
            customers_edited_record.to_dict()
            if hasattr(customers_edited_record, "to_dict")
            else vars(customers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_edited_record": customers_edited_record},
    }
    return res


async def delete_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        customers_deleted = record_to_delete.to_dict()
    else:
        customers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_deleted": customers_deleted},
    }
    return res


async def get_charge_types(
    request: Request,
    db: Session,
):

    query = db.query(models.ChargeTypes)

    charge_types_all = query.all()
    charge_types_all = (
        [new_data.to_dict() for new_data in charge_types_all]
        if charge_types_all
        else charge_types_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"charge_types_all": charge_types_all},
    }
    return res


async def get_charge_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChargeTypes)
    query = query.filter(and_(models.ChargeTypes.id == id))

    charge_types_one = query.first()

    charge_types_one = (
        (
            charge_types_one.to_dict()
            if hasattr(charge_types_one, "to_dict")
            else vars(charge_types_one)
        )
        if charge_types_one
        else charge_types_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"charge_types_one": charge_types_one},
    }
    return res


async def get_invoice_charges(
    request: Request,
    db: Session,
):

    query = db.query(models.InvoiceCharges)

    invoice_charges_all = query.all()
    invoice_charges_all = (
        [new_data.to_dict() for new_data in invoice_charges_all]
        if invoice_charges_all
        else invoice_charges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_charges_all": invoice_charges_all},
    }
    return res


async def post_charge_types(
    request: Request,
    db: Session,
    raw_data: schemas.PostChargeTypes,
):
    name: str = raw_data.name
    default_amount: float = raw_data.default_amount
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "default_amount": default_amount,
    }
    new_charge_types = models.ChargeTypes(**record_to_be_added)
    db.add(new_charge_types)
    db.commit()
    db.refresh(new_charge_types)
    charge_types_inserted_record = new_charge_types.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"charge_types_inserted_record": charge_types_inserted_record},
    }
    return res


async def put_charge_types_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChargeTypesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    default_amount: float = raw_data.default_amount
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.ChargeTypes)
    query = query.filter(and_(models.ChargeTypes.id == id))
    charge_types_edited_record = query.first()

    if charge_types_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "default_amount": default_amount,
        }.items():
            setattr(charge_types_edited_record, key, value)

        db.commit()

        db.refresh(charge_types_edited_record)

        charge_types_edited_record = (
            charge_types_edited_record.to_dict()
            if hasattr(charge_types_edited_record, "to_dict")
            else vars(charge_types_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"charge_types_edited_record": charge_types_edited_record},
    }
    return res


async def get_invoice_charges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InvoiceCharges)
    query = query.filter(and_(models.InvoiceCharges.id == id))

    invoice_charges_one = query.first()

    invoice_charges_one = (
        (
            invoice_charges_one.to_dict()
            if hasattr(invoice_charges_one, "to_dict")
            else vars(invoice_charges_one)
        )
        if invoice_charges_one
        else invoice_charges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_charges_one": invoice_charges_one},
    }
    return res


async def post_invoice_charges(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoiceCharges,
):
    invoice_id: Union[int, float] = raw_data.invoice_id
    charge_type_id: Union[int, float] = raw_data.charge_type_id
    amount: float = raw_data.amount
    description: str = raw_data.description

    record_to_be_added = {
        "amount": amount,
        "invoice_id": invoice_id,
        "description": description,
        "charge_type_id": charge_type_id,
    }
    new_invoice_charges = models.InvoiceCharges(**record_to_be_added)
    db.add(new_invoice_charges)
    db.commit()
    db.refresh(new_invoice_charges)
    invoice_charges_inserted_record = new_invoice_charges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_charges_inserted_record": invoice_charges_inserted_record},
    }
    return res


async def put_invoice_charges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoiceChargesId,
):
    id: str = raw_data.id
    invoice_id: Union[int, float] = raw_data.invoice_id
    charge_type_id: Union[int, float] = raw_data.charge_type_id
    amount: float = raw_data.amount
    description: str = raw_data.description

    query = db.query(models.InvoiceCharges)
    query = query.filter(and_(models.InvoiceCharges.id == id))
    invoice_charges_edited_record = query.first()

    if invoice_charges_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "invoice_id": invoice_id,
            "description": description,
            "charge_type_id": charge_type_id,
        }.items():
            setattr(invoice_charges_edited_record, key, value)

        db.commit()

        db.refresh(invoice_charges_edited_record)

        invoice_charges_edited_record = (
            invoice_charges_edited_record.to_dict()
            if hasattr(invoice_charges_edited_record, "to_dict")
            else vars(invoice_charges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_charges_edited_record": invoice_charges_edited_record},
    }
    return res


async def delete_invoice_charges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InvoiceCharges)
    query = query.filter(and_(models.InvoiceCharges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoice_charges_deleted = record_to_delete.to_dict()
    else:
        invoice_charges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_charges_deleted": invoice_charges_deleted},
    }
    return res


async def delete_charge_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChargeTypes)
    query = query.filter(and_(models.ChargeTypes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        charge_types_deleted = record_to_delete.to_dict()
    else:
        charge_types_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"charge_types_deleted": charge_types_deleted},
    }
    return res


async def get_product_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductCategories)

    product_categories_all = query.all()
    product_categories_all = (
        [new_data.to_dict() for new_data in product_categories_all]
        if product_categories_all
        else product_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_categories_all": product_categories_all},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_product_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductCategories)
    query = query.filter(and_(models.ProductCategories.id == id))

    product_categories_one = query.first()

    product_categories_one = (
        (
            product_categories_one.to_dict()
            if hasattr(product_categories_one, "to_dict")
            else vars(product_categories_one)
        )
        if product_categories_one
        else product_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_categories_one": product_categories_one},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    name: str = raw_data.name
    sku: str = raw_data.sku
    barcode: str = raw_data.barcode
    description: str = raw_data.description
    category_id: Union[int, float] = raw_data.category_id
    unit_price: float = raw_data.unit_price
    cost_price: float = raw_data.cost_price
    tax_slab_id: Union[int, float] = raw_data.tax_slab_id
    current_stock: Union[int, float] = raw_data.current_stock
    allow_negative_stock: Union[int, float] = raw_data.allow_negative_stock
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "sku": sku,
        "name": name,
        "barcode": barcode,
        "is_active": is_active,
        "cost_price": cost_price,
        "unit_price": unit_price,
        "category_id": category_id,
        "description": description,
        "tax_slab_id": tax_slab_id,
        "created_at_dt": created_at_dt,
        "current_stock": current_stock,
        "updated_at_dt": updated_at_dt,
        "allow_negative_stock": allow_negative_stock,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    sku: str = raw_data.sku
    barcode: str = raw_data.barcode
    description: str = raw_data.description
    category_id: Union[int, float] = raw_data.category_id
    unit_price: float = raw_data.unit_price
    cost_price: float = raw_data.cost_price
    tax_slab_id: Union[int, float] = raw_data.tax_slab_id
    current_stock: Union[int, float] = raw_data.current_stock
    allow_negative_stock: Union[int, float] = raw_data.allow_negative_stock
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "sku": sku,
            "name": name,
            "barcode": barcode,
            "is_active": is_active,
            "cost_price": cost_price,
            "unit_price": unit_price,
            "category_id": category_id,
            "description": description,
            "tax_slab_id": tax_slab_id,
            "created_at_dt": created_at_dt,
            "current_stock": current_stock,
            "updated_at_dt": updated_at_dt,
            "allow_negative_stock": allow_negative_stock,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_product_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductCategories,
):
    name: str = raw_data.name
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "description": description,
    }
    new_product_categories = models.ProductCategories(**record_to_be_added)
    db.add(new_product_categories)
    db.commit()
    db.refresh(new_product_categories)
    product_categories_inserted_record = new_product_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_categories_inserted_record": product_categories_inserted_record
        },
    }
    return res


async def put_product_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.ProductCategories)
    query = query.filter(and_(models.ProductCategories.id == id))
    product_categories_edited_record = query.first()

    if product_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "description": description,
        }.items():
            setattr(product_categories_edited_record, key, value)

        db.commit()

        db.refresh(product_categories_edited_record)

        product_categories_edited_record = (
            product_categories_edited_record.to_dict()
            if hasattr(product_categories_edited_record, "to_dict")
            else vars(product_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_categories_edited_record": product_categories_edited_record},
    }
    return res


async def delete_product_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductCategories)
    query = query.filter(and_(models.ProductCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_categories_deleted = record_to_delete.to_dict()
    else:
        product_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_categories_deleted": product_categories_deleted},
    }
    return res


async def get_invoice_items(
    request: Request,
    db: Session,
):

    query = db.query(models.InvoiceItems)

    invoice_items_all = query.all()
    invoice_items_all = (
        [new_data.to_dict() for new_data in invoice_items_all]
        if invoice_items_all
        else invoice_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_all": invoice_items_all},
    }
    return res


async def get_tax_slabs(
    request: Request,
    db: Session,
):

    query = db.query(models.TaxSlabs)

    tax_slabs_all = query.all()
    tax_slabs_all = (
        [new_data.to_dict() for new_data in tax_slabs_all]
        if tax_slabs_all
        else tax_slabs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_slabs_all": tax_slabs_all},
    }
    return res


async def get_invoice_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InvoiceItems)
    query = query.filter(and_(models.InvoiceItems.id == id))

    invoice_items_one = query.first()

    invoice_items_one = (
        (
            invoice_items_one.to_dict()
            if hasattr(invoice_items_one, "to_dict")
            else vars(invoice_items_one)
        )
        if invoice_items_one
        else invoice_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_one": invoice_items_one},
    }
    return res


async def post_invoice_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoiceItems,
):
    invoice_id: Union[int, float] = raw_data.invoice_id
    product_id: Union[int, float] = raw_data.product_id
    description_override: str = raw_data.description_override
    quantity: Union[int, float] = raw_data.quantity
    unit_price_override: float = raw_data.unit_price_override
    cost_price_snapshot: float = raw_data.cost_price_snapshot
    tax_amount: float = raw_data.tax_amount
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    line_total: float = raw_data.line_total

    record_to_be_added = {
        "quantity": quantity,
        "invoice_id": invoice_id,
        "line_total": line_total,
        "product_id": product_id,
        "tax_amount": tax_amount,
        "discount_type": discount_type,
        "discount_value": discount_value,
        "cost_price_snapshot": cost_price_snapshot,
        "unit_price_override": unit_price_override,
        "description_override": description_override,
    }
    new_invoice_items = models.InvoiceItems(**record_to_be_added)
    db.add(new_invoice_items)
    db.commit()
    db.refresh(new_invoice_items)
    invoice_items_inserted_record = new_invoice_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_inserted_record": invoice_items_inserted_record},
    }
    return res


async def put_invoice_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoiceItemsId,
):
    id: str = raw_data.id
    invoice_id: Union[int, float] = raw_data.invoice_id
    product_id: Union[int, float] = raw_data.product_id
    description_override: str = raw_data.description_override
    quantity: Union[int, float] = raw_data.quantity
    unit_price_override: float = raw_data.unit_price_override
    cost_price_snapshot: float = raw_data.cost_price_snapshot
    tax_amount: float = raw_data.tax_amount
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    line_total: float = raw_data.line_total

    query = db.query(models.InvoiceItems)
    query = query.filter(and_(models.InvoiceItems.id == id))
    invoice_items_edited_record = query.first()

    if invoice_items_edited_record:
        for key, value in {
            "id": id,
            "quantity": quantity,
            "invoice_id": invoice_id,
            "line_total": line_total,
            "product_id": product_id,
            "tax_amount": tax_amount,
            "discount_type": discount_type,
            "discount_value": discount_value,
            "cost_price_snapshot": cost_price_snapshot,
            "unit_price_override": unit_price_override,
            "description_override": description_override,
        }.items():
            setattr(invoice_items_edited_record, key, value)

        db.commit()

        db.refresh(invoice_items_edited_record)

        invoice_items_edited_record = (
            invoice_items_edited_record.to_dict()
            if hasattr(invoice_items_edited_record, "to_dict")
            else vars(invoice_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_edited_record": invoice_items_edited_record},
    }
    return res


async def delete_invoice_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InvoiceItems)
    query = query.filter(and_(models.InvoiceItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoice_items_deleted = record_to_delete.to_dict()
    else:
        invoice_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_deleted": invoice_items_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJlY29uYWx5dGlzdEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI3ZDJkN2QxMjNlZTc0M2Y4OTIzOWFmYWJkODZkOGZjNSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI3ZDJkN2QxMjNlZTc0M2Y4OTIzOWFmYWJkODZkOGZjNSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4Mzg5NjU3MywgImV4cGlyeV90aW1lIjogMTc4Mzg5NjU3M33zRV9xPvDQavIO9BGMXsKWUvT4odAITKtHv6z-gKKQvkDC6xN5E1elFkOrpXbqdFJGzyd3eeDWO024yh8Y5FsL",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_649142dbf26e42d7ab94d9870cecd2d9",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_tax_slabs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaxSlabs)
    query = query.filter(and_(models.TaxSlabs.id == id))

    tax_slabs_one = query.first()

    tax_slabs_one = (
        (
            tax_slabs_one.to_dict()
            if hasattr(tax_slabs_one, "to_dict")
            else vars(tax_slabs_one)
        )
        if tax_slabs_one
        else tax_slabs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_slabs_one": tax_slabs_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_invoices(
    request: Request,
    db: Session,
):

    query = db.query(models.Invoices)

    invoices_all = query.all()
    invoices_all = (
        [new_data.to_dict() for new_data in invoices_all]
        if invoices_all
        else invoices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_all": invoices_all},
    }
    return res


async def get_company_licenses(
    request: Request,
    db: Session,
):

    query = db.query(models.CompanyLicenses)

    company_licenses_all = query.all()
    company_licenses_all = (
        [new_data.to_dict() for new_data in company_licenses_all]
        if company_licenses_all
        else company_licenses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_licenses_all": company_licenses_all},
    }
    return res


async def get_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    invoices_one = query.first()

    invoices_one = (
        (
            invoices_one.to_dict()
            if hasattr(invoices_one, "to_dict")
            else vars(invoices_one)
        )
        if invoices_one
        else invoices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_one": invoices_one},
    }
    return res


async def get_company_licenses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyLicenses)
    query = query.filter(and_(models.CompanyLicenses.id == id))

    company_licenses_one = query.first()

    company_licenses_one = (
        (
            company_licenses_one.to_dict()
            if hasattr(company_licenses_one, "to_dict")
            else vars(company_licenses_one)
        )
        if company_licenses_one
        else company_licenses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_licenses_one": company_licenses_one},
    }
    return res


async def post_company_licenses(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanyLicenses,
):
    company_name: str = raw_data.company_name
    address: str = raw_data.address
    contact_number: str = raw_data.contact_number
    generated_token: str = raw_data.generated_token
    activated_at_dt: str = convert_to_datetime(raw_data.activated_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "address": address,
        "is_active": is_active,
        "company_name": company_name,
        "created_at_dt": created_at_dt,
        "contact_number": contact_number,
        "activated_at_dt": activated_at_dt,
        "generated_token": generated_token,
    }
    new_company_licenses = models.CompanyLicenses(**record_to_be_added)
    db.add(new_company_licenses)
    db.commit()
    db.refresh(new_company_licenses)
    company_licenses_inserted_record = new_company_licenses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_licenses_inserted_record": company_licenses_inserted_record},
    }
    return res


async def put_company_licenses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompanyLicensesId,
):
    id: str = raw_data.id
    company_name: str = raw_data.company_name
    address: str = raw_data.address
    contact_number: str = raw_data.contact_number
    generated_token: str = raw_data.generated_token
    activated_at_dt: str = convert_to_datetime(raw_data.activated_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CompanyLicenses)
    query = query.filter(and_(models.CompanyLicenses.id == id))
    company_licenses_edited_record = query.first()

    if company_licenses_edited_record:
        for key, value in {
            "id": id,
            "address": address,
            "is_active": is_active,
            "company_name": company_name,
            "created_at_dt": created_at_dt,
            "contact_number": contact_number,
            "activated_at_dt": activated_at_dt,
            "generated_token": generated_token,
        }.items():
            setattr(company_licenses_edited_record, key, value)

        db.commit()

        db.refresh(company_licenses_edited_record)

        company_licenses_edited_record = (
            company_licenses_edited_record.to_dict()
            if hasattr(company_licenses_edited_record, "to_dict")
            else vars(company_licenses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_licenses_edited_record": company_licenses_edited_record},
    }
    return res


async def delete_company_licenses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyLicenses)
    query = query.filter(and_(models.CompanyLicenses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        company_licenses_deleted = record_to_delete.to_dict()
    else:
        company_licenses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_licenses_deleted": company_licenses_deleted},
    }
    return res


async def post_tax_slabs(
    request: Request,
    db: Session,
    raw_data: schemas.PostTaxSlabs,
):
    name: str = raw_data.name
    percentage: float = raw_data.percentage
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "percentage": percentage,
    }
    new_tax_slabs = models.TaxSlabs(**record_to_be_added)
    db.add(new_tax_slabs)
    db.commit()
    db.refresh(new_tax_slabs)
    tax_slabs_inserted_record = new_tax_slabs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_slabs_inserted_record": tax_slabs_inserted_record},
    }
    return res


async def put_tax_slabs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTaxSlabsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    percentage: float = raw_data.percentage
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.TaxSlabs)
    query = query.filter(and_(models.TaxSlabs.id == id))
    tax_slabs_edited_record = query.first()

    if tax_slabs_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "percentage": percentage,
        }.items():
            setattr(tax_slabs_edited_record, key, value)

        db.commit()

        db.refresh(tax_slabs_edited_record)

        tax_slabs_edited_record = (
            tax_slabs_edited_record.to_dict()
            if hasattr(tax_slabs_edited_record, "to_dict")
            else vars(tax_slabs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_slabs_edited_record": tax_slabs_edited_record},
    }
    return res


async def delete_tax_slabs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaxSlabs)
    query = query.filter(and_(models.TaxSlabs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tax_slabs_deleted = record_to_delete.to_dict()
    else:
        tax_slabs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_slabs_deleted": tax_slabs_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_invoices(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoices,
):
    invoice_number: str = raw_data.invoice_number
    barcode: str = raw_data.barcode
    customer_id: Union[int, float] = raw_data.customer_id
    billing_method: str = raw_data.billing_method
    invoice_date_dt: str = convert_to_datetime(raw_data.invoice_date_dt)
    subtotal: float = raw_data.subtotal
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    tax_total: float = raw_data.tax_total
    additional_charges_total: float = raw_data.additional_charges_total
    grand_total: float = raw_data.grand_total
    is_tax_applied: Union[int, float] = raw_data.is_tax_applied
    status: str = raw_data.status
    created_by: Union[int, float] = raw_data.created_by
    delivery_info: str = raw_data.delivery_info
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "barcode": barcode,
        "subtotal": subtotal,
        "tax_total": tax_total,
        "created_by": created_by,
        "customer_id": customer_id,
        "grand_total": grand_total,
        "created_at_dt": created_at_dt,
        "delivery_info": delivery_info,
        "discount_type": discount_type,
        "updated_at_dt": updated_at_dt,
        "billing_method": billing_method,
        "discount_value": discount_value,
        "invoice_number": invoice_number,
        "is_tax_applied": is_tax_applied,
        "invoice_date_dt": invoice_date_dt,
        "additional_charges_total": additional_charges_total,
    }
    new_invoices = models.Invoices(**record_to_be_added)
    db.add(new_invoices)
    db.commit()
    db.refresh(new_invoices)
    invoices_inserted_record = new_invoices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_inserted_record": invoices_inserted_record},
    }
    return res


async def put_invoices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoicesId,
):
    id: str = raw_data.id
    invoice_number: str = raw_data.invoice_number
    barcode: str = raw_data.barcode
    customer_id: Union[int, float] = raw_data.customer_id
    billing_method: str = raw_data.billing_method
    invoice_date_dt: str = convert_to_datetime(raw_data.invoice_date_dt)
    subtotal: float = raw_data.subtotal
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    tax_total: float = raw_data.tax_total
    additional_charges_total: float = raw_data.additional_charges_total
    grand_total: float = raw_data.grand_total
    is_tax_applied: Union[int, float] = raw_data.is_tax_applied
    status: str = raw_data.status
    created_by: Union[int, float] = raw_data.created_by
    delivery_info: str = raw_data.delivery_info
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))
    invoices_edited_record = query.first()

    if invoices_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "barcode": barcode,
            "subtotal": subtotal,
            "tax_total": tax_total,
            "created_by": created_by,
            "customer_id": customer_id,
            "grand_total": grand_total,
            "created_at_dt": created_at_dt,
            "delivery_info": delivery_info,
            "discount_type": discount_type,
            "updated_at_dt": updated_at_dt,
            "billing_method": billing_method,
            "discount_value": discount_value,
            "invoice_number": invoice_number,
            "is_tax_applied": is_tax_applied,
            "invoice_date_dt": invoice_date_dt,
            "additional_charges_total": additional_charges_total,
        }.items():
            setattr(invoices_edited_record, key, value)

        db.commit()

        db.refresh(invoices_edited_record)

        invoices_edited_record = (
            invoices_edited_record.to_dict()
            if hasattr(invoices_edited_record, "to_dict")
            else vars(invoices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_edited_record": invoices_edited_record},
    }
    return res


async def delete_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoices_deleted = record_to_delete.to_dict()
    else:
        invoices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_deleted": invoices_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """602sCKmtMf6gACFDcoz1GJUkQEEbI0x5hxQeG7-kwfk=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
