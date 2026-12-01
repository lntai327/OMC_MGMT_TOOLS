from sqlalchemy import Column, Integer, Unicode

from backend.db.database import Base
from share.util.time_util import TimeUtil
from share.constant import constant as SC

class Gnodeb5gMd(Base):
    """ORM model mapping to table."""

    __tablename__ = "bts_gnodeb_5g"
    __table_args__ = {"implicit_returning": False}

    id = Column(Integer, primary_key=True, autoincrement=True)
    last_update = Column(
        Unicode(100), default=TimeUtil().get_detail_current_time_str
    )
    tr_thai_hdong = Column(Unicode(500), nullable=True)
    ma_csht = Column(Unicode(500))
    ten_he_thong = Column(Unicode(500))
    ten_qly = Column(Unicode(500))
    loai_tram = Column(Unicode(500), nullable=True)
    bg_tan = Column(Unicode(100), nullable=True)
    ngay_duyet = Column(Unicode(100), nullable=True)
    service_ip = Column(Unicode(100), nullable=False)
    moran = Column(Unicode(500), nullable=False)
    oam_ip = Column(Unicode(100), nullable=False)

    ip_gw_oam = Column(Unicode(500), nullable=False)
    service_ip_gw = Column(Unicode(500), nullable=False)
    service_vlan = Column(Unicode(500), nullable=False)
    oam_vlan = Column(Unicode(500), nullable=False)

    def __repr__(self) -> str:
        return f"<Gnodeb5gMd(id={self.id}, ten_he_thong={self.ten_he_thong!r})>"

    def to_dict(self) -> dict:
        return {
            SC.K_TRANG_THAI_HDONG: self.tr_thai_hdong,
            SC.K_MA_CSHT: self.ma_csht,
            SC.K_TEN_HE_THONG: self.ten_he_thong,
            SC.K_TEN_QUAN_LY: self.ten_qly,
            SC.K_LOAI_TRAM: self.loai_tram,
            SC.K_BG_TAN: self.bg_tan,
            SC.K_NGAY_DUYET: self.ngay_duyet,
            SC.K_SERVICE_IP: self.service_ip,
            SC.K_MORAN: self.moran,
            SC.K_OAM_IP: self.oam_ip,

            SC.K_IP_GW_OAM: self.ip_gw_oam,
            SC.K_SERVICE_IP_GW: self.service_ip_gw,
            SC.K_SERVICE_VLAN: self.service_vlan,
            SC.K_OAM_VLAN: self.oam_vlan,
        }

    def load(self, item_dic) -> 'Gnodeb5gMd':
        self.tr_thai_hdong = item_dic.get(SC.K_UI_TRANG_THAI_HDONG)
        self.ma_csht = item_dic.get(SC.K_UI_MA_CSHT)
        self.ten_he_thong = item_dic.get(SC.K_UI_TEN_TREN_HE_THONG)
        self.ten_qly = item_dic.get(SC.K_UI_TEN_QUAN_LY)
        self.loai_tram = item_dic.get(SC.K_UI_LOAI_TRAM)
        self.bg_tan = item_dic.get("Băng tần")
        self.ngay_duyet = item_dic.get("Ngày kiểm duyệt")
        self.service_ip = item_dic.get("Service IP")
        self.moran = item_dic.get("Loại MORAN")
        self.oam_ip = item_dic.get("OAM IP")

        self.ip_gw_oam = item_dic.get("IP GW OAM 5G")
        self.service_ip_gw = item_dic.get("SERVICE_IP_GW")
        self.service_vlan = item_dic.get("5G service VLAN")
        self.oam_vlan = item_dic.get("OAM_VLAN")

        return self