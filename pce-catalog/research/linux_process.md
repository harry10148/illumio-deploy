# Illumio Linux outbound process-based enforcement 研究（PCE 26.2.x）

研究日期：2026-11-29。只用公開文件、官方 schema 與 Illumio KB，沒有碰任何 PCE，也沒有動 git repo。
標註說明：**【文件】** 是官方原文；**【lab】** 是協調者轉述的 lab 實測，本文沒有重驗；**【推論】** 是我的判斷，文件沒有寫。

## 來源

| 代號 | 文件 | URL |
|---|---|---|
| SP | Security Policy Guide 26.x（PDF p.117–123；HTML 版最後修改 2026-07-28，內容與 PDF 相同） | https://product-docs-repo.illumio.com/Tech-Docs/Core/PDFs/Security_Policy_26_1.pdf 、 https://product-docs-repo.illumio.com/Tech-Docs/Core/26.1/Security-Policy/out/en/about-rules/linux-process-based-flow-visibility-and-outbound-policy-enforcement.html |
| WN | What's New and Release Notes 26.x | https://product-docs-repo.illumio.com/Tech-Docs/Core/PDFs/Whats_New_Release_Notes_26_1.pdf |
| API | REST APIs 26.x | https://product-docs-repo.illumio.com/Tech-Docs/Core/PDFs/REST_APIs_26_1.pdf |
| SCH | 公開 JSON schema 26.2.20 與 26.5 | https://product-docs-repo.illumio.com/Tech-Docs/Core/26.2.x/REST-APIs/Illumio_Schema_26_2_20.zip 、 https://product-docs-repo.illumio.com/Tech-Docs/Core/26.5/REST-APIs/Illumio_Schema_26.5.zip |
| OAS | OpenAPI 26.2.20-3014 | https://product-docs-repo.illumio.com/Tech-Docs/Core/26.2.x/REST-APIs/Illumio_26.2.20.json |
| VIS | Visualization Guide 26.x | https://product-docs-repo.illumio.com/Tech-Docs/Core/PDFs/Visualization_26_1.pdf |
| WN23 | What's New 23.5（Windows outbound 的源頭） | https://product-docs-repo.illumio.com/Tech-Docs/Core/PDFs/Whats_New_and_Release_Notes_23_5.pdf |

---

## 1. 承載 Linux process 的欄位

**結論：公開文件與公開 schema 都沒有記載這個欄位。** 欄位名是 lab 實測得到的：
- **【lab】** service 物件的欄位叫 `linux_egress_services`，schema 檔名是 `linux_egress_services.schema.json`。它只接受 `process_name`，而且必須是完整路徑。port 要另外寫在 `service_ports`。
- **【lab】** feature flag 沒開時，PCE 回 `406 not_supported_in_product`。

我在公開資料查過以下幾處：

- **SCH 26.2.20 與 26.5**：在 `v2/sec_policy_services_post.schema.json` 和 `_put.schema.json` 裡（兩者都是 `"additionalProperties": false`），properties 只有 `name`、`description`、`risk_details`、`process_name`、`service_ports`、`windows_services`、`external_data_set`、`external_data_reference`。`sec_policy_services_get` 也只多了 metadata。整包 schema 裡**沒有** `linux_egress_services`，**也沒有** `windows_egress_services`。
  - 用 grep 搜整個 zip 的 `egress`，只在 `common/sec_rules_get.schema.json` 和 `deny_rules_get.schema.json` 找到 `"egress_services": { "$ref": "sec_rule_egress_services.schema.json" }`。這個欄位是 `"Array of objects"`，內容是 `href_object`。
  - 規則的 **POST/PUT** schema（`sec_policy_rule_sets_sec_rules_post/put`）只有 `ingress_services`，沒有 `egress_services`。
- **OAS 26.2.20 與 26.5**：`egress` 出現 0 次。
- **API 26.x**：只有規則 GET 和建立規則的回應範例裡出現 `"egress_services": []`（p.182–184）。`optional_features_put` 的說明是：
  > "linux_outbound_process_enforcement: Extends outbound process-level firewall enforcement to Linux environments (complementing the existing windows_outbound_process_enforcement)."
- **KB**：回答「摘錄未提供 Linux Service object 的 schema，因此不能判定應使用 `windows_egress_services`，還是 Linux 專用的 egress 欄位」。

**【推論】** `linux_egress_services` 是 PCE UI 用的私有欄位，沒有列入公開 schema。公開 schema 只收 `expose_to` 為公開的欄位。因此這個欄位屬於「實測可用、官方沒有承諾」：PCE 升版時要重新驗證。

## 2. 範例 payload

文件**沒有**提供 Linux 版的 service 或 rule payload。下面依 lab 實測欄位寫成，屬於【lab＋推論】，送出前要先用 GET 讀一個 UI 建立的物件核對：

```json
POST /api/v2/orgs/<org>/sec_policy/draft/services
{
  "name": "linux-out-curl-wget",
  "service_ports": [{"port": 443, "proto": 6}],
  "linux_egress_services": [
    {"process_name": "/usr/bin/curl"},
    {"process_name": "/usr/bin/wget"}
  ]
}
```

規則怎麼引用這個 service：
- **【文件】** SP STEP 2 第 4 步只寫：「Add an allow rule to the policy and specify the Linux process(es) you defined in a previous step.」
- **【文件】** 範例是「Process set: /usr/bin/curl, /usr/bin/wget」配上「Rule: Allow TCP port 443 to 10.0.0.0/8」。
- **【文件】** 執行位置是「Enforcement location: Source host (Linux VEN)」。WN23 對 Windows outbound 的說法是：「visibility and policy enforcement at the source process level for granular control over the source traffic」。
- **【推論】** Linux workload 要放在規則的 **source（consumers）**，目的端是 IP list 或 label。service 放在規則的 service 欄位。PCE 存進 `ingress_services` 還是 `egress_services`，文件沒有寫：公開 POST schema 只有 `ingress_services`，`egress_services` 只出現在 GET。**建議先在 UI 建一條規則，再 GET 它，確認實際寫進哪個欄位。**

## 3. 啟用與設定步驟（SP p.122–123 原文）

> NOTE: This feature is supported with this PCE and VEN combination: PCE 26.2.10 (on-prem) & VEN 26.2.12. Feature enablement required.

**STEP 1：Enable the feature flag（只能透過 API，文件沒有 UI 開關）**
```
curl -X PUT "https://<pce_fqdn>/api/v2/orgs/<org_id>/optional_features" \
     -H "Content-Type: application/json" -u "<api_key>:<api_secret>" \
     -d '[{"name": "linux_outbound_process_enforcement", "enabled": true}]'
```
- 驗證：`curl -u $API_USER:$API_PASS $PCE_URL/api/v2/orgs/1/optional_features`
- 關閉：把同一個 body 的 `"enabled": false` 再送一次。

**STEP 2：Configure**
1. 「Review outbound flow records to identify which processes initiate network connections」。
2. 到 **Segmentation > Policy Objects > Services** 新增：Name、Description（選填），**Operating System 選 `Linux Outbound: Process-Based`**，在 **Service Definitions > Process Path** 按 Add，填入完整路徑，例如 `/usr/bin/curl`。
3. 到 **Segmentation > All Policies > Add from scratch** 建一個 Allow policy。
4. 加入 allow rule，並指定上一步建立的 Linux process service。
5. Save 後 provision。
6. 用 flow visibility 和實際測試確認結果。文件的範例結果是：curl、wget 被允許；`python3 -c "import urllib..."` 打到同一個目的地時「blocked (enforced mode) or logged (Visibility mode)」。

Services 頁的類型清單（SP p.28）：「(Available beginning in PCE release 26.2.10) Linux service-based (outbound only)」。

## 4. 行為、平台與回報方式

**【文件】Supported platforms and scope**
- 「RHEL 9 and later」
- 「Process-based allow rules for outbound traffic」
- 「Linux process-based rules complement existing IP-based rules; both types of rules must be satisfied for traffic to be allowed.」
- 「In this solution, eBPF supplies process and connection context that drives outbound enforcement.」

**【文件】Requirements**
- 「BTF-enabled kernel (standard on RHEL 9 and later)」
- 「cgroup v2 mounted (default on RHEL 9 and later)」

**【文件】Process identity**
- 「Processes are identified by their full process path on disk… Symlinks are resolved automatically」
- 用腳本啟動時，身分是直譯器的路徑：「python3 myscript.py → /usr/bin/python3」
- Binary 更新後，「Until that policy push occurs, the new binary is treated as unmanaged.」

**【文件】WN 26.2.20-VEN**
> "Linux Outbound Process-based traffic enforcement now recovers automatically across VEN restarts, binary updates, symlink changes, and container contexts. Policy changes are logged with source attribution, tamper detection, optional auto-remediation, and JSON audit output for SIEM ingestion."

**文件沒有寫的部分（KB 也確認查不到）：**
- flag 關閉時的 VEN 行為。lab 實測只知道 PCE 建立物件時回 406。
- 缺 BTF 或沒有 cgroup v2 時怎麼處理。
- 在不支援的 distro 上怎麼處理。
- `agent_health` 有沒有對應的欄位或錯誤碼。
- `illumio-ven-ctl` 有沒有相關指令。
- log 的路徑與訊息格式。

文件提供的 Troubleshooting 只有兩條：查 flow logs 裡被拒的連線與記錄到的 process identity；確認政策已部署、workload 在範圍內、路徑沒有因套件更新或 symlink 而改變。

**RHEL 相容重製版（CentOS Stream 9、Rocky、Alma）：文件沒有列入。** 支援清單只有「RHEL 9 and later」。KB 的回答是：「不能僅憑版本或與 RHEL 的相容性判定此功能受支援」。各版本的 OS 支援矩陣在 Support portal 的「OS Support and Package Dependencies」，需要登入，本次無法查。

## 5. Inbound（provider 端）

**只支援 outbound。** 文件原文：
- 「applies only to outbound traffic initiated by the workload」
- Limitations：「No support for process-based deny rules for inbound connections」

Linux inbound 的 process 限定，文件裡沒有任何描述。Windows 另外有「Windows Inbound: Process/Service-Based」（SP p.118）。

## 6. 與 Windows 的關係與限制

- **【文件】** SP 寫明：「This feature is the Linux equivalent of Illumio's Windows process‑based outbound policy enforcement feature. (Windows additionally offers service‑based outbound policy enforcement.)」兩者的 feature flag 分開：`windows_outbound_process_enforcement`（23.5 加入）和 `linux_outbound_process_enforcement`（26.x）。
- **能不能在同一個 service 物件裡混用 Linux 與 Windows 定義：文件沒有寫**，KB 也確認無法判定。
  - **【推論】** UI 是用 Operating System 下拉選單擇一（`Linux Outbound: Process-Based`），看起來是一個物件對應一種 OS 類型。建議 Linux 和 Windows 分成兩個 service。
- **【文件】限制**
  - Draft View 的政策模擬對 process-based rule 可能不準確（VIS：「Process-based rules: Process-based rules are written using the process name or service name…」）。
  - 計算 Draft 覆蓋率時，「For Windows, it looks at the port, protocol, the process name (but not the process path) and the Windows service name. For Linux, it looks only at the port and protocol.」（VIS p.24）。**也就是 Linux 流量的 Draft 判定會忽略 process。**
  - Policy Generator：「When you create a process-based service, the connection appears as if it's not covered.」（SP p.159）

## 7. 可視化與識別（Explorer / Traffic / Map）

- **【文件】** flow 的 service 結構（SCH `traffic_flows_service.schema.json`）包含：`port`、`proto`、`process_name`（"Process Name for this flow"）、`windows_service_name`、`user_name`。Async query 的 services include/exclude 可以用 `process_name` 篩選。
- **【文件】** Traffic 表的預設欄位有「Destination Port Processes」，可另外加入「Source Port/Process User」（VIS p.~60）。Mesh 有「Source Process」軸。Illumination 的 Service 欄位：「Displays the process name, port, and protocol… along with an indication of whether the destination or the source reported the record.」
- **【文件】** Map 會合併 process 不同的連線：「when the PCE has two connections with the same source workload, destination workload, destination port, and protocol, but the process or service names differ, the two connections are combined into a single connection… The process or service name associated with the most recently reported connection is displayed.」（SP p.~60）。**所以在 Map 上看不到同一路徑上的多個 process，要改用 Traffic 或 Explorer 表格。**
- **【文件】** 用途之一是：「Enable more effective investigation and incident response through process-aware outbound traffic visibility.」Release notes 也提到 JSON audit output 可以送 SIEM。
- **文件沒有寫**：flow 有沒有標出命中的 service 名稱或 rule；Linux outbound 的 process 會顯示完整路徑還是只有名稱。
  - **【推論】** 依 flow schema，flow 只帶 `process_name` 字串，沒有 service href。要知道「命中哪個 service」，得自己拿 `process_name` 和 port 去比對 service 定義。

## 8. Lab 適用性評估

Lab PCE 26.2.20 是 on-prem，符合「PCE ≥ 26.2.10」。

| 主機（數量） | VEN | 文件支援 | 評估 |
|---|---|---|---|
| centos-x86_64-9.0（2） | 26.2.20 | **否**（只列 RHEL 9+） | 最有機會實驗的一組。【推論】CentOS 9 應該就是 CentOS Stream 9，與 RHEL 9 同系，kernel 5.14 通常有 BTF 和 cgroup v2，但屬於非官方支援。先查 `ls /sys/kernel/btf/vmlinux`，以及 `stat -fc %T /sys/fs/cgroup` 是否回 `cgroup2fs`。 |
| centos-x86_64-8.0（1） | 26.2.20 | 否（RHEL 8 不在清單） | 不適用。【推論】EL8 預設是 cgroup v1。 |
| ubuntu focal（4） | 26.2.20 | 否 | 不適用。【推論】20.04 預設是 cgroup v1 或 hybrid。 |
| ubuntu jammy（3）、noble（4） | 26.2.20 | 否 | 不在支援範圍。【推論】核心大致符合 BTF 與 cgroup v2 條件，可以試驗，但沒有官方保證。 |
| ubuntu xenial（3） | **23.4.17** | 否 | 完全不適用：VEN 低於 26.2.12。 |

**結論：lab 裡沒有任何一台符合官方支援條件（RHEL 9+），因此沒有可以「依官方文件」使用的主機。** 如果要做非正式驗證，首選是兩台 centos 9，其次是 jammy 和 noble。flag 屬於 org 層級，開啟後不支援的主機會怎樣，文件沒有寫，建議先在單一 policy 範圍內測試。
