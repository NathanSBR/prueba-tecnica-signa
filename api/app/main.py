from datetime import date
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, field_validator
from sqlalchemy import create_engine, Column, Integer, String, Date
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# ---------------------------
# Configuración base de API
# ---------------------------
app = FastAPI(title="SignaIP API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # en prod restringe
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------
# Base de datos (SQLite)
# ---------------------------
SQLALCHEMY_DATABASE_URL = "sqlite:///./brands.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------------------
# Modelo SQLAlchemy
# ---------------------------
class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)
    brand_name = Column(String(200), nullable=False, index=True)
    owner = Column(String(200), nullable=False)
    application_number = Column(String(100), nullable=False, unique=True)
    country = Column(String(100), nullable=False)
    nice_class = Column(String(20), nullable=False)      # Clase de Niza (ej: 35)
    status = Column(String(50), nullable=False)          # filed/registered/refused/etc.
    filing_date = Column(Date, nullable=False)
    registration_date = Column(Date, nullable=True)
    notes = Column(String(1000), nullable=True)

Base.metadata.create_all(bind=engine)

# ---------------------------
# Esquemas Pydantic
# ---------------------------
class BrandBase(BaseModel):
    brand_name: str
    owner: str
    application_number: str
    country: str
    nice_class: str
    status: str
    filing_date: date
    registration_date: Optional[date] = None
    notes: Optional[str] = None

    @field_validator("brand_name", "owner", "application_number", "country", "nice_class", "status")
    @classmethod
    def not_empty(cls, v: str):
        if not v or not v.strip():
            raise ValueError("Campo requerido")
        return v.strip()

class BrandCreate(BrandBase):
    pass

class BrandUpdate(BaseModel):
    brand_name: Optional[str] = None
    owner: Optional[str] = None
    application_number: Optional[str] = None
    country: Optional[str] = None
    nice_class: Optional[str] = None
    status: Optional[str] = None
    filing_date: Optional[date] = None
    registration_date: Optional[date] = None
    notes: Optional[str] = None

class BrandOut(BrandBase):
    id: int
    model_config = ConfigDict(from_attributes=True)  # Pydantic v2

# ---------------------------
# Endpoints
# ---------------------------
@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/brands", response_model=BrandOut, status_code=201)
def create_brand(payload: BrandCreate, db: Session = Depends(get_db)):
    # Validación de duplicados por application_number
    existing = db.query(Brand).filter(Brand.application_number == payload.application_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="application_number ya existe")

    brand = Brand(**payload.model_dump())
    db.add(brand)
    db.commit()
    db.refresh(brand)
    return brand

@app.get("/brands", response_model=List[BrandOut])
def list_brands(db: Session = Depends(get_db), q: Optional[str] = None):
    query = db.query(Brand).order_by(Brand.id.desc())
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Brand.brand_name.ilike(like)) |
            (Brand.owner.ilike(like)) |
            (Brand.application_number.ilike(like)) |
            (Brand.country.ilike(like)) |
            (Brand.nice_class.ilike(like)) |
            (Brand.status.ilike(like))
        )
    return query.all()

@app.get("/brands/{brand_id}", response_model=BrandOut)
def get_brand(brand_id: int, db: Session = Depends(get_db)):
    brand = db.get(Brand, brand_id)
    if not brand:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    return brand

@app.put("/brands/{brand_id}", response_model=BrandOut)
def update_brand(brand_id: int, payload: BrandUpdate, db: Session = Depends(get_db)):
    brand = db.get(Brand, brand_id)
    if not brand:
        raise HTTPException(status_code=404, detail="Registro no encontrado")

    data = payload.model_dump(exclude_unset=True)

    # Si cambia application_number, validar duplicado
    if "application_number" in data:
        exists = db.query(Brand).filter(
            Brand.application_number == data["application_number"],
            Brand.id != brand_id
        ).first()
        if exists:
            raise HTTPException(status_code=400, detail="application_number ya existe")

    for k, v in data.items():
        setattr(brand, k, v)
    db.commit()
    db.refresh(brand)
    return brand

@app.delete("/brands/{brand_id}", status_code=204)
def delete_brand(brand_id: int, db: Session = Depends(get_db)):
    brand = db.get(Brand, brand_id)
    if not brand:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    db.delete(brand)
    db.commit()
    return None
