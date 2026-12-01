from typing import List

from backend.models.bts.gnodeb5g import Gnodeb5gMd
from backend.repositories.base_repo import BaseRepository
from backend.repositories.base_service import BaseService
from share.constant import constant as SC
from share.util.logger_util import LoggerUtil

class Gnodeb5gRepo(BaseRepository[Gnodeb5gMd]):
    """Data access layer."""

    def __init__(self) -> None:
        super().__init__(Gnodeb5gMd)

    def _get_unique_key_column_dict(self) -> dict:
        return {
            Gnodeb5gMd.ten_he_thong: SC.K_TEN_HE_THONG
        }

class ExcelGnodeb5gService(BaseService):
    """Business logic layer."""

    _model_class = Gnodeb5gMd

    def __init__(self) -> None:
        self._repo = Gnodeb5gRepo()
        self.gnodeb5g_items_list_all = []

    def _get_excel_config(self):
        return (SC.K_EXCEL_GNODEB5G_KEY, SC.K_SHEET_GNODEB5G_KEY, 1)

    def _get_unique_record_key(self) -> List:
        return [SC.K_TEN_HE_THONG,]

    def _get_data_payload_key(self) -> List:
        return [
            SC.K_TRANG_THAI_HDONG,
            SC.K_MA_CSHT,
            SC.K_TEN_HE_THONG,
            SC.K_TEN_QUAN_LY,
            SC.K_LOAI_TRAM,
            SC.K_BG_TAN,
            SC.K_NGAY_DUYET,
            SC.K_SERVICE_IP,
            SC.K_MORAN,
            SC.K_OAM_IP,

            SC.K_IP_GW_OAM,
            SC.K_SERVICE_IP_GW,
            SC.K_SERVICE_VLAN,
            SC.K_OAM_VLAN,
        ]

    def _filter_record(self, record: dict) -> bool:
        """Only keep records with ...."""
        return str(record.get(SC.K_TRANG_THAI_HDONG, "")).lower() == "onair"

    def load(self) -> List[dict]:
        ret: List[Gnodeb5gMd] = self._repo.get_all()

        all_record: List[dict] = [record.to_dict() for record in ret]

        for item in all_record:
            ten_hthong = str(item[SC.K_TEN_HE_THONG])

            item[SC.K_TEN_HE_THONG_COMPACT] = (
                ten_hthong[2:].replace("-", "").replace("_", "")
                if ten_hthong
                else ""
            )

        self.gnodeb5g_items_list_all = list(all_record) if all_record else []