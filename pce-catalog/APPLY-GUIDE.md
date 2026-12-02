# OPS 服務目錄：用 workloader 匯入 PCE

服務目錄（service、IP list，以及 AD 規則模組）以 CSV 交付，用 Illumio 的 [workloader](https://github.com/illumio-community/workloader) 匯入 PCE。workloader 是單一執行檔，不需要安裝 Python 或其他套件，最小化安裝的 Linux 也能直接執行。

本說明的指令都在 lab PCE 26.2.20 上用 workloader v12.3.8（Linux）實測過。

## 交付內容

| 檔案 | 用途 |
|---|---|
| `build/workloader/0-retired.csv` | 舊版出過、這一版不再提供或改成選用的 service 與 IP list（`type` 欄），升級時用來挑出要刪除的物件（見「升級」） |
| `build/workloader/1-labels.csv` | AD 規則模組的兩個佔位標籤（`TPL-AD-*`） |
| `build/workloader/2-iplists.csv` | 內容固定的 IP list（15 個），升級時可以重新匯入 |
| `build/workloader/2b-iplists-optional.csv` | **選用**（8 個）：會讓大部分位址在 Traffic 頁多一個名稱的 IP list（例如 `IPL-ANY-IPV4`、`IPL-BOGONS-*`、`IPL-RFC1918-PRIVATE`），以及企業網路幾乎不會出現的網段。預設不匯入，見「命名原則」 |
| `build/workloader/2-iplists-initial.csv` | 佔位 IP list（客戶要填入自己的值），**只在初次部署匯入** |
| `build/workloader/3-services.csv` | 主要的 service：PCE 的 89 個內建 `S-*` 原樣附上，加上 328 個目錄物件（一列一個 port） |
| `build/workloader/4-services-meta.csv` | 上面這些 service 的說明、external_data、勒索防護值 |
| `build/workloader/3b-services-optional.csv`、`4b-services-meta-optional.csv` | **選用**（211 個）：大範圍 service（例如 PCE 叢集內部、Teams 媒體、K8s NodePort）、少見產品或產品內部的流量（例如 Hadoop 叢集內部、Cilium、Teleport、多數 Windows process 物件）、port 常被其他服務使用的產品（例如 Cassandra 7000），以及 9 個合集 `S-GRP-*`。預設不匯入，見「命名原則」 |
| `build/workloader/5-rulesets.csv` | AD 規則模組的兩組 ruleset（停用），**只在初次部署匯入** |
| `build/workloader/6-rules.csv` | AD 規則模組的 7 條規則 |
| `build/CHANGELOG.md` | 這一版和上一版相比新增、變更、退役的物件 |
| `build/CATALOG-LIST.txt` | 完整清單，純文字，方便人工檢視 |
| `build/catalog_*.json` | 同一份目錄的 JSON 版本（上面的 CSV 由它產生） |
| `build/templates/ops-catalog-segmentation-templates.json`、`build/INSTALL-NOTES.md` | 備援：不能用 API 時，改用 Segmentation Template 匯入（見「Segmentation Template 備援」） |

## 事前準備

1. **下載 workloader**：從 [Releases](https://github.com/illumio-community/workloader/releases) 下載對應平台的 zip，用同一頁的 `checksums.txt` 核對後解壓。Linux 版是靜態連結的執行檔，解壓後 `chmod +x workloader` 即可。本目錄以 v12.3.8 測試；Windows 版的步驟相同，但沒有實測。
2. **準備 API key**：必須能建立與刪除 service、IP list，並能建立標籤與 ruleset。目前只用 Global Organization Owner 驗證過，較低權限的角色是否足夠**尚未驗證**。
3. **選一台主機執行**：能連到 PCE（通常是 8443 埠）即可，不必在 PCE 上執行。
4. **建立連線設定（pce.yaml）**：建一個專用的工作目錄，之後的指令都在這個目錄下執行。

   ```bash
   umask 077                                  # pce.yaml 預設權限是 644，先收緊
   export PCE_NAME=pce PCE_FQDN=pce.example.com PCE_PORT=8443 PCE_ORG=1 PCE_DISABLE_TLS=false
   read -r -p 'API user: ' API_USER; read -r -s -p 'API secret: ' API_SECRET; echo
   export API_USER API_SECRET                 # 金鑰不放在命令列，避免留在 shell history
   workloader pce-add --api-key
   unset API_USER API_SECRET
   ```

   - **pce.yaml 會以明文存放 API key**，而且 workloader 每次執行都會重寫這個檔。確認權限是 600，用完就刪除（`rm pce.yaml`），或在 PCE 上撤銷這把 key。
   - PCE 用自建 CA 簽發的憑證時，執行前加 `export SSL_CERT_FILE=/path/to/ca.pem`。`PCE_DISABLE_TLS=true` 只能用在測試環境。憑證不被信任時，workloader 會重試 6 次（每次間隔 30 秒），最後顯示 `last status code 0`。
   - 每次執行都會在目前目錄寫入 `workloader.log`。

## 共同規則

- **不加 `--update-pce` 只會列出變更，不寫入**（結果也寫在 `workloader.log`）。看過之後再加 `--update-pce` 執行，執行前會再確認一次；排程時加 `--no-prompt`。
- service、IP list、ruleset 只寫入 Draft，到 PCE UI 的 Policy > Drafts & Versions 檢查後再 Provision。標籤和 unmanaged workload 沒有 Draft，寫入後立即生效。
- 本目錄的物件都帶 `external_data_set = ops-catalog`，`external_data_reference` 是物件名稱（規則是 `ruleset 名稱#序號`）；內建 `S-*` 匯入 meta 後也會帶上。**ruleset 例外**：workloader 的 `ruleset-import` 沒有 external_data 欄位（v12.3.8），只能用名稱（`RS-` 開頭）辨認。
- service 名稱和 PCE 內建物件一樣用 `S-` 開頭。辨認本目錄的物件看 `external_data_set = ops-catalog`，或說明欄結尾的 `[ops-catalog v1]`（內建物件的說明照原廠，沒有這個標記）。

## 初次部署

依序執行下列步驟。**每一步都先不加 `--update-pce` 看結果，確認後再加上執行**。後面的步驟會用到前面建立的物件，所以要等前一步寫入後，才能對下一步做 dry-run。以下 `$W` 代表 `build/workloader` 目錄。**不需要刪除 PCE 的內建物件。**

```
1. workloader label-import $W/1-labels.csv            [--update-pce]
2. workloader ipl-import   $W/2-iplists.csv           [--update-pce]
   workloader ipl-import   $W/2-iplists-initial.csv   [--update-pce]
   （選用）要用 IPv4 限定、bogon 或其他選用網段寫規則時，再匯入 $W/2b-iplists-optional.csv（可以只留需要的幾列）
3. workloader svc-import   $W/3-services.csv --update-on-name      [--update-pce]
4. workloader svc-import   $W/4-services-meta.csv --meta           [--update-pce]
   （選用）環境裡有選用檔的產品、或要用大範圍／process 物件寫規則時，再匯入 $W/3b-services-optional.csv 與
   $W/4b-services-meta-optional.csv，做法同第 3、4 步。可以只匯入需要的幾列（兩個檔案都要保留標題列）
5. workloader ruleset-import $W/5-rulesets.csv        [--update-pce]
6. workloader rule-import  $W/6-rules.csv --match-on-ext     [--update-pce]
7. 到 PCE UI 檢查 Draft，再 Provision
```

**第 3 步一定要加 `--update-on-name`**：`3-services.csv` 照原樣附上 PCE 的 89 個內建 `S-*`（名稱、說明、port、勒索防護值都和全新 PCE 一樣），名稱已經存在，不加這個選項 workloader 會停在 `already exists in the PCE`。在全新的 PCE 上，dry-run 對這 89 個沒有變更；第 4 步的 dry-run 對它們只會補上 external_data，另有 7 個（S-IMAP、S-RLOGIN、S-KLOGIN、S-MS-SQL、S-MYSQL、S-POSTGRESQL、S-MONGODB）會加上目錄評定的勒索防護值（lab test, PCE 26.2.20：前 3 個以原廠 89 個物件模擬全新 PCE 測過，後 4 個在已部署的 LAB 上寫入）。內建物件被改過的 PCE，dry-run 會列出改回原廠定義的差異，寫入前先看清楚。

**選用清理：原廠 Segmentation Template 的物件**：裝過原廠範本的 PCE 會有 `IST *` 物件（`external_data_set = illumio_segmentation_templates`）。它們和本目錄的物件 port 重疊，Traffic 頁會多一個名稱；不需要時可以刪除（正被規則引用的，PCE 會拒絕刪除）：

```
workloader svc-export --compressed --output-file svc.csv
workloader ipl-export --output-file ipl.csv
{ echo href; grep -hE ',illumio_segmentation_templates,' svc.csv ipl.csv | grep -E '^"?IST ' \
    | grep -oE '/orgs/[0-9]+/sec_policy/draft/(services|ip_lists)/[0-9]+'; } > ist-hrefs.csv
workloader delete ist-hrefs.csv               → 先看要刪哪些（不加 --update-pce 只列出）
workloader delete ist-hrefs.csv --update-pce
```

**同名衝突：PCE 上已經有同名、但不是本目錄建立的物件**
- **service**：因為第 3 步用 `--update-on-name`，同名的客戶物件會被改成目錄的內容，而且第 4 步會把它標成 `ops-catalog`。dry-run 列出「to be updated」的非內建物件時，就是同名衝突：把這個名稱從 `3-services.csv` **和** `4-services-meta.csv` 一起刪掉再匯入。規則（第 6 步）用到這個名稱時，會套到客戶的同名物件上，要先確認內容。
- **IP list**：`ipl-import` 遇到同名的 IP list 會直接更新，不會停下。初次部署時，第 2 步的 dry-run 應該只有新增；出現任何更新，就是同名衝突，要先處理。
- **ruleset**：同名的 ruleset 會被 PCE 拒絕（406）。

**中斷後重跑**
- 第 1–4、6 步可以直接重跑，已經一致的物件不會變動。
- 第 5 步重跑時，把已建立的 ruleset 從 CSV 刪掉。
- 第 6 步一定要加 `--match-on-ext`，否則每跑一次就會多出一組重複的規則。

## 升級（目錄有新版本時）

`--update-on-name` 只會更新同名物件，不會刪除。新版改名或不再提供的物件列在 `0-retired.csv`，要先刪掉；這一版和上一版的差異見 `build/CHANGELOG.md`。

```
1. 先匯入新版，規則改指向新名稱（舊物件還被規則引用時，PCE 會拒絕刪除，所以匯入要在刪除之前）：
   workloader ipl-import  $W/2-iplists.csv                        [--update-pce]
   workloader svc-import  $W/3-services.csv --update-on-name      [--update-pce]
   workloader svc-import  $W/4-services-meta.csv --meta           [--update-pce]
   workloader rule-import $W/6-rules.csv --match-on-ext           [--update-pce]
2. workloader svc-export --compressed --output-file svc.csv      （--compressed 才有 external_data 欄位）
   workloader ipl-export --output-file ipl.csv
   挑出要刪的 href：名稱在 0-retired.csv 裡，而且帶 external_data_set = ops-catalog（內建物件和客戶物件不會被挑到）
   python3 -c "import csv,re,sys; r={x['name'] for x in csv.DictReader(open(sys.argv[1]))}; \
     hs={h for f in sys.argv[2:] for x in csv.reader(open(f)) if x and x[0] in r and 'ops-catalog' in x \
         for h in re.findall(r'/orgs/[0-9]+/sec_policy/draft/(?:services|ip_lists)/[0-9]+', ','.join(x))}; \
     print('\\n'.join(['href'] + sorted(hs)))" $W/0-retired.csv svc.csv ipl.csv > retired-hrefs.csv
   要保留的物件（例如客戶規則還在用、或想留下改成選用的 IP list），從 retired-hrefs.csv 刪掉那幾列
3. workloader delete retired-hrefs.csv                → 先看要刪哪些（不加 --update-pce 只列出）
   workloader delete retired-hrefs.csv --update-pce
4. Provision（新增、修改和刪除一起送出）
```

- `0-retired.csv` 的 `recreate = yes`：名稱沿用，但新版拿掉了勒索防護值。PCE 不接受清空這個值：先跑第 2、3 步刪除，再重跑第 1 步的 `svc-import` 兩行重建成不帶值的版本，最後 Provision。
- 沒有 Python 時，用 Excel 開 `svc.csv` 和 `ipl.csv`，篩選 external_data_set 為 `ops-catalog`、名稱在 `0-retired.csv` 裡的列，把 href 貼到一個第一列是 `href` 的 CSV。
- **改成選用的物件**也列在 `0-retired.csv`（reason 以 `moved to the optional file` 開頭）：升級後的 PCE 和全新部署一樣不帶這些物件。要留下就從 `retired-hrefs.csv` 刪掉那幾列；之後的版本不會再列出它們。
- **以 LAB 流量檢查名稱**（lab test, PCE 26.2.20，7 天 17.9 萬筆流量）：9 個合集，以及 `S-CASSANDRA-INTERNODE`（7000 實際是 macOS AirPlay 和其他應用）、`S-GITLAB-REGISTRY`（5050）、`S-COUCHBASE-CLIENT-HTTP` 改成選用。之後沒有流量對到 3 個以上名稱；對到 2 個的都是 AD 規則用的 Windows process 物件和一般物件重疊（例如 `S-DNS` 和 `S-DNS-SERVER-PROCESS`），或內建 `S-HIGH-*-PORTS` 範圍蓋到具名 port。
- **從 2026-12-02 之前的版本升級**：8 個 IP list 改成選用（`IPL-ANY-IPV4`、`IPL-BOGONS-IPV4`、`IPL-BOGONS-IPV6-STATIC`、`IPL-RFC1918-PRIVATE`、`IPL-MULTICAST-LINK-LOCAL-SCOPE`、`IPL-MULTICAST-ALL-NODES-ROUTERS`、`IPL-DOCUMENTATION-BENCHMARK`、`IPL-IPV6-TRANSITION-TUNNELS`）。LAB 實測（lab test, PCE 26.2.20）：第 2 步只挑出這 8 個，刪除後 Provision，所有 dry-run 都是 `nothing to be done`。
- 這個流程已在 LAB 實跑（lab test, PCE 26.2.20、workloader v12.3.8）：從 2026-12-01 版升級，挑出並刪除 668 個舊物件、沒有挑到任何內建 `S-*`，之後所有 dry-run 都是 `nothing to be done`。
- **從 2026-12-01 版升級**：所有 service 從 `SVC-`／`PROC-WIN-` 改成 `S-` 命名，所以 `0-retired.csv` 列出舊版全部 668 個名稱；併入內建物件的會寫明併入哪一個（例如 `SVC-RDP` → `S-RDP`）。舊版的初次部署刪過內建 `S-*`，這一版第 3 步會把它們建回來。
- **不要重新匯入 `2-iplists-initial.csv`**：它會把你們填好的佔位 IP list 改回範例值。新版若新增了佔位 IP list，只把那幾列另存成檔案匯入。
- `5-rulesets.csv` 只在新版新增了 ruleset 時才匯入，而且只匯入新增的那幾列。
- **以前用 `apply.py` 部署的 PCE**：那時建立的 AD 規則沒有 external_data，`rule-import --match-on-ext` 對不上，會再建出一組重複的規則。這種 PCE 升級時不要匯入 `6-rules.csv`；要匯入的話，先在每條規則補上 external_data（值見 `6-rules.csv` 的 external_data_set、external_data_reference 欄）。
- `--update-on-name` 和 `--meta` 都用名稱比對：客戶自建的同名物件也會被改。寫入前先看 dry-run 列出的每一個物件。
- service 改 port 時，勒索防護值和 external_data 會保留（lab test）。客戶在 UI 改過的勒索嚴重度，`--meta` 會改回目錄的值。

**PCE 升級後的差異檢查**：PCE 升級可能改動內建物件。升級後跑一次第 4 步的 dry-run（不加 `--update-pce`），三個指令都應該是 `nothing to be done`。有差異時先查是原廠改了內建物件，還是有人改過目錄物件，再決定要不要寫回。

## Segmentation Template 備援

不能用 API 時，用 `build/templates/` 的範本從 PCE UI 匯入（步驟見 `build/INSTALL-NOTES.md`）。範本是已發布的版本，**維持舊的 `SVC-`／`PROC-WIN-` 名稱與內容**，也不刪除、不附上內建 `S-*`。

**不要兩種方式混用**：同一台 PCE 同時裝範本和匯入 workloader 檔案，同一個 port 會有兩個物件（例如 `SVC-RDP` 和 `S-RDP`），Traffic 頁會出現兩個名稱、勒索防護值也可能重複計算。已經用範本的 PCE 要改用 workloader 時，先移除範本裝的物件。

## 命名原則

目錄物件的目的，是讓管理者看 Traffic 頁時，不用另外查就大致知道一條流量是什麼。所以物件不是越多越好，一條流量盡量只對到一個名稱：

- **以 PCE 內建物件為主**：全新 PCE 就有的 89 個 `S-*` 原樣保留。目錄物件的 port 已經被內建物件涵蓋的，就併入內建物件，不另建；只有內建物件沒有的 port 才建目錄物件。內建和目錄對同一個 port 的切法不同時，以內建為準（例如 NetBIOS 是一個 `S-NETBIOS`，TCP 8443／8444 是一個 `S-ALT-HTTPS`）。
- **名稱都用 `S-` 開頭**，和內建物件一致；process 物件以 `-PROCESS` 結尾，合集是 `S-GRP-*`。IP list、ruleset、標籤維持 `IPL-`、`RS-`、`TPL-`。
- **多個產品共用的 port**：用多數企業會想到的產品或協定命名，其他產品寫在說明裡（例如 TCP 3000 叫 `S-GRAFANA`）。沒有明顯主流產品的 port（例如 TCP 8081、9000、9100、5000）**不建物件**，Traffic 頁直接顯示 port 號；說明欄會寫「also uses TCP 8081, which several products share」。
- **選用檔**：大範圍 service 會蓋過上百個單一 port，讓這些 port 的流量多出一個名稱；少見產品或產品內部流量的物件，只在有那個產品的環境有用；帶程式名的流量會同時對到一般物件和 `*-PROCESS`。這些都放在選用檔，預設不匯入。AD 規則用到的物件和能補足辨識的 process 物件（SQL Server 具名執行個體、ASP.NET State、WMI 固定 port、MSMQ、WINS、HTTP.sys、Exchange）留在主要檔案。內建 `S-HIGH-TCP-PORTS`、`S-HIGH-UDP-PORTS` 雖然是大範圍，但屬於內建物件，留在主要檔案。
- **IP list 也是一個位址一個名稱**：Traffic 頁會列出包含該位址的每一個 IP list（內建 `Any (0.0.0.0/0 and ::/0)` 除外）。所以主要檔案只留能辨識位址的（`IPL-PUBLIC-INTERNET`、`IPL-PRIVATE-NONPUBLIC`、公共 DNS、雲端 metadata、具名多播群組、FQDN 清單），以及佔位 IP list（客戶填入自己的網段後，內網位址會顯示客戶的網段名）。和這些重疊、或會把內網標成 bogon 的放在選用檔（LAB 實測：內網位址從 4 個目錄名稱變 1 個，mDNS 從 5 個變 2 個）。
- **不再提供**：已停用的產品或協定、只在 Pod 或本機內部的 port，以及名稱多半會錯的物件（例如 TCP 7070 不一定是 AnyDesk、TCP 1025 不一定是 Teradata）。
- **`S-RISK-*` 只用在確定是惡意工具的預設 port**（Back Orifice、Cobalt Strike、Empire、Metasploit Pro、Sliver）。Tor、Telnet 替代 port、挖礦這類不一定是惡意的，用一般名稱；挖礦的 TCP 3333、7777 和常見應用撞 port，不建物件。

## 勒索防護值與合集物件

**勒索防護值**：Ransomware Protection 儀表板用 service 上的分類、嚴重度、OS 判斷高風險 port。主要檔案共有 62 個物件帶值，完整對照與出處見 `build/RISK-GROUPS.md`：

- **原廠（22 個內建物件）**：內建 `S-*` 的值原樣保留（validator 逐一比對 `research/vendor_services.json`，LAB 26.2.20 的內建物件）。
- **目錄標在內建物件上的（7 個）**：`S-IMAP`（low）、`S-RLOGIN`、`S-KLOGIN`（medium）是目錄物件併入時帶過去的；`S-MS-SQL`（medium）、`S-MYSQL`、`S-POSTGRESQL`、`S-MONGODB`（low）是下面說的方向標記。這七個內建物件原本沒有值（`risk_groups.json` 的 `vendor_receives`）。
- **目錄自訂：同網段不需要的 port（26 個目錄物件）**：有公開資料記載被勒索軟體利用、而且同網段主機之間正常不需要的 port（嚴重度合集會被當成同網段黑名單）。比照最接近的原廠前例評等：high：遠端控制／RMM 工具（比照 TeamViewer、VNC）；medium：rexec、Kerberos 版 rsh（比照 Telnet）；low：攻擊工具／C2／Tor 預設 port（比照 Metasploit 4444）。
- **目錄自訂：方向標記（7 個目錄物件＋上面 4 個內建物件，共 11 個）**：正常業務會用、但有公開勒索或攻擊事件紀錄的服務。PCE 會替每台同 OS 的主機、每個帶值的 port 產生一筆明細，記錄這個 port 有沒有在 listening、有沒有被規則保護；標記的用途是拿這份明細當作之後收斂規則的方向。**不是黑名單**，一律不放進 `S-GRP-RANSOMWARE-*` 合集，要用 allow 規則限制來源。

  ```
  high    S-DOCKER-DAEMON-PLAIN 2375    未驗證的 Docker API，Kinsing（kdevtmpfsi）、TeamTNT
  medium  S-K8S-KUBELET 10250           kubelet API，TeamTNT Hildegard
          S-SALT-MASTER 4505/4506       CVE-2020-11651，CISA KEV
          S-MS-SQL 1433                 Mallox 勒索軟體的主要入口
          S-VEEAM-MOUNT-TO-SERVER 9401  CVE-2023-27532，Akira、Cuba
          S-ACTIVEMQ-OPENWIRE 61616     CVE-2023-46604，HelloKitty、TellYouThePass
  low     S-MYSQL、S-POSTGRESQL、S-MONGODB、S-REDIS、S-ELASTICSEARCH-HTTP
                                        對外曝露時被清空勒贖或植入挖礦，不會橫向加密
  ```

  Docker API 和 Salt 是遠端執行介面，分類 admin；其餘分類 legacy（PCE 沒有別的分類可選）。kubelet 也是遠端執行介面，但刻意用 legacy：讀 risk_details 的監控工具通常把 admin 當成管理 port，而叢集裡連到 10250 的正常流量很多（LAB 7 天約 45 萬個連線）。

  **其中 4 個是 PCE 內建物件**（`S-MS-SQL`、`S-MYSQL`、`S-POSTGRESQL`、`S-MONGODB`）。客戶的規則多半已經引用它們，被引用的物件刪不掉，所以值一寫入就等於永久。不想標的話，**第一次跑第 4 步之前**把 `4-services-meta.csv` 這 4 列的三個 ransomware 欄位清空；沒有值的物件遇到空欄位不會有變更。已經寫入之後再清空欄位沒有用（lab test：dry-run 會列出 4 個更新，但 PCE 不接受清空）。
- PCE 只接受分類 admin／legacy、OS windows／linux（lab test, PCE 26.2.20）。
- 評估過但不標：ESXi SLP（不裝 VEN，封鎖不到，請在主機上關閉 SLP）；Atera、GoTo／LogMeIn、GoTo Resolve、RealVNC 雲端連線（走 443 雲端中繼，同網段封鎖擋不到，改用對外 FQDN 規則）；NoMachine、SCCM 遠端控制（找不到勒索利用的公開紀錄）；SimpleHelp（UDP 80 很少見，port 又可自訂，物件在選用檔）；另外 AD（Kerberos、LDAP、GC）、HTTPS、DNS、多產品共用 port 也不標。
- **目錄自訂的值只能標在單一 port 的物件上，不能是 port range**：PCE 會把帶值的 range 展開成「每台主機 × 每個 port」一筆勒索明細（lab test, PCE 26.2.20：UDP 40000-41000 讓每台 Windows 主機多出 1,008 筆）；讀 risk_details 的監控工具也會把整段當成管理 port。所以 ConnectWise Automate、VNC 顯示器 5901-5910、DameWare 中央伺服器不標。原廠的 `S-NETBIOS`（UDP 137-138）是原廠的定義，照原樣保留。
- 值由第 4 步（`svc-import --meta`）寫入。範本安裝程式建立 service 時不送這個欄位，寫在範本裡也會被丟掉（lab test, PCE 26.2.20），所以範本不帶。
- **值寫入後無法清空**（PCE 不接受），要撤銷只能刪除物件再重建（升級時由 `0-retired.csv` 的 `recreate = yes` 處理）。
- 儀表板列出高風險 service 時查的是 `services?is_ransomware=true`，會回傳所有帶值的物件。目錄自訂的值會讓儀表板多算這些 port，分數不再等於原廠基準。

### 怎麼用這些標記

標記分兩種，用法不同：

| | 同網段不需要的 port | 方向標記 |
|---|---|---|
| 例子 | RDP、SMB、WinRM、遠端控制工具、Telnet、攻擊工具 port | 資料庫、Veeam 9401、ActiveMQ、Docker API、kubelet、Salt |
| 數量 | 51 個（原廠 22、目錄 29） | 11 個 |
| 目標 | 除了管理主機以外全部擋掉 | 只開給真正需要的來源 |
| 規則寫法 | deny 規則（可用 `S-GRP-RANSOMWARE-*` 合集），先放行例外 | allow 規則限定來源，主機進 Selective 或 Full |
| 在合集裡 | 是（HTTP 80、共用的 4444 除外） | 否 |

**在哪裡看**

1. **整體**：PCE 左側選單 Dashboard > Ransomware Protection（需要 Global Org Owner、Global Administrator 或 Global Viewer）。Risky Ports by Severity、Risky Ports by Type、Top 5 Risky Services 會把帶值的 port 都算進去。
2. **單一主機**：Workload 詳細頁的 Ransomware Protection 分頁。每個帶值的 port 一列，欄位是 Service、Port/Protocol、OS、Severity、Port Status、Protection、Active Policy、Draft Policy。
3. **匯出成表格**：同一份資料可以用 API 取得，`GET /api/v2<workload href>/risk_details`，每筆有 `port_status`、`protection_state`、`active_policy`、`draft_policy`（lab test, PCE 26.2.20）。
4. **哪些 service 帶值**：`workloader svc-export --risk --compressed`，或 `GET .../sec_policy/active/services?is_ransomware=true`。出處與評等依據在 `build/RISK-GROUPS.md`。

**怎麼讀**

```
Port Status   Protection     代表什麼                      要做什麼
listening     unprotected    服務開著，而且沒有規則管它     優先處理
listening     protected      服務開著，已經被規則管住       確認來源範圍合理
inactive      unprotected    沒有程式在聽這個 port          先不用管；主機進 enforcement 後自然擋住
```

PCE 會替每台同 OS 的主機列出所有帶值的 port，所以多數列都是 inactive。先篩 Port Status = listening，剩下的才是這台主機實際的曝險。

**變成規則的順序**

1. 篩出 listening 而且 unprotected 的列，依 Severity 由高到低排。
2. 對每一列，到 Traffic 頁用 service 名稱查這台主機過去的來源（例如 `S-MS-SQL`、`S-VEEAM-MOUNT-TO-SERVER`）。
3. 依上表的種類寫規則：
   - 方向標記：寫 allow 規則，只放行查到的合法來源（應用層到資料庫、備份伺服器之間、控制平面到節點）。
   - 同網段不需要的 port：先放行管理主機，再用 deny 規則或合集擋掉其餘來源。
4. Provision 後回到 Ransomware Protection 分頁，確認那一列的 Protection 變了。

**注意**

- 明細不是即時的。寫入標記並 Provision 後，主機的明細要等 PCE 下次重算才會出現新 port（lab test：寫入後一個多小時 `last_updated_at` 仍是寫入前的時間）。
- 目錄加了標記，儀表板的分數就不等於只有原廠 22 個時的基準；導入前後的分數不能直接比。
- 方向標記的 port 是正常業務在用的，不要因為儀表板顯示 unprotected 就直接 deny。

**合集物件**（`risk-groups` 模組，`S-GRP-*`）：把同一類的 port 放進一個物件，一條規則就能涵蓋一整類。合集的 port 由成員物件自動合併，不手寫。合集不帶勒索防護值，避免儀表板重複計算。**合集在選用檔**（`3b`／`4b`），要用合集寫規則時，把需要的 `S-GRP-*` 列從兩個選用檔匯入即可，成員物件不必另外匯入。

```
S-GRP-RANSOMWARE-CRITICAL   所有 critical 物件：S-RDP、S-SMB、S-RPC（135）、S-WINRM、S-WINRM-SECURE
S-GRP-RANSOMWARE-HIGH       所有 high 物件：S-NETBIOS、S-TEAMVIEWER、S-VNC、遠端控制／RMM 工具
S-GRP-RANSOMWARE-MEDIUM     所有 medium 物件：SSH、Telnet、rexec、rlogin、klogin／kshell、FTP、NFS、名稱廣播
S-GRP-RANSOMWARE-LOW        所有 low 物件：POP3、IMAP、PPTP、SunRPC、攻擊工具／C2、Tor、Telnet 2323、挖礦
S-GRP-LATERAL-WINDOWS       Windows 橫向移動：RDP、SMB、NetBIOS、RPC 135、WinRM（ATT&CK T1021、T1047）
S-GRP-LATERAL-REMOTE-SHELL  遠端 shell：SSH、Telnet、rexec、rlogin、VNC（T1021.004／.005）
S-GRP-REMOTE-ACCESS-TOOLS   遠端控制／RMM 工具的直連 port：TeamViewer、AnyDesk、ScreenConnect、RustDesk、VNC 等（T1219、CISA AA23-025A）
S-GRP-LEGACY-INSECURE       舊式明文協定與名稱投毒目標：NetBIOS、LLMNR、mDNS、SSDP、WSD、Telnet、FTP、POP3、PPTP、SunRPC
S-GRP-ATTACK-TOOLS          5 個 S-RISK-*（C2 與攻擊工具）、S-TOR-*、S-TELNET-ALT-2323、S-CRYPTOMINER-STRATUM
```

四個 `S-GRP-RANSOMWARE-*` 依嚴重度由標記自動產生（內建物件也算），物件加了值就會自動進對應的合集；但不放 `S-HTTP`（80）和共用的 `S-METASPLOIT`（4444）。

用法：先用合集寫 Deny 規則（建議從同網段開始），再為必要的流量加 Allow 例外。原廠清單本身就含 SMB、RPC、SSH、NFS 這類正常服務，封鎖前要先放行 DC、檔案伺服器、跳板機、NFS 用戶端；HIGH 合集含 VNC tcp/5900，同網段有 Proxmox VE 節點時要放行它的 noVNC 主控台（tcp/5900-5999）。

- **AD 和檔案伺服器一定要 445、135**：對 DC 擋 `S-GRP-RANSOMWARE-CRITICAL` 或 `S-GRP-LATERAL-WINDOWS` 之前，要先放行網域成員。`S-GRP-LATERAL-WINDOWS` 用整個 `S-NETBIOS`，所以也含 NetBIOS 名稱與資料包（TCP 137、UDP 137-138）。
- **合集沒有放 RPC 動態範圍 49152-65535**：擋它會連帶擋掉大量正常流量。WMI、DCOM 要先連 135，擋住 135 就擋住新的連線。
- **遠端控制工具走雲端中繼時用 443**：用 port 擋不住，只擋得住直連。
- 不放 HTTP 80、DNS，也不放多個產品共用 port 的物件，這些由 validator 檢查。
- **Traffic 頁面的副作用**：PCE 會在流量上列出所有符合的 service 名稱，匯入合集後這些 port 會多出合集的名稱（LAB 7 天流量：tcp/22、445、3389 各多 2 個，tcp/5900 多 3 個），名稱多時顯示成 `+N more`。這是合集放在選用檔的原因。

## AD 規則模組

建立後不會影響任何流量：兩組 ruleset 都是停用的，而且規則的 DC 端是沒有任何主機的佔位標籤。

```
RS-AD-DOMAIN-SERVICES          （port 版）
RS-AD-DOMAIN-SERVICES-PROCESS  （process 版：DC 端限定擁有該 port 的程式）

  All Workloads ＋ IPL-TPL-AD-UNMANAGED-CLIENTS ──► role=TPL-AD-DC   DNS、Kerberos、LDAP、GC、SMB、RPC、NTP
  role=TPL-AD-DC ◄──────────────────────────────► role=TPL-AD-DC   同上（複寫）
  role=TPL-AD-ADMIN ────────────────────────────► role=TPL-AD-DC   RDP、WinRM、ADWS
```

要啟用時：

1. 在規則裡把 `TPL-AD-DC`、`TPL-AD-ADMIN` 換成你們 DC、管理跳板既有的標籤。每台主機的每個維度只能有一個標籤，直接把 DC 改貼 `role=TPL-AD-DC` 會換掉它原本的 role，可能讓其他規則失效；只有 DC 原本沒有 role 標籤時才適合直接貼。
2. 把 `IPL-TPL-AD-UNMANAGED-CLIENTS` 的 192.0.2.0/24 改成實際未裝 VEN 的網段；不需要就從規則移除。
3. **兩組 ruleset 只啟用一組，建議用 port 版**。LAB 7 天 DC 流量中，port 版涵蓋 99.9% 的連線（沒涵蓋的是 ICMP 和 LAB 才有的 SSH）。process 版還沒有實測：流量紀錄有 38% 不帶程式名，無法用流量證明涵蓋範圍，啟用前要先在測試 DC 上進 enforcement 驗證。
4. Provision 前先在 Traffic 頁面確認沒有會被擋下的必要流量。

process 版在 LAB 只驗證過 PCE 接受這種規則，實際擋放效果還沒有在 enforcement 主機上測過。

`rule-import --match-on-ext` 會把同一個 external_data 的規則更新成 CSV 的內容，所以在 UI 依環境改好規則後，升級時就不要再匯入 `6-rules.csv`（這種情況沒有實測）。

## 用 Excel 編輯 IP list、unmanaged workload，以及相容性報告

```
workloader ipl-export --output-file iplists.csv
workloader ipl-import iplists.csv                       [--update-pce]

workloader wkld-export -u --output-file umwl.csv        （只匯出 unmanaged workload）
workloader wkld-import umwl.csv --umwl --update=false   [--update-pce]   （只新增）
workloader wkld-import umwl.csv --unmanaged-only        [--update-pce] [--remove-value DELETE]   （只更新）

workloader compatibility --output-file compat.csv       [-i 只列有問題的檢查項目]
```

**編碼**：workloader 匯出的 CSV 是 UTF-8 沒有 BOM，直接雙擊用 Excel 開啟時中文會亂碼。請在 Excel 用「資料 → 從文字/CSV」，檔案原點選 UTF-8 後載入；編輯後「另存新檔 → CSV UTF-8（逗號分隔）」。workloader 匯入時吃得了 BOM 和 Windows 換行（lab test）。格子裡有多個值時用半形 `;` 分隔，全形「；」不會被轉換。

**IP list**
- 有 href 時以 href 比對（可用來改名），否則以名稱比對：同名就更新成 CSV 的內容，沒有就新增。寫入 Draft。
- 換一台 PCE 匯入時，加 `--ignore-href`。
- 改到本目錄建立的佔位 IP list（例如 `IPL-TPL-AD-UNMANAGED-CLIENTS`）是正常用法。升級時不要再匯入 `2-iplists-initial.csv`。

**Unmanaged workload**

> **沒有 Draft，寫入後立即生效**：建立的標籤和主機馬上存在，引用這些標籤或 All Workloads 的規則會立即重算並推到 VEN。先 dry-run 看結果再 `--update-pce`。

- 比對主機依序用 href、hostname、name。
- **新增和更新分兩次做，不要只加 `--umwl`**：只加 `--umwl` 時，hostname 對到的受管主機（有 VEN）也會被改標籤、改 IP，而且立即生效。`--umwl` 不能和 `--unmanaged-only` 一起用，所以：
  - 新增：`--umwl --update=false`，只建立 PCE 上沒有的主機，不動任何既有主機。
  - 更新：`--unmanaged-only`，只改 unmanaged workload，受管主機一律跳過。
- 空白格子表示不變。要移除某個標籤，加 `--remove-value DELETE`，並在格子填 `DELETE`。
- 有填 interfaces 時，介面會整組換成 CSV 的內容。格式：`eth0:192.168.1.10/24;192.168.1.11`，沒寫介面名稱時用 `umwl`。
- PCE 上還沒有的標籤值會自動建立，而且立即生效。標籤值不分大小寫比對（`prod` 會套用既有的 `Prod`，不會另建）。欄名必須是 PCE 既有的標籤類別，workloader 不會新增標籤類別。
- 原封不動匯出再匯回，結果應該是 `nothing to be done`（lab test）。

**相容性報告**
- 只處理 Idle 模式的主機，相容性報告是 VEN 在 Idle 時產生的。
- 每個檢查項目一欄（green、yellow、red），最後一欄 `raw_data` 是 PCE 回傳的原始內容（含實際值）。

## 已知限制（LAB 實測，PCE 26.2.20）

- 目錄不含 Windows 發起端（出站）process 物件（windows_egress_services）：workloader 無法匯入，所以不提供。
- 3 個 FQDN IP list 在 `2-iplists.csv` 裡；範本匯入會丟掉 FQDN。
- 勒索防護值（risk_details）只能用 `svc-import --meta` 寫入，PCE 也不接受清空；範本安裝程式會丟掉這個欄位，所以範本不帶。
- 內建 `S-MS-.NET-TCP-PORT-SHARING` 的名稱含 `.`，照原廠保留。
- Linux 的 process 物件不在目錄裡：Traffic 頁面不會用它們替流量貼名稱。
- AD 規則模組只能用 workloader 建立；範本安裝的 ruleset 一律是啟用狀態。
- workloader 的 API key 只能存在 pce.yaml：環境變數模式（`pce-add --no-auth`）在 `svc-import` 這類需要讀標籤的指令會失敗（HTTP 401）。
- `svc-export --risk`（隱藏選項）不加 `--compressed` 時會當掉；要匯出勒索防護值請用 `svc-export --risk --compressed`。
