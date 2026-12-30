"""For learning only: lets the browser show what is in the database.

A browser can never see a database directly. DevTools shows HTML and requests, nothing more.
These endpoints read the tables, so you can compare a click, its request and its row on one screen.

They need no login, which would be a serious security hole in a real system. So they exist only
when the server starts with TESTER_TOOLS=1, which `python tools/run_app.py` does for you.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.db import get_db
from app.api.models import Base

router = APIRouter(prefix="/dev", tags=["tester tools"])
ROWS_SHOWN = 50


@router.get("/tables")
def list_tables():
    return sorted(Base.metadata.tables)


@router.get("/tables/{name}")
def show_table(name: str, db: Session = Depends(get_db)):
    # Only known table names are accepted, and only reading is possible.
    table = Base.metadata.tables.get(name)
    if table is None:
        raise HTTPException(status_code=404, detail="Unknown table")
    rows = db.execute(select(table).order_by(table.c.id.desc()).limit(ROWS_SHOWN)).mappings()
    return {
        "sql": f"SELECT * FROM {name} ORDER BY id DESC LIMIT {ROWS_SHOWN};",
        "columns": [column.name for column in table.columns],
        "rows": [{**row, "password": "(hidden)"} if "password" in row else {**row} for row in rows],
    }
