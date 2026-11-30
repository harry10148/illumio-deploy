# OPS 服務目錄：用 apply.py 匯入 PCE

`apply.py` 會把服務目錄（service、IP list，以及 AD 規則模組）建立到 PCE 的 Draft。只需要 Python 3.8 以上，不必安裝其他套件。

## 交付內容

| 檔案 | 用途 |
|---|---|
| `bin/apply.py` | 匯入程式 |
| `bin/ops-catalog.ini.example` | 設定檔範本（`apply.py` 與 `pce_csv.py` 共用） |
| `bin/pce_csv.py` | CSV 工具：IP list 匯出入、unmanaged workload 匯出入、Idle 主機相容性報告（見「CSV 工具」一節） |
| `build/catalog_services.json`、`build/catalog_iplists.json`、`build/catalog_rules.json` | 目錄資料（最後一個是 AD 規則模組） |
| `build/CATALOG-LIST.txt` | 完整清單，純文字，方便人工檢視 |
| `build/templates/ops-catalog-segmentation-templates.json`、`build/INSTALL-NOTES.md` | 備援：不能用 API 時，改用 Segmentation Template 匯入 |

## 事前準備

1. 準備一把 PCE API key，必須能建立與刪除 service、IP list，並能建立標籤與 ruleset。目前只用 Global Organization Owner 驗證過，較低權限的角色是否足夠**尚未驗證**。
2. 準備一台能連到 PCE（通常是 8443 埠）、且裝有 Python 3.8 以上的主機。
3. 連線資訊有兩種給法：
   - **設定檔**：把 `ops-catalog.ini.example` 複製成 `ops-catalog.ini`，填入資料後執行 `chmod 600 ops-catalog.ini`。
   - **互動輸入**：不給設定檔，程式會逐項詢問。輸入 API secret 時畫面不會顯示。

   PCE 若用自簽憑證，請在 `ca_file` 填入 CA 檔。`insecure = true` 只能用在測試環境。

## 執行步驟

```
1. 試跑（只讀，不寫入）
   python3 bin/apply.py --config ops-catalog.ini --out reports/
   → 產出 reports/ops-catalog-plan-<時間>.md，先看這份報告

2. 寫入（到 Draft）
   python3 bin/apply.py --config ops-catalog.ini --out reports/ --apply
   → 先顯示「將刪除 N 個、新增 M 個」，輸入 yes 才會執行
   → 產出 reports/ops-catalog-apply-<時間>.md

3. 到 PCE UI 的 Policy > Drafts & Versions 檢查後，再 Provision
```

在非互動環境（例如排程）執行 `--apply` 時，要加上 `--yes`。

## 程式會做什麼

| 情況 | 行為 |
|---|---|
| **初次部署**：PCE 上沒有任何本目錄建立的物件 | 刪除內建 service（`S-*`）與原廠 Segmentation Template 物件（`IST *`） |
| 內建物件正被規則引用 | 不刪，報告列出是哪條規則在用。改完規則後可用 `--force-initial` 再刪一次 |
| 系統物件（All Services、Any） | 一律保留 |
| 客戶自建的其他物件 | 一律保留 |
| 目錄物件還不存在 | 新增 |
| 目錄物件已存在 | 跳過；內容不同時列在報告裡。加 `--update` 才把 service 改成目錄內容（只改本目錄建立的物件）；IP list 一律不改，因為客戶會自己編輯 |
| PCE 已有同名、但不是本目錄建立的物件 | 跳過，列在報告裡 |
| 非初次部署（再次執行、升版） | 只新增，不刪除任何東西；升版後要補上新欄位（例如勒索防護值）時加 `--update` |
| AD 規則模組的標籤、ruleset | 不存在就新增；已存在就整組跳過。ruleset 一律以**停用**狀態建立 |
| ruleset 引用到同名、但不是本目錄建立的物件 | 該 ruleset 不建立，報告列出是哪個物件 |

- service、IP list、ruleset 只寫入 Draft，程式不會 Provision。標籤沒有 Draft，`TPL-AD-*` 兩個標籤建立後立即存在；沒有主機使用它們，不影響現有政策。
- 不想刪除任何東西時，加上 `--no-delete`。
- 本目錄建立的物件會帶 `external_data_set = ops-catalog`，`external_data_reference` 是物件名稱，所以 PCE 會擋下重複建立。

## 勒索防護值與合集物件

**勒索防護值**：PCE 內建的 22 個 `S-*` service 帶有 Ransomware Protection 儀表板用的值（分類、嚴重度、OS）。初次部署會刪掉內建物件，所以目錄把同樣的值寫到擁有相同 port 的 23 個目錄物件上，例如 `SVC-RDP` 是 admin／critical／windows。完整對照見 `research/risk_groups.json`。

- 只有 apply.py 會寫入；我們產生的範本不帶這個欄位（範本能不能承載未實測）。
- 原廠清單裡有 8 個 port 沒有對應的目錄物件，所以沒有值：23/udp、445/udp、137/tcp、22/udp、20/tcp、1723/udp、3702/tcp、4444/udp。
- 已部署舊版目錄的 PCE，要用 `--apply --update` 才會補上這些值。PCE 不接受把值清空；客戶在 UI 改過的嚴重度，`--update` 會改回目錄的值。
- 儀表板：儀表板列出高風險 service 時查的是 `services?is_ransomware=true`，LAB 實測會回傳這 23 個目錄物件。**儀表板分數能否在刪除內建物件後恢復，尚未驗證**：分數由 PCE 每日重算，要等重算後才知道。
- 物件拆法和原廠不同（NetBIOS 3 個、VNC 2 個、WinRM 合成 1 個），加上 8 個缺口，分數不會和保留內建物件時完全相同。

**合集物件**（`risk-groups` 模組，`SVC-GRP-*`）：把同一類的 port 放進一個物件，一條規則就能涵蓋一整類。合集的 port 由成員物件自動合併，不手寫。合集不帶勒索防護值，避免儀表板重複計算。

```
SVC-GRP-RANSOMWARE-CRITICAL   原廠 Critical：RDP、SMB、RPC 135、WinRM
SVC-GRP-RANSOMWARE-HIGH       原廠 High：NetBIOS 137-139、TeamViewer、VNC
SVC-GRP-LATERAL-WINDOWS       Windows 橫向移動：RDP、SMB、NetBIOS 139、RPC 135、WinRM（ATT&CK T1021、T1047）
SVC-GRP-LATERAL-REMOTE-SHELL  遠端 shell：SSH、Telnet、rexec、rlogin、VNC（T1021.004／.005）
SVC-GRP-REMOTE-ACCESS-TOOLS   遠端控制／RMM 工具的直連 port：TeamViewer、AnyDesk、ScreenConnect、RustDesk、VNC 等 11 種產品（18 個物件）（T1219、CISA AA23-025A）
SVC-GRP-LEGACY-INSECURE       舊式明文協定與名稱投毒目標：NetBIOS、LLMNR、mDNS、SSDP、WSD、Telnet、FTP、POP3、PPTP、rpcbind
SVC-GRP-ATTACK-TOOLS          9 個 SVC-RISK-*：C2、Tor、挖礦等工具的預設 port
```

用法：先用合集寫 Deny 規則，再為必要的流量加 Allow 例外。

- **AD 和檔案伺服器一定要 445、135**：對 DC 擋 `SVC-GRP-RANSOMWARE-CRITICAL` 或 `SVC-GRP-LATERAL-WINDOWS` 之前，要先放行網域成員。
- **合集沒有放 RPC 動態範圍 49152-65535**：擋它會連帶擋掉大量正常流量。WMI、DCOM 要先連 135，擋住 135 就擋住新的連線。
- **遠端控制工具走雲端中繼時用 443**：用 port 擋不住，只擋得住直連。
- 不放 HTTP 80、DNS，也不放多個產品共用 port 的物件（例如 `SVC-TCP-4444-SHARED`），這些由 validator 檢查。
- **Traffic 頁面的副作用**：PCE 會在流量上列出所有符合的 service 名稱，所以這些 port 會多出合集的名稱，名稱多時顯示成 `+N more`。單一物件和合集誰排前面，還沒有實測。

## AD 規則模組

建立後不會影響任何流量：兩組 ruleset 都是停用的，而且規則的 DC 端是沒有任何主機的佔位標籤。

```
RS-AD-DOMAIN-SERVICES          （port 版）
RS-AD-DOMAIN-SERVICES-PROCESS  （process 版：DC 端限定程式，管理端限定 mstsc／PowerShell）

  All Workloads ＋ IPL-TPL-AD-UNMANAGED-CLIENTS ──► role=TPL-AD-DC   DNS、Kerberos、LDAP、GC、SMB、RPC、NTP
  role=TPL-AD-DC ◄──────────────────────────────► role=TPL-AD-DC   同上（複寫）
  role=TPL-AD-ADMIN ────────────────────────────► role=TPL-AD-DC   RDP、WinRM、ADWS
```

要啟用時：

1. 在規則裡把 `TPL-AD-DC`、`TPL-AD-ADMIN` 換成你們 DC、管理跳板既有的標籤。每台主機的每個維度只能有一個標籤，直接把 DC 改貼 `role=TPL-AD-DC` 會換掉它原本的 role，可能讓其他規則失效；只有 DC 原本沒有 role 標籤時才適合直接貼。
2. 把 `IPL-TPL-AD-UNMANAGED-CLIENTS` 的 192.0.2.0/24 改成實際未裝 VEN 的網段；不需要就從規則移除。
3. **兩組 ruleset 只啟用一組，建議用 port 版**。LAB 7 天 DC 流量中，port 版涵蓋 99.9% 的連線（沒涵蓋的是 ICMP 和 LAB 才有的 SSH）。process 版還沒有實測：流量紀錄有 38% 不帶程式名，無法用流量證明涵蓋範圍，啟用前要先在測試 DC 上進 enforcement 驗證。
4. Provision 前先在 Traffic 頁面確認沒有會被擋下的必要流量。

process 版（含發起端條件）在 LAB 只驗證過 PCE 接受這種規則，實際擋放效果還沒有在 enforcement 主機上測過。

## 中斷與重跑

- 執行中斷（Ctrl-C、斷線）後，直接再執行一次即可：已建立的會跳過，缺的會補上，不會產生重複。
- 程式會把請求速度控制在每分鐘約 400 個，低於 PCE 每分鐘 500 個的上限。萬一收到 429，會等待後重試同一筆。
- 在 LAB 上，約 650 個物件大約需要 2 分鐘。

## CSV 工具（pce_csv.py）

給客戶自己用 Excel 編輯後匯入。欄位格式和 illumio-community/workloader 相同，兩邊的 CSV 可以互用。連線設定和 `apply.py` 共用同一個 `ops-catalog.ini`。

```
python3 bin/pce_csv.py ipl-export    --config ops-catalog.ini --out iplists.csv
python3 bin/pce_csv.py ipl-import    --config ops-catalog.ini --csv iplists.csv --report-dir reports/          （試跑）
python3 bin/pce_csv.py ipl-import    --config ops-catalog.ini --csv iplists.csv --report-dir reports/ --apply  （寫入）
python3 bin/pce_csv.py umwl-export   --config ops-catalog.ini --out umwl.csv
python3 bin/pce_csv.py umwl-import   --config ops-catalog.ini --csv umwl.csv --report-dir reports/ [--apply] [--remove-value DELETE]
python3 bin/pce_csv.py compat-export --config ops-catalog.ini --out compat.csv
```

**編碼**：匯出的 CSV 是 UTF-8（含 BOM），Excel 直接開中文不會亂碼。編輯後在 Excel 選「另存新檔 → CSV UTF-8（逗號分隔）」。存成一般 CSV（Big5）時，匯入會直接停下並提示，不會猜編碼。

**共同規則**
- 匯入預設只試跑，產出報告；加 `--apply` 才寫入，寫入前要輸入 yes（排程用 `--yes`）。
- 格子裡有多個值時用 `;` 分隔，全形「；」也可以。格子內換行也算分隔。
- 有錯的列不匯入，報告會列出行號和原因；其他列照常處理。
- CSV 沒列到的物件一律保留，不會刪除。
- 建議流程：先匯出 → 在 Excel 修改 → 試跑看報告 → `--apply`。原封不動匯回去，報告應該全部是「內容相同」。

**IP list**（`ipl-*`）

| 欄位 | 說明 |
|---|---|
| name | 必填。比對依據；有 href 時以 href 比對，可用來改名 |
| description | 說明 |
| include | 包含的 IP、網段或範圍：`10.0.0.0/8;10.1.1.1-10.1.1.9`。可在後面加 `#說明`，例如 `192.0.2.0/24#台北機房` |
| exclude | 排除的範圍，格式同上 |
| fqdns | FQDN，`;` 分隔 |
| href | 匯出時帶出。換一台 PCE 匯入時請清空這一欄 |
| external_data_set、external_data_ref | 唯讀，匯入時忽略 |

- 同名的 IP list 會更新成 CSV 的內容，沒有的就新增。寫入 Draft，要到 PCE UI Provision 才生效。
- CSV 裡沒有的欄位會保留 PCE 上的值；欄位在但格子空白，表示清空。例如只有 name、exclude 兩欄時，只會改排除範圍。
- 系統的 Any IP list 一律不改。include 和 fqdns 都空白的列會被拒絕，因為 PCE 不接受空的 IP list。
- 排除範圍不在任何包含範圍內時，只發出警告；PCE 會接受，但這個排除沒有作用。
- 改到 OPS 服務目錄建立的 IP list（例如 `IPL-TPL-AD-UNMANAGED-CLIENTS`）是正常用法。之後 `apply.py` 會把它列為「內容不同」，但不會改回去。

**Unmanaged workload**（`umwl-*`）

> **沒有 Draft，寫入後立即生效**：建立的標籤和主機馬上存在，引用這些標籤或 All Workloads 的規則會立即重算並推到 VEN。先試跑看報告再 `--apply`。

| 欄位 | 說明 |
|---|---|
| href、hostname、name | 比對主機的順序是 href → hostname → name，不分大小寫。很多 unmanaged 主機沒有 hostname，這時用 name 比對 |
| description | 說明 |
| interfaces | `eth0:192.168.1.10/24;192.168.1.11`。沒寫介面名稱時用 `umwl` |
| 標籤欄 | 欄名就是 PCE 的標籤類別，例如 role、app、env、loc。大小寫不同也能對上 |
| external_data_set、external_data_reference | 唯讀，匯入時忽略 |

- PCE 上沒有的主機就新增，新增時至少要有一個 IP。已存在的 unmanaged 主機會更新標籤、IP、名稱和說明。
- **受管主機（有 VEN）一律不改**，報告會列出。
- 空白格子表示不變。要移除某個標籤或清空說明，加 `--remove-value DELETE`，並在格子填 `DELETE`。
- 有填 interfaces 時，介面會改成 CSV 的內容，CSV 沒列的介面會被移除。interfaces 空白則不動。
- PCE 上還沒有的標籤值會自動建立，而且立即生效。和既有標籤只差大小寫的（`prod` 對 `Prod`）會被拒絕，避免建出重複的標籤。
- 欄名不是標籤類別也不是固定欄位時，程式會直接停止，不會默默忽略。本工具不會新增標籤類別。

**相容性報告**（`compat-export`）
- 只列 Idle 模式的主機。相容性報告是 VEN 在 Idle 時產生的，其他模式的報告是舊資料。
- 欄位包括：qualify_status（green、yellow、red；沒有報告時寫「無報告」）、報告時間、`issues`（所有非 green 的檢查項目和實際值），以及各標籤、作業系統、VEN 版本。之後每個檢查項目各一欄，欄位依 PCE 實際回傳的項目產生。
- 每台主機要呼叫一次 API。程式每分鐘最多送約 400 個請求，主機多時會比較久。

## 已知限制（LAB 實測，PCE 26.2.20）

- Windows 發起端物件（13 個 `PROC-WIN-OUT-*`）只能用 apply.py 建立；放進範本會讓整份範本被判為無效。
- 3 個 FQDN IP list 只能用 apply.py 建立；範本匯入會丟掉 FQDN。
- 勒索防護值（risk_details）只能用 apply.py 寫入，PCE 也不接受清空；我們產生的範本不帶這個欄位（範本能不能承載未實測）。
- Linux 的 process 物件不在目錄裡：Traffic 頁面不會用它們替流量貼名稱。
- AD 規則模組只能用 apply.py 建立；範本安裝的 ruleset 一律是啟用狀態，而且規則用到發起端物件。
