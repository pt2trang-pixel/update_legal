#!/usr/bin/env python3
"""Lấy văn bản mới từ Hệ thống văn bản Chính phủ, lọc theo từ khóa, ghi web/data/tu-dong.json.

Chỉ dùng thư viện chuẩn của Python. Bản ghi tự động KHÔNG có ngày hiệu lực:
ngày hiệu lực phải do người phụ trách đọc văn bản gốc rồi nhập vào van-ban.json.
"""
import json
import re
import sys
import time
import unicodedata
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse

GOC = Path(__file__).resolve().parent.parent
DU_LIEU = GOC / "web" / "data"
TU_KHOA = GOC / "scripts" / "tu_khoa.json"
NGUON = "https://vanban.chinhphu.vn/he-thong-van-ban"
GIO_VN = timezone(timedelta(hours=7))
TOI_DA = 1000  # số bản ghi tự động giữ lại


def gon(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()


def chuan_so(s):
    """'589/TB- VPCP 23/11/2026' -> '589/TB-VPCP' (trang nguồn chèn ngày ẩn sau số hiệu)"""
    return re.sub(r"\d{2}/\d{2}/\d{4}$", "", re.sub(r"\s+", "", gon(s)))


class BoDoc(HTMLParser):
    """Gom liên kết theo docid: liên kết thứ nhất là số ký hiệu, thứ hai là trích yếu."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.muc, self.id, self.href, self.chu = {}, None, None, []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href, self.chu = dict(attrs).get("href") or "", []

    def handle_data(self, d):
        if self.href is not None:
            self.chu.append(d)
        elif self.id:
            m = re.search(r"\b(\d{2})/(\d{2})/(\d{4})\b", d)
            muc = self.muc[self.id]
            if m and not muc["ngay"]:
                muc["ngay"] = f"{m[3]}-{m[2]}-{m[1]}"

    def handle_endtag(self, tag):
        if tag != "a" or self.href is None:
            return
        href, chu, self.href = self.href, gon(" ".join(self.chu)), None
        docid = parse_qs(urlparse(href).query).get("docid", [""])[0]
        if docid.isdigit() and chu:
            self.id = docid
            self.muc.setdefault(docid, {"chu": [], "ngay": "", "tep": ""})["chu"].append(chu)
        elif self.id and "datafiles.chinhphu.vn" in href and not self.muc[self.id]["tep"]:
            self.muc[self.id]["tep"] = urljoin(NGUON, href)


def doc_trang(html):
    bo = BoDoc()
    bo.feed(html)
    kq = []
    for docid, m in bo.muc.items():
        if len(m["chu"]) >= 2 and m["ngay"] and "/" in m["chu"][0]:
            kq.append({
                "so_hieu": chuan_so(m["chu"][0]),
                "ten": m["chu"][1],
                "ngay_ban_hanh": m["ngay"],
                "nguon": f"https://vanban.chinhphu.vn/?pageid=27160&docid={docid}",
                "tep": m["tep"],
            })
    return kq


def loai_van_ban(so):
    s = so.upper()
    for mau, ten in (("VBHN", "Văn bản hợp nhất"), ("NĐ-CP", "Nghị định"), ("TTLT", "Thông tư liên tịch"),
                     ("/TT-", "Thông tư"), ("/NQ", "Nghị quyết"), ("/QĐ", "Quyết định"),
                     ("/CĐ-", "Công điện"), ("/CT-", "Chỉ thị"), ("/TB-", "Thông báo"), ("/QH", "Luật / Nghị quyết")):
        if mau in s:
            return ten
    return "Khác"


def phan_loai(ten, cau_hinh):
    t = gon(ten).lower()
    if any(k in t for k in cau_hinh["loai_tru"]):
        return []
    return [lv for lv, ds in cau_hinh["linh_vuc"].items() if any(k in t for k in ds)]


def tai(url, lan=3):
    yc = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (theo-doi-phap-luat; GitHub Actions)"})
    for i in range(lan):
        try:
            with urllib.request.urlopen(yc, timeout=45) as r:
                return r.read().decode("utf-8", "replace")
        except OSError:
            if i == lan - 1:
                raise
            time.sleep(10 * (i + 1))


def doc_json(p, mac_dinh):
    return json.loads(p.read_text("utf-8")) if p.exists() else mac_dinh


def ghi_json(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", "utf-8")


def chay(html=None, thu_muc=DU_LIEU):
    bay_gio = datetime.now(GIO_VN).isoformat(timespec="minutes")
    tt = doc_json(thu_muc / "trang-thai.json", {"thanh_cong": None})
    tt["lan_chay"], tt["loi"] = bay_gio, None
    try:
        ds = doc_trang(html if html is not None else tai(NGUON))
        if not ds:
            raise ValueError("Không đọc được văn bản nào; có thể cổng thông tin đã đổi giao diện.")
        cau_hinh = json.loads(TU_KHOA.read_text("utf-8"))
        kho = {}
        for v in doc_json(thu_muc / "tu-dong.json", []):
            v["so_hieu"] = chuan_so(v["so_hieu"])  # tự dọn bản ghi cũ bị dính ngày
            kho.setdefault(v["so_hieu"] + v["ngay_ban_hanh"], v)
        moi = 0
        for v in ds:
            lv = phan_loai(v["ten"], cau_hinh)
            khoa = v["so_hieu"] + v["ngay_ban_hanh"]
            if lv and khoa not in kho:
                kho[khoa] = {**v, "loai": loai_van_ban(v["so_hieu"]), "linh_vuc": lv, "phat_hien": bay_gio[:10]}
                moi += 1
        ghi_json(thu_muc / "tu-dong.json",
                 sorted(kho.values(), key=lambda v: v["ngay_ban_hanh"], reverse=True)[:TOI_DA])
        tt["thanh_cong"], tt["da_quet"], tt["moi"] = bay_gio, len(ds), moi
        print(f"Đã quét {len(ds)} văn bản, thêm {moi} văn bản liên quan.")
        return 0
    except (OSError, ValueError) as e:
        tt["loi"] = f"{type(e).__name__}: {e}"[:300]
        print("LỖI:", tt["loi"], file=sys.stderr)
        return 1
    finally:
        ghi_json(thu_muc / "trang-thai.json", tt)


if __name__ == "__main__":
    sys.exit(chay())
