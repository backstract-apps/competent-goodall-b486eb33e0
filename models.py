from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ChargeTypes(Base):
    __tablename__ = "charge_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    default_amount = Column(Float, nullable=True)
    is_active = Column(Integer, nullable=True)


class CompanyLicenses(Base):
    __tablename__ = "company_licenses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String)
    address = Column(String, nullable=True)
    contact_number = Column(String, nullable=True)
    generated_token = Column(String, nullable=True)
    activated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Customers(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    contact_number = Column(String, nullable=True)
    email = Column(String, nullable=True)
    address = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class InvoiceCharges(Base):
    __tablename__ = "invoice_charges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_id = Column(Integer, nullable=True)
    charge_type_id = Column(Integer, nullable=True)
    amount = Column(Float, nullable=True)
    description = Column(String, nullable=True)


class InvoiceItems(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_id = Column(Integer, nullable=True)
    product_id = Column(Integer, nullable=True)
    description_override = Column(String, nullable=True)
    quantity = Column(Integer)
    unit_price_override = Column(Float, nullable=True)
    cost_price_snapshot = Column(Float, nullable=True)
    tax_amount = Column(Float, nullable=True)
    discount_type = Column(String, nullable=True)
    discount_value = Column(Float, nullable=True)
    line_total = Column(Float, nullable=True)


class Invoices(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_number = Column(String, nullable=True)
    barcode = Column(String, nullable=True)
    customer_id = Column(Integer, nullable=True)
    billing_method = Column(String, nullable=True)
    invoice_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    subtotal = Column(Float, nullable=True)
    discount_type = Column(String, nullable=True)
    discount_value = Column(Float, nullable=True)
    tax_total = Column(Float, nullable=True)
    additional_charges_total = Column(Float, nullable=True)
    grand_total = Column(Float, nullable=True)
    is_tax_applied = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    created_by = Column(Integer, nullable=True)
    delivery_info = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProductCategories(Base):
    __tablename__ = "product_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)


class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    sku = Column(String, nullable=True)
    barcode = Column(String, nullable=True)
    description = Column(String, nullable=True)
    category_id = Column(Integer, nullable=True)
    unit_price = Column(Float)
    cost_price = Column(Float, nullable=True)
    tax_slab_id = Column(Integer, nullable=True)
    current_stock = Column(Integer, nullable=True)
    allow_negative_stock = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TaxSlabs(Base):
    __tablename__ = "tax_slabs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    percentage = Column(Float)
    is_active = Column(Integer, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    role = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


