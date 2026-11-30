# 範本安裝說明

檔案：`templates/ops-catalog-segmentation-templates.json`。位置：PCE UI → Troubleshoot → Segmentation Templates → Load File。

## 安裝時要注意

1. **安裝中不要離開或關閉頁面**：安裝是瀏覽器逐筆呼叫 API，中途離開會悄悄中斷，UI 仍顯示 Installed。
2. **裝完對照下表的物件數**（Policy Objects → Services／IP Lists 以名稱前綴搜尋）。少了就把該範本的 version 加 1 再按 Update，會補建缺的物件。
3. 名稱撞到**手動建立**的同名物件（service、IP list、label）會整批中止；與其他 OPS 範本同名則共用同一物件，不算衝突。
4. 安裝只寫入 Draft；確認後再 Provision。
5. **升版（Update）**：會重寫範本內每個物件（整個範本變成待 Provision），新版拿掉的物件不會被刪，請依版本說明手動刪除。
6. **Uninstall**：只刪該範本獨有的物件，與其他範本共用的保留。
7. FQDN IP list 不在範本內，需要時依 `MANUAL-FQDN-IPLISTS.md` 手動建立。
8. PCE 安裝範本時會丟掉 **IP list 的說明欄**（原廠範本也一樣）；辨識靠 `IPL-` 前綴與 External Data Reference（`… - OPS <模組> - Version N`）。
9. **PCE 上 service 超過 500 個時，範本清單的狀態不可信**：UI 只讀前 500 個 service，已裝好的範本可能仍顯示「Install」。以物件數對照為準；誤按 Install 時會跳出「External data reference must be unique.」，不會產生重複物件，按 OK 關掉即可。
10. **範本不含 Windows 發起端物件**（13 個 `PROC-WIN-OUT-*`，windows_egress_services）：範本裡只要有一個，整份檔就被判為無效（LAB 實測），只能用 `apply.py` 建立。
11. **範本不含 AD 規則模組**（`RS-AD-*` ruleset、`TPL-AD-*` 標籤、`IPL-TPL-AD-UNMANAGED-CLIENTS`）：規則用到發起端物件，而且範本安裝的 ruleset 一律是啟用狀態；只能用 `apply.py` 建立（建立時為停用）。
12. **範本不帶勒索防護值**（23 個物件的 risk_details）：本範本檔不帶這個欄位（範本能不能承載未實測），Ransomware Protection 儀表板要的值只能用 `apply.py` 寫入，或在 PCE UI 逐一設定 Severity。合集物件（`SVC-GRP-*`）在 `OPS risk-groups` 範本裡，但這個範本還沒有在 GUI 實際匯入過。


## 各範本物件數

| 範本 | Services | IP lists |
|---|---:|---:|
| OPS backup | 19 | 0 |
| OPS bigdata | 46 | 0 |
| OPS containers-mesh | 29 | 0 |
| OPS core-network | 102 | 20 |
| OPS database-core | 8 | 0 |
| OPS database-ext | 15 | 0 |
| OPS devops | 13 | 0 |
| OPS identity | 3 | 0 |
| OPS illumio | 6 | 0 |
| OPS kubernetes | 14 | 0 |
| OPS logging-siem | 16 | 0 |
| OPS messaging | 56 | 0 |
| OPS microsoft-apps | 28 | 0 |
| OPS monitoring | 58 | 0 |
| OPS proc-windows | 45 | 0 |
| OPS remote-access | 12 | 0 |
| OPS risk-groups | 7 | 0 |
| OPS risk-watchlist | 9 | 0 |
| OPS sap | 14 | 0 |
| OPS security-tools | 83 | 0 |
| OPS shared-ports | 34 | 0 |
| OPS site-placeholders | 0 | 10 |
| OPS vdi | 11 | 0 |
| OPS virtualization | 19 | 0 |
| OPS vpn | 2 | 0 |
| OPS windows-ad | 12 | 0 |
| **合計** | **661** | **30** |
