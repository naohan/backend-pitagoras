from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.exam import ExamTemplate, ExamTemplateQuestion
from app.models.question import Question
from app.repositories.base import BaseRepository


class ExamTemplateRepository(BaseRepository[ExamTemplate]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, ExamTemplate)

    def get_with_questions(self, template_id: int) -> ExamTemplate | None:
        stmt = (
            select(ExamTemplate)
            .where(ExamTemplate.id == template_id)
            .options(
                selectinload(ExamTemplate.template_questions)
                .selectinload(ExamTemplateQuestion.question)
                .selectinload(Question.options)
            )
        )
        return self._session.scalars(stmt).first()

    def list_by_admission_process_id(
        self,
        admission_process_id: int,
        *,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = False,
    ) -> Sequence[ExamTemplate]:
        stmt = select(ExamTemplate).where(
            ExamTemplate.admission_process_id == admission_process_id
        )
        if active_only:
            stmt = stmt.where(ExamTemplate.is_active.is_(True))
        stmt = stmt.offset(skip).limit(limit)
        return self._session.scalars(stmt).all()
