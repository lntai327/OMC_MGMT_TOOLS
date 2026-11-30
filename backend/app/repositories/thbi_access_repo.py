from collections import defaultdict
from typing import Any, Dict, List
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.constant import constant as SC
from app.models.thbi_access import ThbiAccessMd
from app.repositories.base_repo import BaseRepository
from app.core.timezone import now_vietnam


class ThbiAccessRepo(BaseRepository[ThbiAccessMd]):
    def __init__(self):
        super().__init__(ThbiAccessMd)

    @staticmethod
    def _normalize_val(val: Any) -> str:
        if val is None:
            return ""
        return str(val).strip()

    async def get_distinct_devices(self, session: AsyncSession) -> List[str]:
        query = (
            select(ThbiAccessMd.ten_he_thong)
            .where(
                ThbiAccessMd.ten_he_thong.isnot(None),
                ThbiAccessMd.ten_he_thong != "",
            )
            .distinct()
            .order_by(ThbiAccessMd.ten_he_thong)
        )
        rows = await session.execute(query)
        return sorted(list({str(r[0]).strip() for r in rows.all() if r[0] and str(r[0]).strip()}))

    async def sync_records_by_ten_he_thong(
        self,
        session: AsyncSession,
        excel_records: Dict[str, Dict[str, Any]],
    ) -> Dict[str, int]:
        # 1. Lấy tất cả bản ghi hiện có trong DB
        query = select(ThbiAccessMd)
        res = await session.execute(query)
        db_items = list(res.scalars().all())

        # Nhóm theo ten_he_thong chuẩn hóa
        db_map: Dict[str, List[ThbiAccessMd]] = defaultdict(list)
        for item in db_items:
            ten_he_thong = str(item.ten_he_thong).strip() if item.ten_he_thong else ""
            db_map[ten_he_thong].append(item)

        excel_keys = set(excel_records.keys())
        now = now_vietnam()

        inserted_count = 0
        updated_count = 0
        deleted_count = 0
        unchanged_count = 0

        # 2. Xử lý Thêm mới hoặc Cập nhật
        for ten_he_thong, new_data in excel_records.items():
            new_ma_csht = new_data.get(SC.K_MA_CSHT)
            new_chuc_nang = new_data.get(SC.K_CHUC_NANG)
            new_ip = new_data.get(SC.K_IP)
            new_dong = new_data.get(SC.K_DONG)

            if ten_he_thong in db_map and db_map[ten_he_thong]:
                # Có trong Excel và đồng thời có trong DB -> Kiểm tra có khác biệt thực tế trước khi cập nhật
                existing = db_map[ten_he_thong][0]

                has_difference = (
                    self._normalize_val(existing.ma_csht) != self._normalize_val(new_ma_csht)
                    or self._normalize_val(existing.chuc_nang) != self._normalize_val(new_chuc_nang)
                    or self._normalize_val(existing.ip) != self._normalize_val(new_ip)
                    or self._normalize_val(existing.dong) != self._normalize_val(new_dong)
                )

                if has_difference:
                    existing.ma_csht = new_ma_csht
                    existing.chuc_nang = new_chuc_nang
                    existing.ip = new_ip
                    existing.dong = new_dong
                    existing.update_at = now
                    updated_count += 1
                else:
                    unchanged_count += 1

                # Nếu trong DB trước đó có nhiều hơn 1 record trùng ten_he_thong này, xóa các record thừa
                for extra in db_map[ten_he_thong][1:]:
                    await session.delete(extra)
                    deleted_count += 1
            else:
                # Có trong Excel nhưng không có trong DB -> Thêm mới vào DB
                new_obj = ThbiAccessMd(
                    ma_csht=new_ma_csht,
                    ten_he_thong=ten_he_thong,
                    chuc_nang=new_chuc_nang,
                    ip=new_ip,
                    dong=new_dong,
                    create_at=now,
                    update_at=now,
                )
                session.add(new_obj)
                inserted_count += 1

        # 3. Xử lý Xóa: Không có trong file Excel nhưng có trong DB -> Xóa khỏi DB
        for db_key, items in db_map.items():
            if db_key not in excel_keys:
                for item in items:
                    await session.delete(item)
                    deleted_count += 1

        await session.flush()

        return {
            SC.K_INSERT: inserted_count,
            SC.K_UPDATE: updated_count,
            SC.K_DELETE: deleted_count,
            SC.K_UNCHANGE: unchanged_count,
        }


thbi_access_repo = ThbiAccessRepo()
