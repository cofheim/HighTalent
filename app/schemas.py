import datetime
from pydantic import BaseModel, ConfigDict, Field


class AnswerBase(BaseModel):
    text: str = Field(..., min_length=1)
    user_id: str


class AnswerCreate(AnswerBase):
    pass


class AnswerRead(AnswerBase):
    id: int
    question_id: int
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


class QuestionBase(BaseModel):
    text: str = Field(..., min_length=1)


class QuestionCreate(QuestionBase):
    pass


class QuestionRead(QuestionBase):
    id: int
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


class QuestionWithAnswers(QuestionRead):
    answers: list[AnswerRead] = []
