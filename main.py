from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import SessionLocal, engine

# Criar tabelas no banco
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Meu Site API com Banco de Dados", version="1.0.0")

# Dependência para conexão com o banco
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"mensagem": "API rodando com SQLite!"}

@app.post("/itens/", response_model=schemas.ItemOut)
def criar_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    db_item = models.Item(nome=item.nome, preco=item.preco)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@app.get("/itens/", response_model=list[schemas.ItemOut])
def listar_itens(db: Session = Depends(get_db)):
    return db.query(models.Item).all()

@app.get("/itens/{item_id}", response_model=schemas.ItemOut)
def buscar_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    return item
