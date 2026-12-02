# OPS 服務目錄（PCE service catalog）

一套標準化的 PCE 政策物件：service、IP list，以及停用狀態的 AD 規則模組。以 CSV 交付，用 Illumio 的 [workloader](https://github.com/illumio-community/workloader) 匯入。

[English summary](#english-summary)

## 內容

```
pce-catalog/
├── APPLY-GUIDE.md              使用說明：workloader 匯入、升級、勒索防護值與合集、AD 模組、Excel 編輯
├── bin/
│   ├── build_catalog.py        由 research/ 產生 build/
│   └── validate_catalog.py     檢查 build/ 的內容
├── research/                   目錄原始資料，每筆附來源
└── build/
    ├── workloader/             匯入用的 CSV（1-labels … 6-rules）
    ├── templates/              Segmentation Template 備援
    └── …                       目錄 JSON／CSV、完整清單與說明
```

## 兩種匯入方式

| | workloader（主要） | Segmentation Template（備援） |
|---|---|---|
| 需要 | API key、workloader 執行檔（單一檔案，不需 Python） | PCE UI 登入 |
| service／IP list | 417（含 89 個 PCE 內建 `S-*`）／26（含 AD 模組的 1 個）；另有選用的 211 個 service（含 9 個合集）、8 個 IP list | 665／30 |
| FQDN IP list、勒索防護值、AD 規則模組 | 有 | 沒有 |
| 寫入前預覽 | 不加 `--update-pce` 只列出變更 | 無 |
| 命名 | `S-`（和 PCE 內建物件一致，內建物件原樣保留，不必刪除） | 舊版 `SVC-`／`PROC-WIN-`（已發布，不改）；不要和 workloader 方式混用 |

兩種方式都只寫入 Draft，確認後要自己 Provision。詳見 [APPLY-GUIDE.md](./APPLY-GUIDE.md) 與 [build/INSTALL-NOTES.md](./build/INSTALL-NOTES.md)。

## 快速開始

```bash
umask 077 && workloader pce-add --api-key                          # 建立 pce.yaml（步驟見 APPLY-GUIDE）
workloader svc-import build/workloader/3-services.csv --update-on-name              # 先看會新增什麼（內建 S-* 已存在，一定要加 --update-on-name）
workloader svc-import build/workloader/3-services.csv --update-on-name --update-pce # 寫入 Draft
```

完整順序（標籤、IP list、service、勒索防護值、ruleset、規則）見 APPLY-GUIDE 的「初次部署」。

目錄在 62 個 service 上標了勒索防護值，其中 11 個是常出現在勒索或攻擊事件的業務服務（資料庫、備份、容器管理）。標記在哪裡看、怎麼讀、怎麼變成規則，見 APPLY-GUIDE 的「怎麼用這些標記」。

## 修改目錄

改 `research/` 或 `bin/build_catalog.py` 之後，重新產生並檢查：

```bash
python3 -I bin/build_catalog.py
python3 -I bin/validate_catalog.py
python3 -I bin/validate_catalog.py --self-test     # 確認 validator 抓得到注入的缺陷
```

`build/` 由程式產生，不要手改。產生目錄需要 Python 3（開發時用 3.12）；匯入 PCE 不需要 Python。

## 驗證狀態

2026-12-01 在 lab PCE 26.2.20 用 workloader v12.3.8 實測：

- `build/workloader/` 的 7 個 CSV 對已部署目錄的 PCE 做 dry-run，除了 ruleset（沒有名稱比對）之外全部是 `nothing to be done`。
- 用加了前綴的整份 CSV 完整演練初次部署第 2–7 步（665 個 service 約 3 分鐘），建出的物件和目錄逐一比對沒有差異。
- 用測試物件實測過建立、勒索防護值寫入、升級時改 port、同名衝突時停止、刪除原廠物件（被引用的會跳過）、AD 模組建立與重跑、unmanaged workload 匯入，以及 Rocky Linux 9 minimal（沒有 Python）上執行。

尚未驗證：

- 較低權限的 API key：目前只用 Global Organization Owner 測過。
- Windows 版 workloader。
- `OPS risk-groups` 範本（合集物件）的 GUI 匯入。

---

## English summary

A standard set of PCE policy objects (services, IP lists and a disabled Active Directory rule module), shipped as CSV files for Illumio's [workloader](https://github.com/illumio-community/workloader). Documentation is in Traditional Chinese.

- `build/workloader/` holds the import files in workloader's own column format: labels, IP lists (fixed and initial-only placeholders), services, service metadata (description, external data, ransomware risk values via `svc-import --meta`: Illumio's own, plus catalog-assigned ones for ports peers never need and, as direction marks kept out of the deny bundles, for business services with a public ransomware or attack record), rulesets and rules. Service names use the `S-` prefix of Illumio's built-ins, and the 89 built-in `S-*` services ship unchanged, so initial deployment deletes nothing. Optional files hold wide-range and niche services, the `S-GRP-*` bundles (for writing rules; they would add a name to every flow on their ports) and the IP lists that would put a second name on most addresses; `0-retired.csv` lists the services and IP lists an upgrade deletes (retired, or moved to an optional file), and `build/CHANGELOG.md` the changes since the last release (`research/releases/`).
- `build/templates/` holds a Segmentation Template fallback for PCEs where the API cannot be used. It keeps the released `SVC-` names and cannot carry FQDN IP lists, ransomware risk values or the AD rule module. Do not combine it with the workloader import on one PCE.
- `bin/build_catalog.py` regenerates `build/` from `research/`; `bin/validate_catalog.py` checks it.

Tested against a lab PCE 26.2.20 with workloader v12.3.8. Not yet verified: least-privilege API keys, the Windows build of workloader, GUI import of the risk-groups template.
