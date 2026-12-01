from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_sys_db
from app.core.dependencies import get_current_user
from app.models.user import UserMd
from app.schemas.job import JobStatusResponse
from app.services.job_service import job_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
    session: AsyncSession = Depends(get_sys_db),
    current_user: UserMd = Depends(get_current_user),
):
    return await job_service.get_job_status(session, job_id, current_user=current_user)

