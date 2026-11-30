from datetime import datetime
from typing import List, Optional, Tuple, Any
from sqlalchemy import func, or_, select, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.megawan_metronet import MegawanMetronetMd
from app.schemas.megawan_metronet import MegawanFilterParams
from app.repositories.base_repo import BaseRepository
from app.repositories.thbi_access_repo import thbi_access_repo
from app.core.timezone import now_vietnam
from app.constant import constant as SC

class MegawanMetronetRepo(BaseRepository[MegawanMetronetMd]):
    def __init__(self):
        super().__init__(MegawanMetronetMd)

    def _build_filter_conditions(self, filters: MegawanFilterParams) -> list:
        conditions = []

        if filters.loai_hinh_tb:
            conditions.append(MegawanMetronetMd.loai_hinh_tb.ilike(f"%{filters.loai_hinh_tb.strip()}%"))
        if filters.ten_th_bao:
            conditions.append(MegawanMetronetMd.ten_th_bao.ilike(f"%{filters.ten_th_bao.strip()}%"))
        if filters.dia_chi:
            conditions.append(MegawanMetronetMd.dia_chi.ilike(f"%{filters.dia_chi.strip()}%"))
        if filters.loai_kenh:
            conditions.append(MegawanMetronetMd.loai_kenh.ilike(f"%{filters.loai_kenh.strip()}%"))
        if filters.svlan_cvlan:
            conditions.append(MegawanMetronetMd.svlan_cvlan.ilike(f"%{filters.svlan_cvlan.strip()}%"))
        if filters.ten_thbi:
            conditions.append(MegawanMetronetMd.ten_thbi.ilike(f"%{filters.ten_thbi.strip()}%"))

        if filters.all_search and filters.all_search.strip():
            kw = f"%{filters.all_search.strip()}%"
            conditions.append(
                or_(
                    MegawanMetronetMd.last_update.ilike(kw),
                    MegawanMetronetMd.ma_tb.ilike(kw),
                    MegawanMetronetMd.ma_lt_ma_tb_sub.ilike(kw),
                    MegawanMetronetMd.ten_th_bao.ilike(kw),
                    MegawanMetronetMd.dia_chi.ilike(kw),
                    MegawanMetronetMd.diem_cuoi.ilike(kw),
                    MegawanMetronetMd.svlan_cvlan.ilike(kw),
                    MegawanMetronetMd.ten_thbi.ilike(kw),
                    MegawanMetronetMd.ip_thbi.ilike(kw),
                    MegawanMetronetMd.port_thbi.ilike(kw),
                    MegawanMetronetMd.upe.ilike(kw),
                    MegawanMetronetMd.ip_kh.ilike(kw),
                    MegawanMetronetMd.ip_gw.ilike(kw),
                    MegawanMetronetMd.loai_hinh_tb.ilike(kw),
                    MegawanMetronetMd.toc_do.ilike(kw),
                    MegawanMetronetMd.loai_kenh.ilike(kw),
                    MegawanMetronetMd.trang_thai.ilike(kw),
                    MegawanMetronetMd.cap_odf.ilike(kw),
                    MegawanMetronetMd.ghi_chu.ilike(kw),
                )
            )

        return conditions

    async def get_filtered_records(
        self,
        session: AsyncSession,
        filters: MegawanFilterParams,
        skip: int = 0,
        limit: int = 20,
        sort_by: Optional[str] = None,
        sort_desc: bool = False,
    ) -> Tuple[List[MegawanMetronetMd], int]:
        conditions = self._build_filter_conditions(filters)

        # Count total
        count_stmt = select(func.count()).select_from(MegawanMetronetMd)
        if conditions:
            count_stmt = count_stmt.where(*conditions)
        total_res = await session.execute(count_stmt)
        total = total_res.scalar_one() or 0

        # Data query
        query = select(MegawanMetronetMd)
        if conditions:
            query = query.where(*conditions)

        # Sorting
        if sort_by and hasattr(MegawanMetronetMd, sort_by):
            sort_col = getattr(MegawanMetronetMd, sort_by)
            query = query.order_by(desc(sort_col) if sort_desc else asc(sort_col))
        else:
            query = query.order_by(desc(MegawanMetronetMd.id))

        query = query.offset(skip).limit(limit)
        result = await session.execute(query)
        items = list(result.scalars().all())

        return items, total

    async def get_all_by_filters_stream(
        self,
        session: AsyncSession,
        filters: MegawanFilterParams,
    ) -> List[MegawanMetronetMd]:
        """Fetch all matching records for report export."""
        conditions = self._build_filter_conditions(filters)
        query = select(MegawanMetronetMd)
        if conditions:
            query = query.where(*conditions)
        query = query.order_by(asc(MegawanMetronetMd.id))
        result = await session.execute(query)
        return list(result.scalars().all())

    @staticmethod
    def _normalize_val(val: Any) -> str:
        if val is None:
            return ""
        return str(val).strip()

    @classmethod
    def _is_same_last_update(cls, val1: Any, val2: Any) -> bool:
        s1 = cls._normalize_val(val1)
        s2 = cls._normalize_val(val2)
        if s1 == s2:
            return True

        # Retry by Parse datetimes
        dt1 = None
        dt2 = None
        for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
            try:
                dt1 = datetime.strptime(s1, fmt)
                break
            except Exception:
                pass
        for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
            try:
                dt2 = datetime.strptime(s2, fmt)
                break
            except Exception:
                pass
        if dt1 is not None and dt2 is not None and abs((dt1 - dt2).total_seconds()) <= 1.0:
            return True

        return False

    async def bulk_create(
        self,
        session: AsyncSession,
        records: List[dict]
    ) -> int:
        """Bulk insert records for fast Excel import."""
        if not records:
            return 0
        valid_cols = {c.name for c in MegawanMetronetMd.__table__.columns if c.name != SC.K_ID}
        now = now_vietnam()
        now_str = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        clean_records = []
        for rec in records:
            clean_rec = {
                k: v for k, v in rec.items()
                if k in valid_cols and k not in {SC.K_CREATE_AT, SC.K_UPDATE_AT, SC.K_LAST_UPDATE}
            }
            clean_rec[SC.K_LAST_UPDATE] = now_str
            clean_rec[SC.K_CREATE_AT] = now
            clean_rec[SC.K_UPDATE_AT] = now
            clean_records.append(clean_rec)
        objects = [MegawanMetronetMd(**rec) for rec in clean_records if rec]
        session.add_all(objects)
        await session.flush()
        return len(objects)

    async def upsert_by_id(
        self,
        session: AsyncSession,
        record_dict: dict,
    ) -> str:
        """Insert or update a record based on the 'id' field.
        """
        valid_cols = {c.name for c in MegawanMetronetMd.__table__.columns}
        skip_on_update = {SC.K_ID, SC.K_CREATE_AT, SC.K_UPDATE_AT, SC.K_LAST_UPDATE}

        raw_id = record_dict.get(SC.K_ID)
        record_id = None
        if raw_id is not None and str(raw_id).strip() != "":
            try:
                record_id = int(str(raw_id).strip())
            except (ValueError, TypeError):
                record_id = None

        if record_id is not None:
            existing = await session.get(MegawanMetronetMd, record_id)
            if existing:
                # 1. Kiểm tra tính nhất quán dữ liệu (last_update trong input phải khớp với DB)
                input_last_update = record_dict.get(SC.K_LAST_UPDATE)
                if not self._is_same_last_update(input_last_update, existing.last_update):
                    raise ValueError(
                        f"Data not consistent (id={record_id}): 'last_update' in file Excel "
                        f"('{self._normalize_val(input_last_update)}') not match DB "
                        f"('{self._normalize_val(existing.last_update)}')."
                    )

                # 2. Kiểm tra xem các trường khác có thay đổi giá trị thực tế hay không
                has_difference = False
                for col in valid_cols:
                    if col in skip_on_update:
                        continue
                    if col in record_dict:
                        db_val = self._normalize_val(getattr(existing, col, None))
                        input_val = self._normalize_val(record_dict[col])
                        if db_val != input_val:
                            has_difference = True
                            break

                # Nếu dữ liệu tương đồng, không thực hiện update
                if not has_difference:
                    return SC.K_UNCHANGE

                # 3. Thực hiện update: cập nhật các trường và gán last_update theo thời điểm hiện tại
                now = now_vietnam()
                now_str = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
                for k, v in record_dict.items():
                    if k not in skip_on_update and k in valid_cols:
                        setattr(existing, k, v)
                existing.last_update = now_str
                existing.update_at = now
                await session.flush()

                return SC.K_UPDATE

        # Insert new (không ghi id — để auto-increment xử lý; last_update lấy thời điểm hiện tại)
        now = now_vietnam()
        now_str = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        insert_cols = {
            k: v for k, v in record_dict.items()
            if k in valid_cols and k not in {SC.K_ID, SC.K_CREATE_AT, SC.K_UPDATE_AT, SC.K_LAST_UPDATE}
        }
        insert_cols[SC.K_LAST_UPDATE] = now_str
        insert_cols[SC.K_CREATE_AT] = now
        insert_cols[SC.K_UPDATE_AT] = now
        obj = MegawanMetronetMd(**insert_cols)
        session.add(obj)
        await session.flush()

        return SC.K_INSERT

    async def delete_by_id(
        self,
        session: AsyncSession,
        record_id,
    ) -> bool:
        """Delete a record by its primary key id.

        Returns True if delete, False if not found or id invalid.
        """
        if record_id is None or str(record_id).strip() == "":
            return False
        try:
            pk = int(record_id)
            obj = await session.get(MegawanMetronetMd, pk)
            if obj:
                await session.delete(obj)
                await session.flush()
                return True
        except (ValueError, TypeError):
            pass
        return False


    async def get_distinct_field_options(self, session: AsyncSession) -> dict[str, List[str]]:
        cols = {
            SC.K_LOAI_HINH_TB: MegawanMetronetMd.loai_hinh_tb,
            SC.K_LOAI_KENH: MegawanMetronetMd.loai_kenh,
            SC.K_TRANG_THAI: MegawanMetronetMd.trang_thai,
        }
        result: dict[str, List[str]] = {}
        for key, col in cols.items():
            query = (
                select(col)
                .where(col.isnot(None), col != "")
                .distinct()
                .order_by(col)
            )
            rows = await session.execute(query)
            distinct_values = sorted(list({str(r[0]).strip() for r in rows.all() if r[0] and str(r[0]).strip()}))
            result[key] = distinct_values

        #
        result["ten_thbi"] = await thbi_access_repo.get_distinct_devices(session)

        return result


megawan_metronet_repo = MegawanMetronetRepo()

