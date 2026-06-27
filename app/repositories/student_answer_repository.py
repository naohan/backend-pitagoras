from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.answer import StudentAnswer
from app.repositories.base import BaseRepository


class StudentAnswerRepository(BaseRepository[StudentAnswer]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, StudentAnswer)

    def get_by_exam_and_question(
        self,
        student_exam_id: int,
        question_id: int,
    ) -> StudentAnswer | None:
        stmt = select(StudentAnswer).where(
            StudentAnswer.student_exam_id == student_exam_id,
            StudentAnswer.question_id == question_id,
        )
        return self._session.scalars(stmt).first()
