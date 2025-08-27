from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db import get_session
from app.models import Answer, Question
from app.schemas import (
    AnswerCreate,
    AnswerRead,
    QuestionCreate,
    QuestionRead,
    QuestionWithAnswers,
)

router = APIRouter()


@router.get("/questions/", response_model=List[QuestionRead])
async def get_questions(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Question))
    questions = result.scalars().all()
    return questions


@router.post("/questions/", response_model=QuestionRead, status_code=201)
async def create_question(
    question: QuestionCreate, session: AsyncSession = Depends(get_session)
):
    new_question = Question(text=question.text)
    session.add(new_question)
    await session.commit()
    await session.refresh(new_question)
    return new_question


@router.get("/questions/{id}", response_model=QuestionWithAnswers)
async def get_question(id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Question)
        .where(Question.id == id)
        .options(selectinload(Question.answers))
    )
    question = result.scalars().first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    return question


@router.delete("/questions/{id}", status_code=204)
async def delete_question(id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Question).where(Question.id == id))
    question = result.scalars().first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    await session.delete(question)
    await session.commit()


@router.post("/questions/{id}/answers/", response_model=AnswerRead, status_code=201)
async def create_answer_for_question(
    id: int, answer: AnswerCreate, session: AsyncSession = Depends(get_session)
):
    result = await session.execute(select(Question).where(Question.id == id))
    question = result.scalars().first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    new_answer = Answer(**answer.model_dump(), question_id=id)
    session.add(new_answer)
    await session.commit()
    await session.refresh(new_answer)
    return new_answer


@router.get("/answers/{id}", response_model=AnswerRead)
async def get_answer(id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Answer).where(Answer.id == id))
    answer = result.scalars().first()
    if not answer:
        raise HTTPException(status_code=404, detail="Answer not found")
    return answer


@router.delete("/answers/{id}", status_code=204)
async def delete_answer(id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Answer).where(Answer.id == id))
    answer = result.scalars().first()
    if not answer:
        raise HTTPException(status_code=404, detail="Answer not found")
    await session.delete(answer)
    await session.commit()
