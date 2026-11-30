from datetime import timezone
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.core.timezone import format_vietnam, now_vietnam
from app.repositories.megawan_metronet_repo import megawan_metronet_repo
from app.schemas.megawan_metronet import (
    MegawanCreate,
    MegawanUpdate,
    MegawanFilterParams,
    MegawanResponse,
    MegawanFieldOptions,
)
from app.schemas.common import PaginationParams, PaginatedResponse
from app.constant import constant as SC

class MegawanMetronetService:
    async def get_records(
        self,
        session: AsyncSession,
        filters: MegawanFilterParams,
        pagination: PaginationParams,
    ) -> PaginatedResponse[MegawanResponse]:
        skip = (pagination.page - 1) * pagination.page_size
        items, total = await megawan_metronet_repo.get_filtered_records(
            session=session,
            filters=filters,
            skip=skip,
            limit=pagination.page_size,
            sort_by=pagination.sort_by,
            sort_desc=pagination.sort_desc,
        )

        total_pages = (total + pagination.page_size - 1) // pagination.page_size if total > 0 else 0

        return PaginatedResponse(
            items=[MegawanResponse.model_validate(item) for item in items],
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=total_pages,
        )

    async def get_by_id(self, session: AsyncSession, record_id: int) -> MegawanResponse:
        record = await megawan_metronet_repo.get(session, record_id)
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
        return MegawanResponse.model_validate(record)

    async def create(self, session: AsyncSession, data: MegawanCreate) -> MegawanResponse:
        record_dict = data.model_dump(exclude_unset=True)
        now = now_vietnam()
        record_dict[SC.K_LAST_UPDATE] = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]  # Format to milliseconds
        record_dict[SC.K_CREATE_AT] = now
        record_dict[SC.K_UPDATE_AT] = now

        created = await megawan_metronet_repo.create(session, record_dict)
        return MegawanResponse.model_validate(created)

    async def update(self, session: AsyncSession, record_id: int, data: MegawanUpdate) -> MegawanResponse:
        record = await megawan_metronet_repo.get(session, record_id)
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")

        # Optimistic locking check using update_at timestamp to prevent lost updates
        if data.expect_update_at and record.update_at:
            rec_ts = (
                record.update_at.timestamp()
                if record.update_at.tzinfo
                else record.update_at.replace(tzinfo=timezone.utc).timestamp()
            )
            exp_ts = (
                data.expect_update_at.timestamp()
                if data.expect_update_at.tzinfo
                else data.expect_update_at.replace(tzinfo=timezone.utc).timestamp()
            )
            if abs(rec_ts - exp_ts) > 0.001:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Bản ghi đã được người dùng khác cập nhật trước đó. Tải lại dữ liệu trước khi sửa đổi.",
                )
        elif (
            data.expect_last_update
            and record.last_update
            and record.last_update != data.expect_last_update
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Bản ghi đã được người dùng khác cập nhật trước đó. Tải lại dữ liệu trước khi sửa đổi.",
            )

        record_dict = data.model_dump(
            exclude_unset=True,
            exclude={SC.K_EXPECT_LAST_UPDATE, SC.K_EXPECT_UPDATE_AT}
        )
        now = now_vietnam()
        record_dict[SC.K_LAST_UPDATE] = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]  # Format to milliseconds
        record_dict[SC.K_UPDATE_AT] = now

        update = await megawan_metronet_repo.update(session, record_id, record_dict)
        return MegawanResponse.model_validate(update)

    async def delete(self, session: AsyncSession, record_id: int) -> bool:
        record = await megawan_metronet_repo.get(session, record_id)
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")

        return await megawan_metronet_repo.delete(session, record_id)

    async def get_field_options(self, session: AsyncSession) -> MegawanFieldOptions:
        data = await megawan_metronet_repo.get_distinct_field_options(session)
        return MegawanFieldOptions(**data)


megawan_metronet_service = MegawanMetronetService()

