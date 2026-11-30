# 勒索防護值與合集物件

由 `bin/build_catalog.py` 依 `research/risk_groups.json` 產生。

## 勒索防護值（照 PCE 內建 S-* 的值，LAB 26.2.20）

| 目錄物件 | 原廠物件 | 分類 | 嚴重度 | OS |
|---|---|---|---|---|
| `SVC-FTP-CONTROL` | S-FTP-CONTROL | legacy | medium | windows, linux |
| `SVC-HTTP` | S-HTTP | legacy | medium | windows, linux |
| `SVC-LLMNR` | S-LLMNR | legacy | medium | windows |
| `SVC-MDNS` | S-MDNS | legacy | medium | windows, linux |
| `SVC-MS-RPC-EPM` | S-RPC | admin | critical | windows, linux |
| `SVC-NETBIOS-DGM` | S-NETBIOS | legacy | high | windows |
| `SVC-NETBIOS-NS` | S-NETBIOS | legacy | high | windows |
| `SVC-NETBIOS-SSN` | S-NETBIOS | legacy | high | windows |
| `SVC-NFS` | S-NFS | admin | medium | linux |
| `SVC-POP3` | S-POPV3 | legacy | low | linux, windows |
| `SVC-PPTP` | S-PPTP | legacy | low | linux, windows |
| `SVC-RDP` | S-RDP | admin | critical | windows |
| `SVC-RPCBIND` | S-SUNRPC | legacy | low | linux |
| `SVC-SMB` | S-SMB | admin | critical | windows, linux |
| `SVC-SSDP` | S-SSDP | legacy | medium | windows |
| `SVC-SSH` | S-SSH | admin | medium | linux |
| `SVC-TCP-4444-SHARED` | S-METASPLOIT | legacy | low | windows, linux |
| `SVC-TEAMVIEWER` | S-TEAMVIEWER | admin | high | linux, windows |
| `SVC-TELNET` | S-TELNET | admin | medium | linux, windows |
| `SVC-VNC-5900` | S-VNC | admin | high | linux, windows |
| `SVC-VNC-RFB` | S-VNC | admin | high | linux, windows |
| `SVC-WINRM` | S-WINRM, S-WINRM-SECURE | admin | critical | windows |
| `SVC-WS-DISCOVERY` | S-WSD | legacy | medium | windows |

原廠 port 中目錄沒有物件、因此沒有值的：

- 23/udp（S-TELNET）
- 445/udp（S-SMB）
- 137/tcp（S-NETBIOS）
- 22/udp（S-SSH）
- 20/tcp（S-FTP-DATA）：FTP active data; catalog marks it do-not-import (source-side port, not a destination service)
- 1723/udp（S-PPTP）
- 3702/tcp（S-WSD）
- 4444/udp（S-METASPLOIT）

## 合集物件

### `SVC-GRP-RANSOMWARE-CRITICAL`

Bundle: Illumio ransomware-risky services rated Critical (RDP, SMB, MS-RPC EPM, WinRM). Deny cuts AD/file-server 445/135 and admin RDP; add allow exceptions first. [ops-catalog v1]

- 成員：SVC-RDP, SVC-SMB, SVC-MS-RPC-EPM, SVC-WINRM
- port：TCP 135, TCP 445, TCP 3389, TCP 5985, TCP 5986, UDP 3389
- 來源：Illumio Visualization Guide 26.1, Ransomware-Risky Services Table

### `SVC-GRP-RANSOMWARE-HIGH`

Bundle: Illumio ransomware-risky services rated High (NetBIOS 137-139, TeamViewer, VNC). Deny cuts legacy Windows name/file sharing and remote support tools. [ops-catalog v1]

- 成員：SVC-NETBIOS-NS, SVC-NETBIOS-DGM, SVC-NETBIOS-SSN, SVC-TEAMVIEWER, SVC-VNC-5900, SVC-VNC-RFB
- port：TCP 139, TCP 5900, TCP 5938, UDP 137, UDP 138, UDP 5900, UDP 5938
- 來源：Illumio Visualization Guide 26.1, Ransomware-Risky Services Table

### `SVC-GRP-LATERAL-WINDOWS`

Bundle: Windows lateral movement (ATT&CK T1021 RDP/SMB/DCOM/WinRM, T1047 WMI, PsExec). RPC dynamic 49152-65535 not included. Deny cuts AD, file shares and admin access. [ops-catalog v1]

- 成員：SVC-RDP, SVC-SMB, SVC-NETBIOS-SSN, SVC-MS-RPC-EPM, SVC-WINRM
- port：TCP 135, TCP 139, TCP 445, TCP 3389, TCP 5985, TCP 5986, UDP 3389
- 來源：https://attack.mitre.org/techniques/T1021/；https://attack.mitre.org/techniques/T1047/；https://attack.mitre.org/techniques/T1570/

### `SVC-GRP-LATERAL-REMOTE-SHELL`

Bundle: remote shell / console lateral movement (ATT&CK T1021.004 SSH, T1021.005 VNC; telnet, rexec, rlogin). Deny cuts admin SSH; allow jump hosts first. [ops-catalog v1]

- 成員：SVC-SSH, SVC-TELNET, SVC-REXEC, SVC-RLOGIN, SVC-VNC-5900, SVC-VNC-RFB
- port：TCP 22, TCP 23, TCP 512, TCP 513, TCP 5900, UDP 5900
- 來源：https://attack.mitre.org/techniques/T1021/004/；https://attack.mitre.org/techniques/T1021/005/

### `SVC-GRP-REMOTE-ACCESS-TOOLS`

Bundle: remote access / RMM tools abused by ransomware (ATT&CK T1219, CISA AA23-025A), direct-connection ports only; cloud-relayed sessions use 443 and are not covered. [ops-catalog v1]

- 成員：SVC-TEAMVIEWER, SVC-ANYDESK-DIRECT, SVC-ANYDESK-RELAY, SVC-ANYDESK-DISCOVERY, SVC-SCREENCONNECT-ONPREM-WEB, SVC-SCREENCONNECT-ONPREM-RELAY, SVC-SPLASHTOP-LOCAL, SVC-RUSTDESK-HBBS, SVC-RUSTDESK-HBBR, SVC-RADMIN, SVC-DAMEWARE-MRC, SVC-DAMEWARE-CENTRAL, SVC-AMMYY-ADMIN, SVC-NINJAONE-REMOTE, SVC-KASEYA-VSA9-AGENT, SVC-VNC-5900, SVC-VNC-RFB, SVC-VNC-HTTP
- port：TCP 4899, TCP 5721, TCP 5800, TCP 5900, TCP 5931, TCP 5938, TCP 6129, TCP 6130, TCP 6132-6133, TCP 6568, TCP 7070, TCP 7075, TCP 8040, TCP 8041, TCP 8783, TCP 21114, TCP 21115, TCP 21116, TCP 21117, TCP 21118, TCP 21119, UDP 5721, UDP 5900, UDP 5938, UDP 21116, UDP 50001-50003
- 來源：https://attack.mitre.org/techniques/T1219/；https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a

### `SVC-GRP-LEGACY-INSECURE`

Bundle: legacy / cleartext protocols on Illumio's risky list plus name-poisoning targets (ATT&CK T1557.001 LLMNR/NBT-NS/mDNS). HTTP 80 not included. [ops-catalog v1]

- 成員：SVC-NETBIOS-NS, SVC-NETBIOS-DGM, SVC-NETBIOS-SSN, SVC-LLMNR, SVC-MDNS, SVC-SSDP, SVC-WS-DISCOVERY, SVC-TELNET, SVC-FTP-CONTROL, SVC-POP3, SVC-PPTP, SVC-RPCBIND
- port：TCP 21, TCP 23, TCP 110, TCP 111, TCP 139, TCP 1723, TCP 5355, UDP 111, UDP 137, UDP 138, UDP 1900, UDP 3702, UDP 5353, UDP 5355
- 來源：Illumio Visualization Guide 26.1, Ransomware-Risky Services Table；https://attack.mitre.org/techniques/T1557/001/

### `SVC-GRP-ATTACK-TOOLS`

Bundle: all SVC-RISK-* attack-tool / C2 / Tor / miner watchlist ports. No legitimate business use expected; suited to a deny rule. [ops-catalog v1]

- 成員：SVC-RISK-BACK-ORIFICE-31337-UDP, SVC-RISK-COBALT-STRIKE-REST-API-50443, SVC-RISK-CRYPTOMINER-STRATUM-PORTS, SVC-RISK-EMPIRE-REST-API-1337, SVC-RISK-METASPLOIT-PRO-UI-3790, SVC-RISK-SLIVER-MULTIPLAYER-31337, SVC-RISK-TELNET-ALT-2323, SVC-RISK-TOR-RELAY-ORPORT-DIRPORT, SVC-RISK-TOR-SOCKS-9050-9150
- port：TCP 1337, TCP 2323, TCP 3333, TCP 3790, TCP 7777, TCP 9030, TCP 9050, TCP 9150, TCP 14444, TCP 31337, TCP 45700, TCP 50443, UDP 31337
- 來源：https://attack.mitre.org/techniques/T1571/

## 研究清單的每個 port 落在哪裡

來源：`research/part_attacker.json`（攻擊工具與常被濫用的服務）、`research/part_remote.json`（遠端控制工具）。

| 研究項目 | port | 目錄物件 | 合集 | 沒放進合集的原因 |
|---|---|---|---|---|
| metasploit-handler-4444 | tcp/4444 | SVC-TCP-4444-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| metasploit-pro-ui-3790 | tcp/3790 | SVC-RISK-METASPLOIT-PRO-UI-3790 | ATTACK-TOOLS | — |
| cobalt-strike-teamserver-50050 | tcp/50050 | SVC-MS-TEAMS-QOS-CLIENT-PORTS | — | port 歸另一個物件（SVC-MS-TEAMS-QOS-CLIENT-PORTS），不放合集 |
| cobalt-strike-rest-api-50443 | tcp/50443 | SVC-RISK-COBALT-STRIKE-REST-API-50443 | ATTACK-TOOLS | — |
| sliver-mtls-8888 | tcp/8888 | SVC-TCP-8888-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| sliver-wireguard-53-udp | udp/53 | SVC-DNS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| sliver-multiplayer-31337 | tcp/31337 | SVC-RISK-SLIVER-MULTIPLAYER-31337 | ATTACK-TOOLS | — |
| empire-rest-api-1337 | tcp/1337 | SVC-RISK-EMPIRE-REST-API-1337 | ATTACK-TOOLS | — |
| covenant-ui-7443 | tcp/7443 | SVC-TCP-7443-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| mythic-ui-7443 | tcp/7443 | SVC-TCP-7443-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| chisel-server-8080 | tcp/8080 | SVC-TCP-8080-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| ngrok-agent-443 | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| tor-relay-orport-dirport | tcp/9001 | SVC-ARCSIGHT-CONNECTOR-MGMT | — | port 歸另一個物件（SVC-ARCSIGHT-CONNECTOR-MGMT），不放合集 |
| tor-relay-orport-dirport | tcp/9030 | SVC-RISK-TOR-RELAY-ORPORT-DIRPORT | ATTACK-TOOLS | — |
| tor-socks-9050-9150 | tcp/9050 | SVC-RISK-TOR-SOCKS-9050-9150 | ATTACK-TOOLS | — |
| tor-socks-9050-9150 | tcp/9150 | SVC-RISK-TOR-SOCKS-9050-9150 | ATTACK-TOOLS | — |
| cryptominer-stratum-ports | tcp/3333 | SVC-RISK-CRYPTOMINER-STRATUM-PORTS | ATTACK-TOOLS | — |
| cryptominer-stratum-ports | tcp/4444 | SVC-TCP-4444-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| cryptominer-stratum-ports | tcp/5555 | SVC-GRAYLOG-RAW | — | port 歸另一個物件（SVC-GRAYLOG-RAW），不放合集 |
| cryptominer-stratum-ports | tcp/7777 | SVC-RISK-CRYPTOMINER-STRATUM-PORTS | ATTACK-TOOLS | — |
| cryptominer-stratum-ports | tcp/14444 | SVC-RISK-CRYPTOMINER-STRATUM-PORTS | ATTACK-TOOLS | — |
| cryptominer-stratum-ports | tcp/45700 | SVC-RISK-CRYPTOMINER-STRATUM-PORTS | ATTACK-TOOLS | — |
| back-orifice-31337-udp | udp/31337 | SVC-RISK-BACK-ORIFICE-31337-UDP | ATTACK-TOOLS | — |
| irc-6667 | tcp/6667 | SVC-IRC | — | 本項有專屬物件，未放進合集（可加） |
| socks-1080 | tcp/1080 | SVC-SOCKS | — | port 歸另一個物件（SVC-SOCKS），不放合集 |
| socks-1080 | udp/1080 | SVC-SOCKS-1080 | — | 本項有專屬物件，未放進合集（可加） |
| telnet-23 | tcp/23 | SVC-TELNET | LATERAL-REMOTE-SHELL, LEGACY-INSECURE | — |
| telnet-alt-2323 | tcp/2323 | SVC-RISK-TELNET-ALT-2323 | ATTACK-TOOLS | — |
| docker-api-2375 | tcp/2375 | SVC-DOCKER-DAEMON-PLAIN | — | 本項有專屬物件，未放進合集（可加） |
| docker-api-tls-2376 | tcp/2376 | SVC-DOCKER-DAEMON-TLS | — | 本項有專屬物件，未放進合集（可加） |
| redis-6379 | tcp/6379 | SVC-REDIS | — | 本項有專屬物件，未放進合集（可加） |
| memcached-11211-udp | udp/11211 | SVC-MEMCACHED-UDP | — | 本項有專屬物件，未放進合集（可加） |
| smb-445 | tcp/445 | SVC-SMB | LATERAL-WINDOWS, RANSOMWARE-CRITICAL | — |
| smb-445 | tcp/139 | SVC-NETBIOS-SSN | LATERAL-WINDOWS, LEGACY-INSECURE, RANSOMWARE-HIGH | — |
| smb-445 | udp/137-138 | SVC-NETBIOS-NS | LEGACY-INSECURE, RANSOMWARE-HIGH | — |
| rdp-3389 | tcp/3389 | SVC-RDP | LATERAL-WINDOWS, RANSOMWARE-CRITICAL | — |
| winrm-5985-5986 | tcp/5985 | SVC-WINRM | LATERAL-WINDOWS, RANSOMWARE-CRITICAL | — |
| winrm-5985-5986 | tcp/5986 | SVC-WINRM | LATERAL-WINDOWS, RANSOMWARE-CRITICAL | — |
| vnc-5900 | tcp/5900 | SVC-VNC-5900 | LATERAL-REMOTE-SHELL, RANSOMWARE-HIGH, REMOTE-ACCESS-TOOLS | — |
| teamviewer | tcp/5938 | SVC-TEAMVIEWER | RANSOMWARE-HIGH, REMOTE-ACCESS-TOOLS | — |
| teamviewer | udp/5938 | SVC-TEAMVIEWER | RANSOMWARE-HIGH, REMOTE-ACCESS-TOOLS | — |
| teamviewer | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| teamviewer | tcp/80 | SVC-HTTP | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| anydesk-relay | tcp/80 | SVC-HTTP | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| anydesk-relay | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| anydesk-relay | tcp/6568 | SVC-ANYDESK-RELAY | REMOTE-ACCESS-TOOLS | — |
| anydesk-direct | tcp/7070 | SVC-ANYDESK-DIRECT | REMOTE-ACCESS-TOOLS | — |
| anydesk-discovery | udp/50001-50003 | SVC-ANYDESK-DISCOVERY | REMOTE-ACCESS-TOOLS | — |
| vnc-rfb | tcp/5900 | SVC-VNC-5900 | LATERAL-REMOTE-SHELL, RANSOMWARE-HIGH, REMOTE-ACCESS-TOOLS | — |
| vnc-rfb | udp/5900 | SVC-VNC-RFB | LATERAL-REMOTE-SHELL, RANSOMWARE-HIGH, REMOTE-ACCESS-TOOLS | — |
| vnc-http-and-listen | tcp/5800 | SVC-VNC-HTTP | REMOTE-ACCESS-TOOLS | — |
| vnc-http-and-listen | tcp/5500 | SVC-ORACLE-EM-EXPRESS | — | port 歸另一個物件（SVC-ORACLE-EM-EXPRESS），不放合集 |
| realvnc-connect-cloud | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| realvnc-connect-cloud | udp/3478 | SVC-UDP-3478-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| realvnc-connect-cloud | udp/11000-20000 | — | — | 本項物件含大範圍 port，不放合集 |
| splashtop-cloud | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| splashtop-cloud | udp/3479 | SVC-UDP-3479-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| splashtop-local | tcp/6783 | SVC-WEAVE-CONTROL | — | port 歸另一個物件（SVC-WEAVE-CONTROL），不放合集 |
| splashtop-local | tcp/8783 | SVC-SPLASHTOP-LOCAL | REMOTE-ACCESS-TOOLS | — |
| screenconnect-onprem-web | tcp/8040 | SVC-SCREENCONNECT-ONPREM-WEB | REMOTE-ACCESS-TOOLS | — |
| screenconnect-onprem-relay | tcp/8041 | SVC-SCREENCONNECT-ONPREM-RELAY | REMOTE-ACCESS-TOOLS | — |
| chrome-remote-desktop | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| chrome-remote-desktop | tcp/3478 | SVC-STUN-TURN | — | port 歸另一個物件（SVC-STUN-TURN），不放合集 |
| chrome-remote-desktop | udp/3478 | SVC-UDP-3478-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| rustdesk-hbbs | tcp/21115 | SVC-RUSTDESK-HBBS | REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbs | tcp/21116 | SVC-RUSTDESK-HBBS | REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbs | udp/21116 | SVC-RUSTDESK-HBBS | REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbs | tcp/21118 | SVC-RUSTDESK-HBBS | REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbs | tcp/21114 | SVC-RUSTDESK-HBBS | REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbr | tcp/21117 | SVC-RUSTDESK-HBBR | REMOTE-ACCESS-TOOLS | — |
| rustdesk-hbbr | tcp/21119 | SVC-RUSTDESK-HBBR | REMOTE-ACCESS-TOOLS | — |
| nomachine-nx | tcp/4000 | SVC-NOMACHINE-NX | — | 本項物件含大範圍 port，不放合集 |
| nomachine-nx | udp/4000 | SVC-NOMACHINE-NX | — | 本項物件含大範圍 port，不放合集 |
| nomachine-nx | udp/4011-4999 | SVC-PXE-PROXYDHCP | — | 本項物件含大範圍 port，不放合集 |
| nomachine-web | tcp/4443 | SVC-TCP-4443-SHARED | — | 多個產品共用的 port，擋了會連帶擋掉其他產品 |
| radmin | tcp/4899 | SVC-RADMIN | REMOTE-ACCESS-TOOLS | — |
| dameware-mrc | tcp/6129 | SVC-DAMEWARE-MRC | REMOTE-ACCESS-TOOLS | — |
| dameware-central | tcp/6133 | SVC-DAMEWARE-CENTRAL | REMOTE-ACCESS-TOOLS | — |
| dameware-central | tcp/6132 | SVC-DAMEWARE-CENTRAL | REMOTE-ACCESS-TOOLS | — |
| dameware-central | tcp/6130 | SVC-DAMEWARE-CENTRAL | REMOTE-ACCESS-TOOLS | — |
| dameware-central | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| kaseya-vsa9-agent | tcp/5721 | SVC-KASEYA-VSA9-AGENT | REMOTE-ACCESS-TOOLS | — |
| kaseya-vsa9-agent | udp/5721 | SVC-KASEYA-VSA9-AGENT | REMOTE-ACCESS-TOOLS | — |
| simplehelp-server | tcp/80 | SVC-HTTP | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| simplehelp-server | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| simplehelp-server | udp/80 | SVC-SIMPLEHELP-SERVER | — | 本項有專屬物件，未放進合集（可加） |
| simplehelp-server | udp/443 | SVC-HTTP3-QUIC | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| meshcentral-server | tcp/443 | SVC-HTTPS | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| meshcentral-server | tcp/80 | SVC-HTTP | — | 通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量 |
| meshcentral-server | tcp/4433 | SVC-PUPPET-CONSOLE | — | port 歸另一個物件（SVC-PUPPET-CONSOLE），不放合集 |
| meshcentral-server | udp/16990 | SVC-MESHCENTRAL-SERVER | — | 本項有專屬物件，未放進合集（可加） |
