"""Gói tin API v1 giữa HIS và trợ lý (ho-so/09_API.md mục 2, 3).

Chỉ nhận trường trong danh sách. Trường lạ, ví dụ ho_ten, bị từ chối 422 thay vì bỏ qua, để đầu nối viết sai lộ ra ngay.
Các trường mã chỉ nhận ký tự của mã, nên không nhét được họ tên hay chẩn đoán vào.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

VAI_TRO = r"^[a-z_]{1,40}$"  # mã vai trò, không phải họ tên


class _Chat(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Phieu(_Chat):
    form: str = Field(pattern=r"^[A-Za-z0-9.\-]{1,20}$")
    need: int = Field(ge=0, le=50)
    signed: int = Field(ge=0, le=50)
    submitted_by_role: str | None = Field(None, pattern=VAI_TRO)
    submitted_at: str | None = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2})?$")
    next_role: str | None = Field(None, pattern=VAI_TRO)

    @model_validator(mode="after")
    def _du(self):
        if self.signed > self.need:
            raise ValueError("signed lớn hơn need")
        return self


class LoiXml(_Chat):
    code: str = Field(pattern=r"^[A-Z0-9\-]{2,12}$")


class HoSo(_Chat):
    ref: str = Field(
        pattern=r"^[A-Za-z0-9\-]{1,16}$", description="mã tạm của hồ sơ, không phải mã người bệnh"
    )
    status: str | None = Field(None, pattern=r"^[a-z_]{1,30}$")
    forms: list[Phieu] = Field(default_factory=list, max_length=50)
    xml_errors: list[LoiXml] = Field(default_factory=list, max_length=50)


class NguCanh(_Chat):
    screen: str | None = Field(None, pattern=r"^[A-Za-z0-9\-]{1,20}$")
    screen_path: str | None = Field(
        None, max_length=120, description="tên màn hình, ví dụ 'Khám bệnh > Đơn thuốc'"
    )
    role: str | None = Field(None, pattern=VAI_TRO)
    record: HoSo | None = None


class HoiV1(_Chat):
    question: str = Field(min_length=2, max_length=1000)
    as_of_date: date | None = None
    context: NguCanh | None = None


class PhanHoiV1(_Chat):
    log_id: str = Field(max_length=40)
    rating: Literal["huu_ich", "khong_huu_ich", "sai"]


def tom_tat_ho_so(r: HoSo | None) -> dict | None:
    """Con số về hồ sơ do chương trình cộng từ gói tin, LLM không được tự đếm (YC-TH-02.3)."""
    if r is None or not r.forms:
        return None
    return {
        "forms_done": sum(f.signed >= f.need for f in r.forms),
        "forms_total": len(r.forms),
        "signed": sum(f.signed for f in r.forms),
        "need": sum(f.need for f in r.forms),
        "waiting": [{"form": f.form, "next_role": f.next_role} for f in r.forms if f.signed < f.need],
        "xml_errors": [e.code for e in r.xml_errors],
    }
