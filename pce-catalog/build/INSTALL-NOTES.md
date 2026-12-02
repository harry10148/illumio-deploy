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
10. **範本不含 AD 規則模組**（`RS-AD-*` ruleset、`TPL-AD-*` 標籤、`IPL-TPL-AD-UNMANAGED-CLIENTS`）：範本安裝的 ruleset 一律是啟用狀態；只能用 workloader 建立（建立時為停用，見 `APPLY-GUIDE.md`）。
11. **範本不帶勒索防護值**（33 個物件的 risk_details）：範本安裝程式建立 service 時不送這個欄位，寫在範本裡也會被丟掉（lab test, PCE 26.2.20），所以本範本檔不帶。Ransomware Protection 儀表板要的值只能用 workloader（`svc-import --meta`）寫入，或在 PCE UI 逐一設定 Severity。合集物件（`SVC-GRP-*`）在 `OPS risk-groups` 範本裡，但這個範本還沒有在 GUI 實際匯入過。
12. **版本**：下表的 Version 是本檔各範本的版本。內容有變的範本會升版，已安裝舊版的 PCE 會在範本清單看到 Update（升版的影響見第 5 點）。


## 各範本物件數

| 範本 | Version | Services | IP lists |
|---|---:|---:|---:|
| OPS backup | 1 | 19 | 0 |
| OPS bigdata | 1 | 46 | 0 |
| OPS containers-mesh | 1 | 29 | 0 |
| OPS core-network | 1 | 102 | 20 |
| OPS database-core | 1 | 8 | 0 |
| OPS database-ext | 1 | 15 | 0 |
| OPS devops | 1 | 13 | 0 |
| OPS identity | 1 | 3 | 0 |
| OPS illumio | 1 | 6 | 0 |
| OPS kubernetes | 1 | 14 | 0 |
| OPS logging-siem | 1 | 16 | 0 |
| OPS messaging | 1 | 56 | 0 |
| OPS microsoft-apps | 1 | 28 | 0 |
| OPS monitoring | 1 | 58 | 0 |
| OPS proc-windows | 1 | 45 | 0 |
| OPS remote-access | 1 | 12 | 0 |
| OPS risk-groups | 2 | 9 | 0 |
| OPS risk-watchlist | 1 | 9 | 0 |
| OPS sap | 1 | 14 | 0 |
| OPS security-tools | 2 | 85 | 0 |
| OPS shared-ports | 1 | 34 | 0 |
| OPS site-placeholders | 1 | 0 | 10 |
| OPS vdi | 1 | 11 | 0 |
| OPS virtualization | 1 | 19 | 0 |
| OPS vpn | 1 | 2 | 0 |
| OPS windows-ad | 1 | 12 | 0 |
| **合計** | | **665** | **30** |
