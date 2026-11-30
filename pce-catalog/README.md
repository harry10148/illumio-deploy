# OPS 服務目錄（PCE service catalog）

一套標準化的 PCE 政策物件：service、IP list，以及停用狀態的 AD 規則模組。另附 CSV 工具，讓客戶用 Excel 編輯 IP list 與 unmanaged workload。

[English summary](#english-summary)

## 內容

```
pce-catalog/
├── APPLY-GUIDE.md              使用說明：apply.py 匯入、勒索防護值與合集、AD 模組、CSV 工具
├── bin/
│   ├── apply.py                匯入程式（REST API，寫入 Draft）
│   ├── pce_csv.py              CSV 工具：IP list、unmanaged workload 匯出入，Idle 主機相容性報告
│   ├── ops-catalog.ini.example 設定檔範本（兩支程式共用）
│   ├── build_catalog.py        由 research/ 產生 build/
│   └── validate_catalog.py     檢查 build/ 的內容
├── research/                   目錄原始資料，每筆附來源
└── build/                      產出：目錄 JSON／CSV、Segmentation Template、清單與說明
```

## 兩種匯入方式

| | `apply.py`（主要） | Segmentation Template（備援） |
|---|---|---|
| 需要 | API key、Python 3.8 以上（只用標準庫） | PCE UI 登入 |
| service／IP list | 674／33 | 661／30 |
| Windows 發起端物件、FQDN IP list、勒索防護值、AD 規則模組 | 有 | 沒有 |
| 寫入前預覽 | 試跑報告，加 `--apply` 才寫入 | 無 |
| 內建 `S-*`、原廠 `IST *` 物件 | 初次部署時刪除 | 不刪除 |

兩種方式都只寫入 Draft，確認後要自己 Provision。詳見 [APPLY-GUIDE.md](./APPLY-GUIDE.md) 與 [build/INSTALL-NOTES.md](./build/INSTALL-NOTES.md)。

## 快速開始

```bash
cp bin/ops-catalog.ini.example ops-catalog.ini && chmod 600 ops-catalog.ini   # 填入 PCE 與 API key
python3 bin/apply.py --config ops-catalog.ini --out reports/                  # 試跑，先看報告
python3 bin/apply.py --config ops-catalog.ini --out reports/ --apply          # 寫入 Draft
```

## 修改目錄

改 `research/` 或 `bin/build_catalog.py` 之後，重新產生並檢查：

```bash
python3 -I bin/build_catalog.py
python3 -I bin/validate_catalog.py
python3 -I bin/validate_catalog.py --self-test     # 確認 validator 抓得到注入的缺陷
```

`build/` 由程式產生，不要手改。

## 驗證狀態

2026-11-30 在 lab PCE 26.2.20 實測：`apply.py` 部署全部物件並 Provision，事後以 API 逐一比對，沒有差異。CSV 工具的匯出、原樣匯回、錯誤處理也在同一台實測過。

尚未驗證：

- Python 3.8 上實際執行（只做過語法檢查，實測用 3.9 以上）。
- 較低權限的 API key：目前只用 Global Organization Owner 測過。
- `OPS risk-groups` 範本（合集物件）的 GUI 匯入。
- 刪除內建物件後，Ransomware Protection 儀表板的分數能否恢復。

---

## English summary

A standard set of PCE policy objects (services, IP lists and a disabled Active Directory rule module), plus a CSV tool for IP lists and unmanaged workloads. Documentation is in Traditional Chinese.

- `bin/apply.py` writes the catalog to the PCE Draft over the REST API. It runs read-only by default and writes a plan report; `--apply` performs the changes. Python 3.8+ standard library only.
- `build/templates/` holds a Segmentation Template fallback for PCEs where the API cannot be used. It cannot carry Windows egress process objects, FQDN IP lists, ransomware risk values or the AD rule module.
- `bin/pce_csv.py` exports and imports IP lists and unmanaged workloads as UTF-8 (with BOM) CSV in workloader-compatible columns, and exports VEN compatibility reports for workloads in Idle mode.
- `bin/build_catalog.py` regenerates `build/` from `research/`; `bin/validate_catalog.py` checks it.

Tested against a lab PCE 26.2.20. Not yet verified: running on Python 3.8, least-privilege API keys, GUI import of the risk-groups template.
