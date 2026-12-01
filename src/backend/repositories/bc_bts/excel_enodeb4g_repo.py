from typing import List

from backend.models.bts.enodeb4g import Enodeb4gMd
from backend.repositories.base_repo import BaseRepository
from backend.repositories.base_service import BaseService
from share.constant import constant as SC
from share.util.logger_util import LoggerUtil

class Enodeb4gRepo(BaseRepository[Enodeb4gMd]):
    """Data access layer."""

    def __init__(self) -> None:
        super().__init__(Enodeb4gMd)

    def _get_unique_key_column_dict(self) -> dict:
        return {
            Enodeb4gMd.ten_he_thong: SC.K_TEN_HE_THONG
        }

class ExcelEnodeb4gService(BaseService):
    """Business logic layer."""

    _model_class = Enodeb4gMd

    def __init__(self) -> None:
        self._repo = Enodeb4gRepo()
        self.enodeb4g_items_list_all = []

    def _get_excel_config(self):
        return (SC.K_EXCEL_ENODEB4G_KEY, SC.K_SHEET_ENODEB4G_KEY, 1)

    def _get_unique_record_key(self) -> List:
        return [SC.K_TEN_HE_THONG,]

    def _get_data_payload_key(self) -> List:
        return [
            SC.K_TRANG_THAI_HDONG,
            SC.K_MA_CSHT,
            SC.K_TEN_HE_THONG,
            SC.K_TEN_QUAN_LY,
            SC.K_TRTHAI_DAT_MNO,
            SC.K_LOAI_TRAM,
            SC.K_BG_TAN,
            SC.K_NGAY_DUYET,
            SC.K_SERVICE_IP,
            SC.K_MORAN,
            SC.K_OAM_IP,
        ]

    def _filter_record(self, record: dict) -> bool:
        """Only keep records with ...."""
        return str(record.get(SC.K_TRANG_THAI_HDONG, "")).lower() == "onair"

    def load(self) -> List[dict]:
        ret: List[Enodeb4gMd] = self._repo.get_all()

        all_record: List[dict] = [record.to_dict() for record in ret]

        for item in all_record:
            ten_hthong = str(item[SC.K_TEN_HE_THONG])

            item[SC.K_TEN_HE_THONG_COMPACT] = (
                ten_hthong[2:].replace("-", "").replace("_", "")
                if ten_hthong
                else ""
            )

        self.enodeb4g_items_list_all = list(all_record) if all_record else []