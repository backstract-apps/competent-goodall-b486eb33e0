from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ChargeTypes(BaseModel):
    name: str
    default_amount: Optional[float]=None
    is_active: Optional[Union[int, float]]=None


class ReadChargeTypes(BaseModel):
    name: str
    default_amount: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class CompanyLicenses(BaseModel):
    company_name: str
    address: Optional[str]=None
    contact_number: Optional[str]=None
    generated_token: Optional[str]=None
    activated_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCompanyLicenses(BaseModel):
    company_name: str
    address: Optional[str]=None
    contact_number: Optional[str]=None
    generated_token: Optional[str]=None
    activated_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Customers(BaseModel):
    name: str
    contact_number: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCustomers(BaseModel):
    name: str
    contact_number: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class InvoiceCharges(BaseModel):
    invoice_id: Optional[Union[int, float]]=None
    charge_type_id: Optional[Union[int, float]]=None
    amount: Optional[float]=None
    description: Optional[str]=None


class ReadInvoiceCharges(BaseModel):
    invoice_id: Optional[Union[int, float]]=None
    charge_type_id: Optional[Union[int, float]]=None
    amount: Optional[float]=None
    description: Optional[str]=None
    class Config:
        from_attributes = True


class InvoiceItems(BaseModel):
    invoice_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    description_override: Optional[str]=None
    quantity: int
    unit_price_override: Optional[float]=None
    cost_price_snapshot: Optional[float]=None
    tax_amount: Optional[float]=None
    discount_type: Optional[str]=None
    discount_value: Optional[float]=None
    line_total: Optional[float]=None


class ReadInvoiceItems(BaseModel):
    invoice_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    description_override: Optional[str]=None
    quantity: int
    unit_price_override: Optional[float]=None
    cost_price_snapshot: Optional[float]=None
    tax_amount: Optional[float]=None
    discount_type: Optional[str]=None
    discount_value: Optional[float]=None
    line_total: Optional[float]=None
    class Config:
        from_attributes = True


class Invoices(BaseModel):
    invoice_number: Optional[str]=None
    barcode: Optional[str]=None
    customer_id: Optional[Union[int, float]]=None
    billing_method: Optional[str]=None
    invoice_date_dt: Optional[Any]=None
    subtotal: Optional[float]=None
    discount_type: Optional[str]=None
    discount_value: Optional[float]=None
    tax_total: Optional[float]=None
    additional_charges_total: Optional[float]=None
    grand_total: Optional[float]=None
    is_tax_applied: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    delivery_info: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInvoices(BaseModel):
    invoice_number: Optional[str]=None
    barcode: Optional[str]=None
    customer_id: Optional[Union[int, float]]=None
    billing_method: Optional[str]=None
    invoice_date_dt: Optional[Any]=None
    subtotal: Optional[float]=None
    discount_type: Optional[str]=None
    discount_value: Optional[float]=None
    tax_total: Optional[float]=None
    additional_charges_total: Optional[float]=None
    grand_total: Optional[float]=None
    is_tax_applied: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    delivery_info: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductCategories(BaseModel):
    name: str
    description: Optional[str]=None
    is_active: Optional[Union[int, float]]=None


class ReadProductCategories(BaseModel):
    name: str
    description: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Products(BaseModel):
    name: str
    sku: Optional[str]=None
    barcode: Optional[str]=None
    description: Optional[str]=None
    category_id: Optional[Union[int, float]]=None
    unit_price: float
    cost_price: Optional[float]=None
    tax_slab_id: Optional[Union[int, float]]=None
    current_stock: Optional[Union[int, float]]=None
    allow_negative_stock: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    name: str
    sku: Optional[str]=None
    barcode: Optional[str]=None
    description: Optional[str]=None
    category_id: Optional[Union[int, float]]=None
    unit_price: float
    cost_price: Optional[float]=None
    tax_slab_id: Optional[Union[int, float]]=None
    current_stock: Optional[Union[int, float]]=None
    allow_negative_stock: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TaxSlabs(BaseModel):
    name: str
    percentage: float
    is_active: Optional[Union[int, float]]=None


class ReadTaxSlabs(BaseModel):
    name: str
    percentage: float
    is_active: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCustomers(BaseModel):
    name: str = Field(..., max_length=100)
    contact_number: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCustomersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    contact_number: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChargeTypes(BaseModel):
    name: str = Field(..., max_length=50)
    default_amount: Optional[Any]=None
    is_active: Optional[int]=None

    class Config:
        from_attributes = True



class PutChargeTypesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    default_amount: Optional[Any]=None
    is_active: Optional[int]=None

    class Config:
        from_attributes = True



class PostInvoiceCharges(BaseModel):
    invoice_id: Optional[int]=None
    charge_type_id: Optional[int]=None
    amount: Optional[Any]=None
    description: Optional[str]=None

    class Config:
        from_attributes = True



class PutInvoiceChargesId(BaseModel):
    id: str = Field(..., max_length=100)
    invoice_id: Optional[int]=None
    charge_type_id: Optional[int]=None
    amount: Optional[Any]=None
    description: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    name: str = Field(..., max_length=100)
    sku: Optional[str]=None
    barcode: Optional[str]=None
    description: Optional[str]=None
    category_id: Optional[int]=None
    unit_price: Any = Field(...)
    cost_price: Optional[Any]=None
    tax_slab_id: Optional[int]=None
    current_stock: Optional[int]=None
    allow_negative_stock: Optional[int]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    sku: Optional[str]=None
    barcode: Optional[str]=None
    description: Optional[str]=None
    category_id: Optional[int]=None
    unit_price: Any = Field(...)
    cost_price: Optional[Any]=None
    tax_slab_id: Optional[int]=None
    current_stock: Optional[int]=None
    allow_negative_stock: Optional[int]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProductCategories(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    is_active: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutProductCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    is_active: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostInvoiceItems(BaseModel):
    invoice_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    description_override: Optional[str]=None
    quantity: Union[int, float] = Field(...)
    unit_price_override: Optional[Any]=None
    cost_price_snapshot: Optional[Any]=None
    tax_amount: Optional[Any]=None
    discount_type: Optional[str]=None
    discount_value: Optional[Any]=None
    line_total: Optional[Any]=None

    class Config:
        from_attributes = True



class PutInvoiceItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    invoice_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    description_override: Optional[str]=None
    quantity: Union[int, float] = Field(...)
    unit_price_override: Optional[Any]=None
    cost_price_snapshot: Optional[Any]=None
    tax_amount: Optional[Any]=None
    discount_type: Optional[str]=None
    discount_value: Optional[Any]=None
    line_total: Optional[Any]=None

    class Config:
        from_attributes = True



class PostCompanyLicenses(BaseModel):
    company_name: str = Field(..., max_length=255)
    address: Optional[str]=None
    contact_number: Optional[str]=None
    generated_token: Optional[str]=None
    activated_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompanyLicensesId(BaseModel):
    id: str = Field(..., max_length=100)
    company_name: str = Field(..., max_length=255)
    address: Optional[str]=None
    contact_number: Optional[str]=None
    generated_token: Optional[str]=None
    activated_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTaxSlabs(BaseModel):
    name: str = Field(..., max_length=50)
    percentage: Any = Field(...)
    is_active: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutTaxSlabsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    percentage: Any = Field(...)
    is_active: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInvoices(BaseModel):
    invoice_number: Optional[str]=None
    barcode: Optional[str]=None
    customer_id: Optional[Union[int, float]]=None
    billing_method: Optional[str]=None
    invoice_date_dt: Optional[str]=None
    subtotal: Optional[Any]=None
    discount_type: Optional[str]=None
    discount_value: Optional[Any]=None
    tax_total: Optional[Any]=None
    additional_charges_total: Optional[Any]=None
    grand_total: Optional[Any]=None
    is_tax_applied: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    delivery_info: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInvoicesId(BaseModel):
    id: str = Field(..., max_length=100)
    invoice_number: Optional[str]=None
    barcode: Optional[str]=None
    customer_id: Optional[Union[int, float]]=None
    billing_method: Optional[str]=None
    invoice_date_dt: Optional[str]=None
    subtotal: Optional[Any]=None
    discount_type: Optional[str]=None
    discount_value: Optional[Any]=None
    tax_total: Optional[Any]=None
    additional_charges_total: Optional[Any]=None
    grand_total: Optional[Any]=None
    is_tax_applied: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    delivery_info: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCustomersIdQueryParams(BaseModel):
    """Query parameter validation for get_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCustomersIdQueryParams(BaseModel):
    """Query parameter validation for delete_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChargeTypesIdQueryParams(BaseModel):
    """Query parameter validation for get_charge_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvoiceChargesIdQueryParams(BaseModel):
    """Query parameter validation for get_invoice_charges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoiceChargesIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoice_charges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChargeTypesIdQueryParams(BaseModel):
    """Query parameter validation for delete_charge_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvoiceItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_invoice_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoiceItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoice_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTaxSlabsIdQueryParams(BaseModel):
    """Query parameter validation for get_tax_slabs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for get_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompanyLicensesIdQueryParams(BaseModel):
    """Query parameter validation for get_company_licenses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompanyLicensesIdQueryParams(BaseModel):
    """Query parameter validation for delete_company_licenses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTaxSlabsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tax_slabs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
