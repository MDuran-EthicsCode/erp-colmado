from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Record
from app.schemas import RecordCreate, RecordRead, RecordUpdate

router = APIRouter(prefix='/api/product', tags=['product'])


def _get_or_404(db: Session, record_id: int) -> Record:
    try:
        record = db.get(Record, record_id)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Database error while reading the product.',
        )
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found.')
    return record


@router.get('', response_model=list[RecordRead])
def list_records(db: Session = Depends(get_db)) -> list[Record]:
    try:
        return list(db.scalars(select(Record).order_by(Record.id)).all())
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Database error while listing products.',
        )


@router.get('/{record_id}', response_model=RecordRead)
def get_record(record_id: int, db: Session = Depends(get_db)) -> Record:
    return _get_or_404(db, record_id)


@router.post('', response_model=RecordRead, status_code=status.HTTP_201_CREATED)
def create_record(payload: RecordCreate, db: Session = Depends(get_db)) -> Record:
    record = Record(**payload.model_dump())
    try:
        db.add(record)
        db.commit()
        db.refresh(record)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Database error while creating the product.',
        )
    return record


@router.put('/{record_id}', response_model=RecordRead, status_code=status.HTTP_200_OK)
def update_record(record_id: int, payload: RecordUpdate, db: Session = Depends(get_db)) -> Record:
    record = _get_or_404(db, record_id)
    for key, value in payload.model_dump().items():
        setattr(record, key, value)
    try:
        db.commit()
        db.refresh(record)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Database error while updating the product.',
        )
    return record


@router.delete('/{record_id}', status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_record(record_id: int, db: Session = Depends(get_db)) -> Response:
    record = _get_or_404(db, record_id)
    try:
        db.delete(record)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Database error while deleting the product.',
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
