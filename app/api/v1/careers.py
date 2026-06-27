from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.helpers import apply_update, not_found
from app.core.dependencies import get_db
from app.models.academic import Career
from app.repositories.career_repository import CareerRepository
from app.schemas.career import CareerCreate, CareerResponse, CareerUpdate

router = APIRouter(prefix="/careers", tags=["Careers"])


@router.get("", response_model=list[CareerResponse])
def list_careers(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False,
    university_id: int | None = None,
    db: Session = Depends(get_db),
) -> list[Career]:
    repo = CareerRepository(db)
    if university_id is not None:
        return list(
            repo.list_by_university_id(
                university_id,
                skip=skip,
                limit=limit,
                active_only=active_only,
            )
        )
    return list(repo.list_all(skip=skip, limit=limit, active_only=active_only))


@router.get("/{career_id}", response_model=CareerResponse)
def get_career(
    career_id: int,
    db: Session = Depends(get_db),
) -> Career:
    entity = CareerRepository(db).get_by_id(career_id)
    if entity is None:
        raise not_found("Career", career_id)
    return entity


@router.post("", response_model=CareerResponse, status_code=status.HTTP_201_CREATED)
def create_career(
    payload: CareerCreate,
    db: Session = Depends(get_db),
) -> Career:
    repo = CareerRepository(db)
    entity = Career(**payload.model_dump())
    repo.create(entity)
    db.commit()
    db.refresh(entity)
    return entity


@router.put("/{career_id}", response_model=CareerResponse)
def update_career(
    career_id: int,
    payload: CareerUpdate,
    db: Session = Depends(get_db),
) -> Career:
    repo = CareerRepository(db)
    entity = repo.get_by_id(career_id)
    if entity is None:
        raise not_found("Career", career_id)
    apply_update(entity, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(entity)
    return entity


@router.delete("/{career_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_career(
    career_id: int,
    db: Session = Depends(get_db),
) -> Response:
    repo = CareerRepository(db)
    if not repo.delete_by_id(career_id):
        raise not_found("Career", career_id)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
