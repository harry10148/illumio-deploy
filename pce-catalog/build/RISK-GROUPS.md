# 勒索防護值與合集物件

由 `bin/build_catalog.py` 依 `research/vendor_services.json`、`research/risk_groups.json` 產生。

## 原廠內建物件的勒索防護值（LAB 26.2.20）

目錄照原樣附上 PCE 的 89 個內建 `S-*`（名稱、說明、port、值都不改，validator `vendor_services` 逐一比對），其中 22 個帶原廠的值：

| 內建物件 | port | 分類 | 嚴重度 | OS |
|---|---|---|---|---|
| `S-FTP-CONTROL` | TCP 21 | legacy | medium | windows, linux |
| `S-FTP-DATA` | TCP 20 | legacy | medium | windows, linux |
| `S-HTTP` | TCP 80 | legacy | medium | windows, linux |
| `S-LLMNR` | UDP 5355 | legacy | medium | windows |
| `S-MDNS` | UDP 5353 | legacy | medium | windows, linux |
| `S-METASPLOIT` | UDP 4444, TCP 4444 | legacy | low | windows, linux |
| `S-NETBIOS` | UDP 137-138, TCP 137, TCP 139 | legacy | high | windows |
| `S-NFS` | UDP 2049, TCP 2049 | admin | medium | linux |
| `S-POPV3` | TCP 110 | legacy | low | linux, windows |
| `S-PPTP` | UDP 1723, TCP 1723 | legacy | low | linux, windows |
| `S-RDP` | UDP 3389, TCP 3389 | admin | critical | windows |
| `S-RPC` | TCP 135 | admin | critical | windows, linux |
| `S-SMB` | TCP 445, UDP 445 | admin | critical | windows, linux |
| `S-SSDP` | UDP 1900 | legacy | medium | windows |
| `S-SSH` | UDP 22, TCP 22 | admin | medium | linux |
| `S-SUNRPC` | UDP 111, TCP 111 | legacy | low | linux |
| `S-TEAMVIEWER` | UDP 5938, TCP 5938 | admin | high | linux, windows |
| `S-TELNET` | UDP 23, TCP 23 | admin | medium | linux, windows |
| `S-VNC` | UDP 5900, TCP 5900 | admin | high | linux, windows |
| `S-WINRM` | TCP 5985 | admin | critical | windows |
| `S-WINRM-SECURE` | TCP 5986 | admin | critical | windows |
| `S-WSD` | UDP 3702, TCP 3702 | legacy | medium | windows |

內建物件本身沒有值、由目錄標上去的（`vendor_receives`）：目錄物件併入內建物件時帶過去的值，以及標在內建業務服務上的方向標記：

| 內建物件 | 分類 | 嚴重度 | OS | 依據 |
|---|---|---|---|---|
| `S-RLOGIN` | admin | medium | linux | Cleartext remote shell used for lateral movement; rated like Illumio's Telnet (admin, medium). |
| `S-IMAP` | legacy | low | windows, linux | Cleartext mail retrieval; rated like Illumio's POP3 (legacy, low). |
| `S-KLOGIN` | admin | medium | linux | Kerberos-authenticated rlogin (TCP 543); the catalog's own tag moves onto Illumio's built-in S-KLOGIN, which has none. Kerberized rlogin/rsh, the same remote shell family as rexec/rlogin; rated like Illumio's Telnet (admin, medium). |
| `S-MS-SQL` | legacy | medium | windows, linux | Direction mark, not a deny-list entry: restrict with allow rules. Mallox / TargetCompany ransomware brute-forces exposed SQL Server and runs commands through it as its main initial access. Rated medium: a named ransomware family's main entry. |
| `S-POSTGRESQL` | legacy | low | windows, linux | Direction mark, not a deny-list entry: restrict with allow rules. Mallox affiliates also enter through internet-facing PostgreSQL servers (brute force or RCE). Rated low. |
| `S-MYSQL` | legacy | low | windows, linux | Direction mark, not a deny-list entry: restrict with allow rules. Exposed MySQL/MariaDB servers are wiped and held for ransom by automated campaigns (data extortion, no encryption or lateral spread). Rated low: data extortion only. |
| `S-MONGODB` | legacy | low | windows, linux | Direction mark, not a deny-list entry: restrict with allow rules. Exposed MongoDB servers are wiped and held for ransom by automated campaigns (data extortion, no encryption or lateral spread). Rated low: data extortion only. |

## 勒索防護值（目錄自訂，比照最接近的原廠前例）

PCE 只接受分類 admin／legacy、OS windows／linux（lab test, PCE 26.2.20），資料庫與 ESXi 也只能套這兩組值。

| 目錄物件 | 分類 | 嚴重度 | OS | 依據 | 來源 |
|---|---|---|---|---|---|
| `S-AMMYY-ADMIN` | admin | high | windows | Windows-only remote access tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-ANYDESK-RELAY` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-DAMEWARE-MRC` | admin | high | windows | Windows-only remote access tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-DOCKER-DAEMON-PLAIN` | admin | high | linux | Direction mark, not a deny-list entry: restrict with allow rules. Unauthenticated Docker daemon API 2375 gives root-level remote execution; Kinsing (kdevtmpfsi miner) and TeamTNT deploy containers through it (ATT&CK T1610, T1133). Rated like Illumio's remote-control tools (admin, high). | https://www.aquasec.com/blog/threat-alert-kinsing-malware-container-vulnerability<br>https://attack.mitre.org/techniques/T1610<br>https://attack.mitre.org/groups/G0139 |
| `S-KASEYA-VSA9-AGENT` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-MESHCENTRAL-SERVER` | admin | high | windows, linux | Open-source RMM; MeshAgent used by Medusa and Settra ransomware; rated like Illumio's TeamViewer (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa25-071a<br>https://www.huntress.com/blog/new-settra-ransomware-variant |
| `S-NABLE-NCENTRAL-AGENT` | admin | high | windows, linux | RMM listed in CISA's Medusa ransomware advisory; rated like Illumio's TeamViewer (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa25-071a<br>https://www.cybermaxx.com/resources/when-trusted-tools-turn-hostile |
| `S-NETSUPPORT-MANAGER` | admin | high | windows | Remote control tool deployed before Black Basta ransomware; rated like Illumio's TeamViewer (admin, high). | https://www.microsoft.com/en-us/security/blog/2024/05/15/threat-actors-misusing-quick-assist-in-social-engineering-attacks-leading-to-ransomware<br>https://attack.mitre.org/techniques/T1219/ |
| `S-NINJAONE-REMOTE` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-RADMIN` | admin | high | windows | Windows-only remote access tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-RUSTDESK-HBBR` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-RUSTDESK-HBBS` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-SCREENCONNECT-ONPREM-RELAY` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-SCREENCONNECT-ONPREM-WEB` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-SPLASHTOP-LOCAL` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-VNC-HTTP` | admin | high | windows, linux | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-ACTIVEMQ-OPENWIRE` | legacy | medium | windows, linux | Direction mark, not a deny-list entry: restrict with allow rules. ActiveMQ OpenWire 61616: CVE-2023-46604 unauthenticated RCE exploited to deploy HelloKitty and TellYouThePass ransomware and the Kinsing miner. Rated medium: named ransomware families. | https://www.rapid7.com/blog/post/2023/11/01/etr-suspected-exploitation-of-apache-activemq-cve-2023-46604/<br>https://arcticwolf.com/resources/blog/tellmethetruth-exploitation-of-cve-2023-46604-leading-to-ransomware<br>https://www.trendmicro.com/en/research/23/k/cve-2023-46604-exploited-by-kinsing.html |
| `S-K8S-KUBELET` | legacy | medium | linux | Direction mark, not a deny-list entry: restrict with allow rules. Kubelet API 10250 runs commands in containers; TeamTNT's Hildegard entered through kubelets that allow anonymous access and scanned internal ranges for 10250 (ATT&CK T1609). Rated medium. Category 'legacy' although it is a remote-execution interface: in-cluster traffic to 10250 is heavy (LAB: about 450,000 connections in 7 days), and tools that read 'admin' values as management ports would count all of it. | https://unit42.paloaltonetworks.com/hildegard-malware-teamtnt<br>https://attack.mitre.org/techniques/T1609<br>https://attack.mitre.org/software/S0601 |
| `S-KSHELL` | admin | medium | linux | Kerberos-authenticated rsh (TCP 544). Kerberized rlogin/rsh, the same remote shell family as rexec/rlogin; rated like Illumio's Telnet (admin, medium). | https://attack.mitre.org/techniques/T1021/ |
| `S-REXEC` | admin | medium | linux | Cleartext remote shell used for lateral movement; rated like Illumio's Telnet (admin, medium). | https://attack.mitre.org/techniques/T1021/ |
| `S-SALT-MASTER` | admin | medium | linux | Direction mark, not a deny-list entry: restrict with allow rules. Salt master 4505/4506: CVE-2020-11651 authentication bypass runs commands on every minion; exploited in the wild for cryptominers (CISA KEV). Rated like Illumio's SSH (admin, medium). | https://www.cisa.gov/known-exploited-vulnerabilities-catalog?field_cve=CVE-2020-11651<br>https://www.cyber.gc.ca/en/alerts-advisories/saltstack-vulnerabilities-actively-exploited |
| `S-VEEAM-MOUNT-TO-SERVER` | legacy | medium | windows | Direction mark, not a deny-list entry: restrict with allow rules. Veeam Backup & Replication port 9401: CVE-2023-27532 exploited by Akira, Cuba and FIN7 to reach backup infrastructure. Rated medium: named ransomware groups, reaches the backups. | https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-109a<br>https://labs.withsecure.com/publications/fin7-target-veeam-servers |
| `S-CRYPTOMINER-STRATUM` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |
| `S-ELASTICSEARCH-HTTP` | legacy | low | windows, linux | Direction mark, not a deny-list entry: restrict with allow rules. Exposed Elasticsearch clusters are wiped and held for ransom by automated campaigns (data extortion, no encryption or lateral spread). Rated low: data extortion only. | https://www.sophos.com/en-us/blog/unsecured-elasticsearch-data-replaced-with-ransom-note<br>https://www.ndss-symposium.org/wp-content/uploads/2025-1887-paper.pdf |
| `S-REDIS` | legacy | low | linux | Direction mark, not a deny-list entry: restrict with allow rules. P2PInfect worm spreads through exposed Redis and drops ransomware; impact limited to the Redis user's files. Rated low: no lateral spread of encryption. | https://www.securityweek.com/p2pinfect-worm-now-dropping-ransomware-on-redis-servers |
| `S-RISK-BACK-ORIFICE-31337-UDP` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |
| `S-RISK-COBALT-STRIKE-REST-API-50443` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |
| `S-RISK-EMPIRE-REST-API-1337` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |
| `S-RISK-METASPLOIT-PRO-UI-3790` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |
| `S-RISK-SLIVER-MULTIPLAYER-31337` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |
| `S-TELNET-ALT-2323` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |
| `S-TOR-RELAY` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |
| `S-TOR-SOCKS` | legacy | low | windows, linux | Attack-tool / C2 / Tor default port; rated like Illumio's Metasploit 4444 (legacy, low). | https://attack.mitre.org/techniques/T1571/ |

### 評估過但不標的

以下服務評估過但不標：VEN 管不到、走雲端中繼而封鎖不到、port 範圍太大，或找不到勒索利用紀錄。

| 目錄物件 | 不標原因 | 利用紀錄 | 來源 |
|---|---|---|---|
| `S-ESXI-CIM` | ESXi runs no VEN, so neither the tag nor a deny rule reaches it; disable SLP on the host (VMware KB 76372). | ESXi SLP 427 (with CIM): ESXiArgs ransomware campaign; CISA/FBI advise disabling SLP. ESXi runs no VEN, so the tag only serves policy planning; os 'linux' because PCE accepts only windows/linux. | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-039a<br>https://www.vmware.com/docs/esxiargs-questions-answers |
| `S-ATERA-AGENT` | Cloud-relayed over TCP 443; this object's side ports do not carry the session, so a same-segment deny has no effect. Control with outbound FQDN rules. | Royal and Medusa ransomware actors used Atera. | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-061a<br>https://www.cisa.gov/news-events/cybersecurity-advisories/aa25-071a |
| `S-GOTO-LOGMEIN-PRO-CENTRAL` | Cloud-relayed over TCP 443; this object's side ports do not carry the session, so a same-segment deny has no effect. Control with outbound FQDN rules. | Royal ransomware actors used LogMeIn. | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-061a |
| `S-GOTO-RESOLVE` | Cloud-relayed over TCP 443; this object's side ports do not carry the session, so a same-segment deny has no effect. Control with outbound FQDN rules. | GoTo Resolve preceded The Gentlemen ransomware. | https://thedfirreport.com/2026/05/11/flash-alert-etherrat-and-tuktuk-c2-end-in-the-gentleman-ransomware/ |
| `S-REALVNC-CONNECT-CLOUD` | Cloud-relayed over TCP 443; this object's side ports do not carry the session, so a same-segment deny has no effect. Control with outbound FQDN rules. | No ransomware case specific to RealVNC cloud sessions; direct VNC ports are tagged. |  |
| `S-NOMACHINE-NX` | No public ransomware case found (searched 2026-12-01); re-evaluate when one appears. | None found. |  |
| `S-MECM-REMOTE-CONTROL` | No public ransomware case found (searched 2026-12-01); only red-team research. | Red-team write-up on abusing SCCM Remote Control. | https://www.netero1010-securitylab.com/red-team/abuse-sccm-remote-control-as-native-vnc |
| `S-CONNECTWISE-AUTOMATE-AGENT` | A port range is not tagged: the PCE expands a tagged range into one risk entry per port on every workload of that OS (LAB 26.2.20, 2026-12-01: ConnectWise's UDP 40000-41000 put 1,008 entries on each Windows host), and monitoring tools that read risk_details inherit the whole range as management ports. | RMM whose on-prem servers were targeted to push ransomware; rated like Illumio's TeamViewer (admin, high). | https://www.techtarget.com/cybersecurity/news/252473730/ConnectWise-ransomware-attacks-affecting-Automate-customers<br>https://www.crn.com/news/channel-programs/connectwise-partners-hit-by-ransomware-via-automate-flaw |
| `S-VNC-DISPLAYS` | A port range is not tagged: the PCE expands a tagged range into one risk entry per port on every workload of that OS (LAB 26.2.20, 2026-12-01: ConnectWise's UDP 40000-41000 put 1,008 entries on each Windows host), and monitoring tools that read risk_details inherit the whole range as management ports. VNC on 5900 stays tagged through the vendor value. | VNC on X displays :1-:10; same protocol as Illumio's VNC 5900 (admin, high). | https://www.trendmicro.com/en_us/research/26/c/dissecting-a-warlock-attack.html<br>https://attack.mitre.org/techniques/T1021/005/ |
| `S-ANYDESK-DISCOVERY` | A port range is not tagged: the PCE expands a tagged range into one risk entry per port on every workload of that OS (LAB 26.2.20, 2026-12-01: ConnectWise's UDP 40000-41000 put 1,008 entries on each Windows host), and monitoring tools that read risk_details inherit the whole range as management ports. AnyDesk stays tagged on its relay port 6568. | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-DAMEWARE-CENTRAL` | A port range is not tagged: the PCE expands a tagged range into one risk entry per port on every workload of that OS (LAB 26.2.20, 2026-12-01: ConnectWise's UDP 40000-41000 put 1,008 entries on each Windows host), and monitoring tools that read risk_details inherit the whole range as management ports. DameWare stays tagged on its remote-control port 6129. | Windows-only remote access tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-ANYDESK-DIRECT` | TCP 7070 is widely used by unrelated applications (LAB: an Online Boutique cartservice gRPC port, about 82,000 connections in 37 days), so a port-only tag mislabels them as AnyDesk. AnyDesk stays tagged on its relay port 6568. | Remote access / RMM tool abused by ransomware actors; rated like Illumio's TeamViewer and VNC (admin, high). | https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-SIMPLEHELP-SERVER` | Owner decision 2026-12-01: UDP 80 is rarely used and SimpleHelp's port is configurable, so a value on UDP 80 would rarely mark SimpleHelp; the object moved to the optional file on 2026-12-02. | Ransomware actors exploited unpatched SimpleHelp RMM servers (CVE-2024-57727) for double extortion. | https://www.cisa.gov/news-events/cybersecurity-advisories/aa25-163a<br>https://attack.mitre.org/techniques/T1219/ |
| `S-CLOUDFLARED-TUNNEL` | The tunnel is an outbound connection to Cloudflare's edge on 7844; the value marks listening ports on workloads, so it would show nothing. The service name already identifies the flow on the Traffic page; restrict it with outbound rules. | Akira, Medusa and other ransomware actors install cloudflared for command and control and to tunnel RDP. | https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-109a<br>https://www.cisa.gov/news-events/cybersecurity-advisories/aa25-071a |

有勒索防護值、但不放進嚴重度合集的（web／DNS、多產品共用 port、大範圍，以及方向標記：正常業務服務，只供儀表板檢視、用 allow 規則限制來源）：`S-ACTIVEMQ-OPENWIRE`, `S-DOCKER-DAEMON-PLAIN`, `S-ELASTICSEARCH-HTTP`, `S-K8S-KUBELET`, `S-MONGODB`, `S-MS-SQL`, `S-MYSQL`, `S-POSTGRESQL`, `S-REDIS`, `S-SALT-MASTER`, `S-VEEAM-MOUNT-TO-SERVER`


## 合集物件

### `S-GRP-RANSOMWARE-CRITICAL`

Bundle: catalog services tagged ransomware-risky Critical (RDP, SMB, MS-RPC EPM, WinRM). Deny cuts AD/file-server 445/135 and admin access; add allow exceptions first. Generated from the tags. [ops-catalog v1]

- 成員：S-RDP, S-RPC, S-SMB, S-WINRM, S-WINRM-SECURE
- port：TCP 135, TCP 445, TCP 3389, TCP 5985, TCP 5986, UDP 445, UDP 3389
- 來源：Illumio Visualization Guide 26.1, Ransomware-Risky Services Table

### `S-GRP-RANSOMWARE-HIGH`

Bundle: catalog services tagged ransomware-risky High (NetBIOS, TeamViewer, VNC, RMM tools). Allow sanctioned RMM servers and admin hosts first. Generated from the tags. [ops-catalog v1]

- 成員：S-AMMYY-ADMIN, S-ANYDESK-RELAY, S-DAMEWARE-MRC, S-KASEYA-VSA9-AGENT, S-MESHCENTRAL-SERVER, S-NABLE-NCENTRAL-AGENT, S-NETBIOS, S-NETSUPPORT-MANAGER, S-NINJAONE-REMOTE, S-RADMIN, S-RUSTDESK-HBBR, S-RUSTDESK-HBBS, S-SCREENCONNECT-ONPREM-RELAY, S-SCREENCONNECT-ONPREM-WEB, S-SPLASHTOP-LOCAL, S-TEAMVIEWER, S-VNC, S-VNC-HTTP
- port：TCP 137, TCP 139, TCP 4899, TCP 5280, TCP 5405, TCP 5721, TCP 5800, TCP 5900, TCP 5931, TCP 5938, TCP 6129, TCP 6568, TCP 7075, TCP 8040, TCP 8041, TCP 8783, TCP 21114, TCP 21115, TCP 21116, TCP 21117, TCP 21118, TCP 21119, UDP 137-138, UDP 5721, UDP 5900, UDP 5938, UDP 16990, UDP 21116
- 來源：Illumio Visualization Guide 26.1, Ransomware-Risky Services Table

### `S-GRP-RANSOMWARE-MEDIUM`

Bundle: catalog services tagged ransomware-risky Medium (SSH, Telnet, rexec/rlogin, FTP, NFS, name broadcasts). HTTP 80 excluded. Allow jump hosts and NFS clients first. Generated from the tags. [ops-catalog v1]

- 成員：S-FTP-CONTROL, S-FTP-DATA, S-KLOGIN, S-KSHELL, S-LLMNR, S-MDNS, S-NFS, S-REXEC, S-RLOGIN, S-SSDP, S-SSH, S-TELNET, S-WSD
- port：TCP 20, TCP 21, TCP 22, TCP 23, TCP 512, TCP 513, TCP 543, TCP 544, TCP 2049, TCP 3702, UDP 22, UDP 23, UDP 543, UDP 1900, UDP 2049, UDP 3702, UDP 5353, UDP 5355
- 來源：Illumio Visualization Guide 26.1, Ransomware-Risky Services Table

### `S-GRP-RANSOMWARE-LOW`

Bundle: catalog services tagged ransomware-risky Low (POP3, IMAP, PPTP, rpcbind, attack-tool/C2/Tor ports). Shared 4444 excluded. Suited to a deny rule. Generated from the tags. [ops-catalog v1]

- 成員：S-CRYPTOMINER-STRATUM, S-IMAP, S-POPV3, S-PPTP, S-RISK-BACK-ORIFICE-31337-UDP, S-RISK-COBALT-STRIKE-REST-API-50443, S-RISK-EMPIRE-REST-API-1337, S-RISK-METASPLOIT-PRO-UI-3790, S-RISK-SLIVER-MULTIPLAYER-31337, S-SUNRPC, S-TELNET-ALT-2323, S-TOR-RELAY, S-TOR-SOCKS
- port：TCP 110, TCP 111, TCP 143, TCP 1337, TCP 1723, TCP 2323, TCP 3790, TCP 9030, TCP 9050, TCP 9150, TCP 14444, TCP 31337, TCP 45700, TCP 50443, UDP 111, UDP 1723, UDP 31337
- 來源：Illumio Visualization Guide 26.1, Ransomware-Risky Services Table

### `S-GRP-LATERAL-WINDOWS`

Bundle: Windows lateral movement (ATT&CK T1021 RDP/SMB/DCOM/WinRM, T1047 WMI, PsExec). RPC dynamic 49152-65535 not included. Deny cuts AD, file shares and admin access. [ops-catalog v1]

- 成員：S-RDP, S-SMB, S-NETBIOS, S-RPC, S-WINRM, S-WINRM-SECURE
- port：TCP 135, TCP 137, TCP 139, TCP 445, TCP 3389, TCP 5985, TCP 5986, UDP 137-138, UDP 445, UDP 3389
- 來源：https://attack.mitre.org/techniques/T1021/；https://attack.mitre.org/techniques/T1047/；https://attack.mitre.org/techniques/T1570/

### `S-GRP-LATERAL-REMOTE-SHELL`

Bundle: remote shell / console lateral movement (ATT&CK T1021.004 SSH, T1021.005 VNC; telnet, rexec, rlogin). Deny cuts admin SSH; allow jump hosts first. [ops-catalog v1]

- 成員：S-SSH, S-TELNET, S-REXEC, S-RLOGIN, S-VNC
- port：TCP 22, TCP 23, TCP 512, TCP 513, TCP 5900, UDP 22, UDP 23, UDP 5900
- 來源：https://attack.mitre.org/techniques/T1021/004/；https://attack.mitre.org/techniques/T1021/005/

### `S-GRP-REMOTE-ACCESS-TOOLS`

Bundle: remote access / RMM tools abused by ransomware (ATT&CK T1219, CISA AA23-025A), direct-connection ports only; cloud-relayed sessions use 443 and are not covered. [ops-catalog v1]

- 成員：S-TEAMVIEWER, S-ANYDESK-RELAY, S-SCREENCONNECT-ONPREM-WEB, S-SCREENCONNECT-ONPREM-RELAY, S-SPLASHTOP-LOCAL, S-RUSTDESK-HBBS, S-RUSTDESK-HBBR, S-RADMIN, S-DAMEWARE-MRC, S-DAMEWARE-CENTRAL, S-AMMYY-ADMIN, S-NINJAONE-REMOTE, S-KASEYA-VSA9-AGENT, S-VNC, S-VNC-HTTP
- port：TCP 4899, TCP 5721, TCP 5800, TCP 5900, TCP 5931, TCP 5938, TCP 6129, TCP 6130, TCP 6132-6133, TCP 6568, TCP 7075, TCP 8040, TCP 8041, TCP 8783, TCP 21114, TCP 21115, TCP 21116, TCP 21117, TCP 21118, TCP 21119, UDP 5721, UDP 5900, UDP 5938, UDP 21116
- 來源：https://attack.mitre.org/techniques/T1219/；https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a

### `S-GRP-LEGACY-INSECURE`

Bundle: legacy / cleartext protocols on Illumio's risky list plus name-poisoning targets (ATT&CK T1557.001 LLMNR/NBT-NS/mDNS). HTTP 80 not included. [ops-catalog v1]

- 成員：S-NETBIOS, S-LLMNR, S-MDNS, S-SSDP, S-WSD, S-TELNET, S-FTP-CONTROL, S-POPV3, S-PPTP, S-SUNRPC
- port：TCP 21, TCP 23, TCP 110, TCP 111, TCP 137, TCP 139, TCP 1723, TCP 3702, UDP 23, UDP 111, UDP 137-138, UDP 1723, UDP 1900, UDP 3702, UDP 5353, UDP 5355
- 來源：Illumio Visualization Guide 26.1, Ransomware-Risky Services Table；https://attack.mitre.org/techniques/T1557/001/

### `S-GRP-ATTACK-TOOLS`

Bundle: all S-RISK-* attack-tool / C2 / Tor / miner watchlist ports. No legitimate business use expected; suited to a deny rule. [ops-catalog v1]

- 成員：S-RISK-BACK-ORIFICE-31337-UDP, S-RISK-COBALT-STRIKE-REST-API-50443, S-CRYPTOMINER-STRATUM, S-RISK-EMPIRE-REST-API-1337, S-RISK-METASPLOIT-PRO-UI-3790, S-RISK-SLIVER-MULTIPLAYER-31337, S-TELNET-ALT-2323, S-TOR-RELAY, S-TOR-SOCKS
- port：TCP 1337, TCP 2323, TCP 3790, TCP 9030, TCP 9050, TCP 9150, TCP 14444, TCP 31337, TCP 45700, TCP 50443, UDP 31337
- 來源：https://attack.mitre.org/techniques/T1571/

## 研究清單的每個 port 落在哪裡

來源：`research/part_attacker.json`（攻擊工具與常被濫用的服務）、`research/part_remote.json`（遠端控制工具）。

| 研究項目 | port | 目錄物件 | 合集 | 沒放進合集的原因 |
|---|---|---|---|---|
| metasploit-handler-4444 | tcp/4444 | S-METASPLOIT | — | port 歸另一個物件（S-METASPLOIT），不放合集 |
| metasploit-pro-ui-3790 | tcp/3790 | S-RISK-METASPLOIT-PRO-UI-3790 | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| cobalt-strike-teamserver-50050 | tcp/50050 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| cobalt-strike-rest-api-50443 | tcp/50443 | S-RISK-COBALT-STRIKE-REST-API-50443 | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| sliver-mtls-8888 | tcp/8888 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| sliver-wireguard-53-udp | udp/53 | S-DNS | — | port 歸另一個物件（S-DNS），不放合集 |
| sliver-multiplayer-31337 | tcp/31337 | S-RISK-SLIVER-MULTIPLAYER-31337 | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| empire-rest-api-1337 | tcp/1337 | S-RISK-EMPIRE-REST-API-1337 | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| covenant-ui-7443 | tcp/7443 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| mythic-ui-7443 | tcp/7443 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| chisel-server-8080 | tcp/8080 | S-ALT-HTTP | — | 本項有專屬物件，未放進合集（可加） |
| ngrok-agent-443 | tcp/443 | S-HTTPS | — | 本項有專屬物件，未放進合集（可加） |
| tor-relay-orport-dirport | tcp/9001 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| tor-relay-orport-dirport | tcp/9030 | S-TOR-RELAY | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| tor-socks-9050-9150 | tcp/9050 | S-TOR-SOCKS | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| tor-socks-9050-9150 | tcp/9150 | S-TOR-SOCKS | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| cryptominer-stratum-ports | tcp/3333 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| cryptominer-stratum-ports | tcp/4444 | S-METASPLOIT | — | port 歸另一個物件（S-METASPLOIT），不放合集 |
| cryptominer-stratum-ports | tcp/5555 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| cryptominer-stratum-ports | tcp/7777 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| cryptominer-stratum-ports | tcp/14444 | S-CRYPTOMINER-STRATUM | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| cryptominer-stratum-ports | tcp/45700 | S-CRYPTOMINER-STRATUM | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| back-orifice-31337-udp | udp/31337 | S-RISK-BACK-ORIFICE-31337-UDP | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| irc-6667 | tcp/6667 | S-IRC | — | 本項有專屬物件，未放進合集（可加） |
| socks-1080 | tcp/1080 | S-SOCKS | — | port 歸另一個物件（S-SOCKS），不放合集 |
| socks-1080 | udp/1080 | S-SOCKS-UDP | — | 本項有專屬物件，未放進合集（可加） |
| telnet-23 | tcp/23 | S-TELNET | S-GRP-LATERAL-REMOTE-SHELL, S-GRP-LEGACY-INSECURE, S-GRP-RANSOMWARE-MEDIUM | — |
| telnet-alt-2323 | tcp/2323 | S-TELNET-ALT-2323 | S-GRP-ATTACK-TOOLS, S-GRP-RANSOMWARE-LOW | — |
| docker-api-2375 | tcp/2375 | S-DOCKER-DAEMON-PLAIN | — | 本項有專屬物件，未放進合集（可加） |
| docker-api-tls-2376 | tcp/2376 | S-DOCKER-DAEMON-TLS | — | 本項有專屬物件，未放進合集（可加） |
| redis-6379 | tcp/6379 | S-REDIS | — | 本項有專屬物件，未放進合集（可加） |
| memcached-11211-udp | udp/11211 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| smb-445 | tcp/445 | S-SMB | S-GRP-LATERAL-WINDOWS, S-GRP-RANSOMWARE-CRITICAL | — |
| smb-445 | tcp/139 | S-NETBIOS | S-GRP-LATERAL-WINDOWS, S-GRP-LEGACY-INSECURE, S-GRP-RANSOMWARE-HIGH | — |
| smb-445 | udp/137-138 | S-NETBIOS | S-GRP-LATERAL-WINDOWS, S-GRP-LEGACY-INSECURE, S-GRP-RANSOMWARE-HIGH | — |
| rdp-3389 | tcp/3389 | S-RDP | S-GRP-LATERAL-WINDOWS, S-GRP-RANSOMWARE-CRITICAL | — |
| winrm-5985-5986 | tcp/5985 | S-WINRM | S-GRP-LATERAL-WINDOWS, S-GRP-RANSOMWARE-CRITICAL | — |
| winrm-5985-5986 | tcp/5986 | S-WINRM-SECURE | S-GRP-LATERAL-WINDOWS, S-GRP-RANSOMWARE-CRITICAL | — |
| vnc-5900 | tcp/5900 | S-VNC | S-GRP-LATERAL-REMOTE-SHELL, S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| teamviewer | tcp/5938 | S-TEAMVIEWER | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| teamviewer | udp/5938 | S-TEAMVIEWER | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| teamviewer | tcp/443 | S-HTTPS | — | port 歸另一個物件（S-HTTPS），不放合集 |
| teamviewer | tcp/80 | S-HTTP | — | port 歸另一個物件（S-HTTP），不放合集 |
| anydesk-relay | tcp/80 | S-HTTP | — | port 歸另一個物件（S-HTTP），不放合集 |
| anydesk-relay | tcp/443 | S-HTTPS | — | port 歸另一個物件（S-HTTPS），不放合集 |
| anydesk-relay | tcp/6568 | S-ANYDESK-RELAY | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| anydesk-direct | tcp/7070 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| anydesk-discovery | udp/50001-50003 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| vnc-rfb | tcp/5900 | S-VNC | S-GRP-LATERAL-REMOTE-SHELL, S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| vnc-rfb | udp/5900 | S-VNC | S-GRP-LATERAL-REMOTE-SHELL, S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| vnc-http-and-listen | tcp/5800 | S-VNC-HTTP | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| vnc-http-and-listen | tcp/5500 | S-ORACLE-EM-EXPRESS | — | port 歸另一個物件（S-ORACLE-EM-EXPRESS），不放合集 |
| realvnc-connect-cloud | tcp/443 | S-HTTPS | — | port 歸另一個物件（S-HTTPS），不放合集 |
| realvnc-connect-cloud | udp/3478 | S-STUN-TURN | — | port 歸另一個物件（S-STUN-TURN），不放合集 |
| realvnc-connect-cloud | udp/11000-20000 | — | — | 本項物件含大範圍 port，不放合集 |
| splashtop-cloud | tcp/443 | S-HTTPS | — | port 歸另一個物件（S-HTTPS），不放合集 |
| splashtop-cloud | udp/3479 | S-MEDIA-RELAY-3479 | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| splashtop-local | tcp/6783 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| splashtop-local | tcp/8783 | S-SPLASHTOP-LOCAL | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| screenconnect-onprem-web | tcp/8040 | S-SCREENCONNECT-ONPREM-WEB | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| screenconnect-onprem-relay | tcp/8041 | S-SCREENCONNECT-ONPREM-RELAY | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| chrome-remote-desktop | tcp/443 | S-HTTPS | — | port 歸另一個物件（S-HTTPS），不放合集 |
| chrome-remote-desktop | tcp/3478 | S-STUN-TURN | — | port 歸另一個物件（S-STUN-TURN），不放合集 |
| chrome-remote-desktop | udp/3478 | S-STUN-TURN | — | port 歸另一個物件（S-STUN-TURN），不放合集 |
| rustdesk-hbbs | tcp/21115 | S-RUSTDESK-HBBS | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbs | tcp/21116 | S-RUSTDESK-HBBS | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbs | udp/21116 | S-RUSTDESK-HBBS | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbs | tcp/21118 | S-RUSTDESK-HBBS | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbs | tcp/21114 | S-RUSTDESK-HBBS | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbr | tcp/21117 | S-RUSTDESK-HBBR | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbr | tcp/21119 | S-RUSTDESK-HBBR | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| nomachine-nx | tcp/4000 | S-NOMACHINE-NX | — | 本項物件含大範圍 port，不放合集 |
| nomachine-nx | udp/4000 | S-NOMACHINE-NX | — | 本項物件含大範圍 port，不放合集 |
| nomachine-nx | udp/4011-4999 | S-PXE | — | 本項物件含大範圍 port，不放合集 |
| nomachine-web | tcp/4443 | — | — | 沒有專屬物件：只落在其他物件的大範圍內 |
| radmin | tcp/4899 | S-RADMIN | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| dameware-mrc | tcp/6129 | S-DAMEWARE-MRC | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| dameware-central | tcp/6133 | S-DAMEWARE-CENTRAL | S-GRP-REMOTE-ACCESS-TOOLS | — |
| dameware-central | tcp/6132 | S-DAMEWARE-CENTRAL | S-GRP-REMOTE-ACCESS-TOOLS | — |
| dameware-central | tcp/6130 | S-DAMEWARE-CENTRAL | S-GRP-REMOTE-ACCESS-TOOLS | — |
| dameware-central | tcp/443 | S-HTTPS | — | port 歸另一個物件（S-HTTPS），不放合集 |
| kaseya-vsa9-agent | tcp/5721 | S-KASEYA-VSA9-AGENT | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| kaseya-vsa9-agent | udp/5721 | S-KASEYA-VSA9-AGENT | S-GRP-RANSOMWARE-HIGH, S-GRP-REMOTE-ACCESS-TOOLS | — |
| simplehelp-server | tcp/80 | S-HTTP | — | port 歸另一個物件（S-HTTP），不放合集 |
| simplehelp-server | tcp/443 | S-HTTPS | — | port 歸另一個物件（S-HTTPS），不放合集 |
| simplehelp-server | udp/80 | S-SIMPLEHELP-SERVER | — | 本項有專屬物件，未放進合集（可加） |
| simplehelp-server | udp/443 | S-HTTPS-UDP | — | port 歸另一個物件（S-HTTPS-UDP），不放合集 |
| meshcentral-server | tcp/443 | S-HTTPS | — | port 歸另一個物件（S-HTTPS），不放合集 |
| meshcentral-server | tcp/80 | S-HTTP | — | port 歸另一個物件（S-HTTP），不放合集 |
| meshcentral-server | tcp/4433 | S-PUPPET-CONSOLE | — | port 歸另一個物件（S-PUPPET-CONSOLE），不放合集 |
| meshcentral-server | udp/16990 | S-MESHCENTRAL-SERVER | S-GRP-RANSOMWARE-HIGH | — |
| vnc-displays | tcp/5901-5910 | S-VNC-DISPLAYS | — | 本項有專屬物件，未放進合集（可加） |
| netsupport-manager | tcp/5405 | S-NETSUPPORT-MANAGER | S-GRP-RANSOMWARE-HIGH | — |
