import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC / "scripts"))
import cap_nhat as c  # noqa: E402

MAU = """<table><tr><td><table>
<tr><td><a href="/?pageid=27160&amp;docid=1">197/2026/VBHN-LQ- VPQH</a></td><td>22/12/2026</td>
<td><a href="/?pageid=27160&amp;docid=1">Luật Quy hoạch</a><a href="https://datafiles.chinhphu.vn/a.pdf"><img>Tài liệu đính kèm</a></td></tr>
<tr><td><a href="/?pageid=27160&amp;docid=2">9/QĐ-TTg</a></td><td>21/12/2026</td>
<td><a href="/?pageid=27160&amp;docid=2">Về việc kiện toàn Hội đồng quy hoạch quốc gia</a></td></tr>
</table></td></tr></table>"""


class KiemTra(unittest.TestCase):
    def test_bo_doc(self):
        ds = c.doc_trang(MAU)
        self.assertEqual(len(ds), 2)
        self.assertEqual(ds[0]["so_hieu"], "197/2026/VBHN-LQ-VPQH")
        self.assertEqual(ds[0]["ngay_ban_hanh"], "2026-12-22")
        self.assertTrue(ds[0]["tep"].endswith("a.pdf"))

    def test_loc_va_khong_trung(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.assertEqual(c.chay(MAU, t), 0)
            self.assertEqual(c.chay(MAU, t), 0)
            self.assertEqual(len(json.loads((t / "tu-dong.json").read_text("utf-8"))), 1)
            # Trang nguồn đổi giao diện: báo lỗi, giữ nguyên dữ liệu cũ
            self.assertEqual(c.chay("<html></html>", t), 1)
            self.assertEqual(len(json.loads((t / "tu-dong.json").read_text("utf-8"))), 1)

    def test_van_ban_nhap_tay(self):
        ds = json.loads((GOC / "web/data/van-ban.json").read_text("utf-8"))
        so = [v["so_hieu"] for v in ds]
        self.assertEqual(len(so), len(set(so)), "Trùng số hiệu trong van-ban.json")
        for v in ds:
            with self.subTest(v["so_hieu"]):
                self.assertTrue(v["ten"] and v["linh_vuc"] and v["nguon"].startswith("https://"))
                bh = date.fromisoformat(v["ngay_ban_hanh"])
                if v.get("ngay_hieu_luc"):
                    self.assertGreaterEqual(date.fromisoformat(v["ngay_hieu_luc"]), bh)
                for m in v.get("moc_khac", []):
                    date.fromisoformat(m["ngay"])

    def test_so_sanh(self):
        ds = json.loads((GOC / "web/data/so-sanh.json").read_text("utf-8"))
        nguon = {"chinh_thuc", "toan_van", "phan_tich", "tai_lieu_bo", "chua"}
        ids = {x["id"] for x in ds}
        for v in json.loads((GOC / "web/data/van-ban.json").read_text("utf-8")):
            self.assertIn(v.get("so_sanh", ds[0]["id"]), ids)
        for luat in ds:
            date.fromisoformat(luat["hieu_luc"])
            for x in luat["so_sanh"]:
                with self.subTest(x["chu_de"]):
                    if x.get("hieu_luc"):
                        date.fromisoformat(x["hieu_luc"])
                    self.assertTrue(x["tom_tat"]["cu"] and x["tom_tat"]["moi"])
                    self.assertIn(x["thay_doi"], {"Siết chặt", "Nới lỏng", "Cơ chế mới", "Giữ hoặc điều chỉnh nhẹ", "Dự thảo"})
                    self.assertIn(x["muc"], {"Cao", "Trung bình", "Thấp"})
                    for ben in ("cu", "moi"):
                        self.assertTrue(x[ben]["dieu"] and x[ben]["noi_dung"])
                        self.assertIn(x[ben]["nguon"], nguon)
            for x in luat["chuyen_tiep"]:
                self.assertTrue(x["tinh_huong"] and x["ap_dung"] and x["dieu"])

    def test_ban_dich(self):
        for ten in ("en", "ko"):
            td = json.loads((GOC / f"web/data/{ten}.json").read_text("utf-8"))
            self.assertTrue(all(isinstance(v, str) and v for v in td.values()))


if __name__ == "__main__":
    unittest.main()
