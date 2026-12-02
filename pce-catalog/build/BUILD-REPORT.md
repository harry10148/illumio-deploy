# OPS Catalog Build Report

Deterministic output generated from the read-only research inputs.

## Objects by module

Counts include service and IP list rows for every ship value.

- `backup` / `module`: 19
- `backup` / `reference`: 1
- `bigdata` / `module`: 45
- `bigdata` / `reference`: 3
- `containers-mesh` / `module`: 28
- `containers-mesh` / `reference`: 2
- `core-network` / `core`: 69
- `core-network` / `do-not-import`: 3
- `core-network` / `reference`: 21
- `database-core` / `core`: 3
- `database-core` / `reference`: 2
- `database-ext` / `module`: 10
- `devops` / `module`: 12
- `devops` / `reference`: 6
- `egress-fqdn` / `manual`: 3
- `identity` / `module`: 2
- `identity` / `reference`: 3
- `illumio` / `module`: 6
- `illumio` / `reference`: 3
- `kubernetes` / `module`: 14
- `kubernetes` / `reference`: 2
- `logging-siem` / `module`: 12
- `logging-siem` / `reference`: 6
- `messaging` / `module`: 53
- `messaging` / `reference`: 6
- `microsoft-apps` / `module`: 22
- `microsoft-apps` / `reference`: 14
- `monitoring` / `module`: 53
- `monitoring` / `reference`: 2
- `proc-windows` / `module`: 45
- `reference` / `reference`: 3
- `remote-access` / `module`: 8
- `remote-access` / `reference`: 2
- `risk-groups` / `module`: 9
- `risk-watchlist` / `module`: 9
- `risk-watchlist` / `reference`: 4
- `sap` / `module`: 14
- `security-tools` / `module`: 81
- `security-tools` / `reference`: 9
- `shared-ports` / `core`: 12
- `site-placeholders` / `module`: 10
- `vdi` / `module`: 10
- `vdi` / `reference`: 1
- `vendor-builtin` / `core`: 89
- `virtualization` / `module`: 19
- `virtualization` / `reference`: 3
- `vpn` / `module`: 2
- `vpn` / `reference`: 2
- `windows-ad` / `core`: 1
- `windows-ad` / `do-not-import`: 1
- `windows-ad` / `module`: 1
- `windows-ad` / `reference`: 8

Counts include all service and IP list rows, including reference and do-not-import.

## Dropped / not imported research entries

Total entries reported: 79

- `IP list ship=do-not-ship`: 3
- `Windows Server 2003/XP-era range only; current Windows uses SVC-MS-RPC-DYNAMIC-HIGH`: 1
- `explicitly marked do_not_import / do-not-import policy`: 3
- `low confidence`: 13
- `merged into identical effective port/process condition`: 3
- `negotiated or server-selected destination range must be pinned / handled first`: 5
- `note only`: 5
- `obsolete RFC 913 protocol retained for reference`: 1
- `outbound process object (windows_egress_services) not shipped`: 13
- `removed unexpanded template marker (< or >) in source fields`: 7
- `requires server-side pinning before a usable port object can be imported`: 4
- `source port / socket pool, not a destination service`: 1
- `superseded by research/proc_win_curated.json`: 20

| Research ID | Reason |
|---|---|
| `ad-kdc-process` | superseded by research/proc_win_curated.json |
| `ad-ldap-process` | superseded by research/proc_win_curated.json |
| `ad-netlogon-rpc` | merged into identical effective port/process condition: ad-lsa-sam-rpc |
| `ad-rpc-lsass-process` | superseded by research/proc_win_curated.json |
| `ad-rpc-ntds-replication` | merged into identical effective port/process condition: ad-lsa-sam-rpc |
| `ad-w32time-process` | superseded by research/proc_win_curated.json |
| `adcs-process` | superseded by research/proc_win_curated.json |
| `adcs-rpc-enrollment` | note only: narrowing text with a placeholder omitted from description |
| `any-ipv6` | removed unexpanded template marker (< or >) in source fields |
| `citrix-storefront-xml` | merged into identical effective port/process condition: citrix-storefront-client |
| `cloud-provider-ip-ranges` | IP list ship=do-not-ship |
| `cluster-process` | superseded by research/proc_win_curated.json |
| `curated-out-bitsadmin` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-certutil` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-chrome` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-curl` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-defender` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-msedge` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-mshta` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-msiexec` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-mstsc` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-powershell` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-pwsh` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-regsvr32` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `curated-out-rundll32` | outbound process object (windows_egress_services) not shipped: workloader cannot import it |
| `dfsr-process` | superseded by research/proc_win_curated.json |
| `dfsr-rpc` | note only: narrowing text with a placeholder omitted from description |
| `dhcp-process` | superseded by research/proc_win_curated.json |
| `dhcpv6-multicast` | removed unexpanded template marker (< or >) in source fields |
| `dns-server-process` | superseded by research/proc_win_curated.json |
| `dns-socket-pool` | note only: narrowing text with a placeholder omitted from description |
| `dns-socket-pool` | source port / socket pool, not a destination service |
| `ephemeral-iana-windows` | explicitly marked do_not_import / do-not-import policy |
| `ephemeral-linux` | explicitly marked do_not_import / do-not-import policy |
| `exchange-transport-process` | superseded by research/proc_win_curated.json |
| `fqdn-gcp-metadata` | IP list ship=do-not-ship |
| `fqdn-microsoft-365` | removed unexpanded template marker (< or >) in source fields |
| `fqdn-public-ntp` | removed unexpanded template marker (< or >) in source fields |
| `fqdn-rhel-cdn` | removed unexpanded template marker (< or >) in source fields |
| `ftp-data-active` | explicitly marked do_not_import / do-not-import policy |
| `ftp-data-passive` | requires server-side pinning before a usable port object can be imported |
| `fullbogons-feed` | IP list ship=do-not-ship |
| `h323` | negotiated or server-selected destination range must be pinned / handled first |
| `hazelcast-multicast` | low confidence |
| `http-alt-8000` | low confidence |
| `http-alt-8008` | low confidence |
| `http-alt-8080` | low confidence |
| `http-alt-8888` | low confidence |
| `https-alt-8443` | low confidence |
| `illumio-pce` | removed unexpanded template marker (< or >) in source fields |
| `illumio-pce-mgmt-separate` | low confidence |
| `kafka-broker-tls` | low confidence |
| `kerberos-iv` | low confidence |
| `limited-broadcast` | removed unexpanded template marker (< or >) in source fields |
| `mecm-client-agent-process` | superseded by research/proc_win_curated.json |
| `mecm-remote-control-process` | superseded by research/proc_win_curated.json |
| `ms-rpc-dynamic-high` | note only: narrowing text with a placeholder omitted from description |
| `ms-rpc-dynamic-legacy` | Windows Server 2003/XP-era range only; current Windows uses SVC-MS-RPC-DYNAMIC-HIGH |
| `msdtc` | note only: narrowing text with a placeholder omitted from description |
| `netflow` | low confidence |
| `nfsv3-aux` | requires server-side pinning before a usable port object can be imported |
| `rds-rdp-process` | superseded by research/proc_win_curated.json |
| `rtp-media` | requires server-side pinning before a usable port object can be imported |
| `rtsp` | negotiated or server-selected destination range must be pinned / handled first |
| `sftp-rfc913` | obsolete RFC 913 protocol retained for reference |
| `sql-ag-endpoint-process` | superseded by research/proc_win_curated.json |
| `sql-browser-process` | superseded by research/proc_win_curated.json |
| `sql-engine-named-dynamic` | superseded by research/proc_win_curated.json |
| `sql-engine-process` | superseded by research/proc_win_curated.json |
| `ssas-process` | superseded by research/proc_win_curated.json |
| `syslog-reliable-beep` | low confidence |
| `syslog-relp` | low confidence |
| `tftp` | negotiated or server-selected destination range must be pinned / handled first |
| `traceroute-udp` | negotiated or server-selected destination range must be pinned / handled first |
| `turn-relay` | requires server-side pinning before a usable port object can be imported |
| `vnc` | negotiated or server-selected destination range must be pinned / handled first |
| `wazuh-5-agent-https` | low confidence |
| `winrm-process` | superseded by research/proc_win_curated.json |
| `wmi-fixed-port` | superseded by research/proc_win_curated.json |

## Medium confidence entries

- `ammyy-admin` → `remote-access`
- `arcsight-connector-mgmt` → `logging-siem`
- `cassandra-thrift-legacy` → `bigdata`
- `citrix-hdx-audio-udp` → `vdi`
- `citrix-sta` → `vdi`
- `cldap` → `core-network`
- `confluent-rest-ksqldb` → `messaging`
- `coredns-metrics` → `kubernetes`
- `couchbase-metrics` → `bigdata`
- `crowdstrike-falcon-sensor` → `security-tools`
- `cryptominer-stratum-ports` → `risk-watchlist`
- `db2-ssl` → `messaging`
- `dhcp-mgmt-rpc` → `windows-ad`
- `dns-socket-pool` → `windows-ad`
- `eset-protect-web-console` → `security-tools`
- `exchange-backend-444` → `microsoft-apps`
- `forescout-secureconnector-linux` → `security-tools`
- `fortigate-ssl-vpn` → `vpn`
- `frs-rpc` → `windows-ad`
- `ftps-implicit` → `core-network`
- `goto-resolve` → `security-tools`
- `graylog-beats` → `logging-siem`
- `graylog-forwarder` → `logging-siem`
- `graylog-raw` → `logging-siem`
- `graylog-syslog` → `logging-siem`
- `hana-system-replication` → `sap`
- `hbase-rest-thrift` → `bigdata`
- `hbase-rest-thrift-ui` → `bigdata`
- `hdfs-journalnode` → `bigdata`
- `ignite-rest-jmx` → `messaging`
- `illumio-cven-kubelink` → `illumio`
- `irc` → `core-network`
- `k8s-cloud-controller-manager` → `kubernetes`
- `kafka-kraft-controller` → `messaging`
- `klogin-kshell` → `core-network`
- `ldaps` → `core-network`
- `mongodb-mongocryptd` → `database-ext`
- `mssql-ssrs-https` → `database-ext`
- `mysql-router` → `database-ext`
- `neo4j-metrics` → `messaging`
- `netbackup-web` → `backup`
- `nfsv3-aux` → `core-network`
- `ngrok-agent` → `security-tools`
- `ngrok-agent-443` → `risk-watchlist`
- `ninjaone-agent` → `remote-access`
- `nsclient-web` → `monitoring`
- `openvpn-tcp` → `core-network`
- `oracle-asm-listener` → `database-ext`
- `oracle-connection-manager` → `database-ext`
- `oracle-em-express` → `database-ext`
- `oracle-rac-interconnect` → `database-ext`
- `oracle-rac-ons` → `database-ext`
- `patroni-rest` → `messaging`
- `ptp` → `core-network`
- `rapid7-agent-listening` → `security-tools`
- `raw-printing-9100` → `core-network`
- `rexec` → `core-network`
- `rsh` → `core-network`
- `rtp-media` → `core-network`
- `sap-as-java-http` → `sap`
- `sap-enqueue` → `sap`
- `sharepoint-rpc-dynamic` → `microsoft-apps`
- `sharepoint-user-code` → `microsoft-apps`
- `sophos-enterprise-console-legacy` → `security-tools`
- `splunk-idx-replication` → `logging-siem`
- `splunk-shc-replication` → `logging-siem`
- `ssis` → `microsoft-apps`
- `syslog-tcp` → `core-network`
- `tailscale-derp` → `security-tools`
- `tailscale-stun` → `security-tools`
- `teleport-proxy-ssh` → `security-tools`
- `tfe-replicated-legacy` → `devops`
- `vnc-http` → `core-network`
- `vnc-http-and-listen` → `security-tools`
- `vsan-cmmds` → `virtualization`
- `wac-gateway` → `microsoft-apps`
- `wireguard` → `core-network`
- `zookeeper-secure-client` → `messaging`

## Non-obvious module assignments

Assignments use the source-family routing table and explicit overrides in `bin/build_catalog.py`.

- `activemq-artemis` → `messaging`: assigned by product/service family rule
- `activemq-artemis-console` → `messaging`: assigned by product/service family rule
- `activemq-openwire` → `messaging`: assigned by product/service family rule
- `activemq-other-protocols` → `messaging`: assigned by product/service family rule
- `activemq-web-console` → `messaging`: assigned by product/service family rule
- `ad-adws` → `windows-ad`: assigned by product/service family rule
- `ad-dfsn` → `windows-ad`: assigned by product/service family rule
- `ad-dns` → `windows-ad`: assigned by product/service family rule
- `ad-gc` → `windows-ad`: assigned by product/service family rule
- `ad-gpupdate-remote` → `windows-ad`: assigned by product/service family rule
- `ad-ipsec-natt` → `windows-ad`: assigned by product/service family rule
- `ad-kerberos` → `windows-ad`: assigned by product/service family rule
- `ad-kpasswd` → `windows-ad`: assigned by product/service family rule
- `ad-ldap` → `windows-ad`: assigned by product/service family rule
- `ad-ldaps` → `windows-ad`: assigned by product/service family rule
- `ad-lsa-sam-rpc` → `windows-ad`: assigned by product/service family rule
- `ad-netbios` → `windows-ad`: assigned by product/service family rule
- `ad-netlogon-rpc` → `windows-ad`: assigned by product/service family rule
- `ad-rpc-ntds-replication` → `windows-ad`: assigned by product/service family rule
- `ad-smb` → `windows-ad`: assigned by product/service family rule
- `ad-w32time` → `windows-ad`: assigned by product/service family rule
- `alertmanager-cluster` → `monitoring`: assigned by product/service family rule
- `alertmanager-web` → `monitoring`: assigned by product/service family rule
- `ammyy-admin` → `remote-access`: assigned by product/service family rule
- `anydesk-direct` → `remote-access`: assigned by product/service family rule
- `anydesk-discovery` → `remote-access`: assigned by product/service family rule
- `anydesk-relay` → `remote-access`: assigned by product/service family rule
- `arcsight-connector-mgmt` → `logging-siem`: assigned by product/service family rule
- `arcsight-esm-manager` → `logging-siem`: assigned by product/service family rule
- `arcsight-logger-receivers` → `logging-siem`: assigned by product/service family rule
- `arcsight-logger-smartmessage` → `logging-siem`: assigned by product/service family rule
- `arcsight-smartconnector-syslog` → `logging-siem`: assigned by product/service family rule
- `atera-agent` → `remote-access`: assigned by product/service family rule
- `avd-rdp-shortpath-managed` → `vdi`: assigned by product/service family rule
- `avd-session-host-outbound` → `vdi`: assigned by product/service family rule
- `avd-stun-direct` → `vdi`: assigned by product/service family rule
- `avd-stun-turn` → `vdi`: assigned by product/service family rule
- `beyondtrust-remote-support` → `remote-access`: assigned by product/service family rule
- `blackbox-exporter` → `monitoring`: assigned by product/service family rule
- `calico-bgp` → `containers-mesh`: assigned by product/service family rule
- `calico-ipip` → `containers-mesh`: assigned by product/service family rule
- `calico-typha` → `containers-mesh`: assigned by product/service family rule
- `calico-vxlan` → `containers-mesh`: assigned by product/service family rule
- `calico-wireguard` → `containers-mesh`: assigned by product/service family rule
- `cassandra-cql` → `bigdata`: assigned by product/service family rule
- `cassandra-internode` → `bigdata`: assigned by product/service family rule
- `cassandra-internode-ssl-legacy` → `bigdata`: assigned by product/service family rule
- `cassandra-jmx` → `bigdata`: assigned by product/service family rule
- `cassandra-thrift-legacy` → `bigdata`: assigned by product/service family rule
- `checkmk-agent` → `monitoring`: assigned by product/service family rule
- `chrome-remote-desktop` → `remote-access`: assigned by product/service family rule
- `cilium-geneve` → `containers-mesh`: assigned by product/service family rule
- `cilium-health` → `containers-mesh`: assigned by product/service family rule
- `cilium-hubble-relay` → `containers-mesh`: assigned by product/service family rule
- `cilium-hubble-server` → `containers-mesh`: assigned by product/service family rule
- `cilium-metrics` → `containers-mesh`: assigned by product/service family rule
- `cilium-mutual-auth` → `containers-mesh`: assigned by product/service family rule
- `cilium-vxlan` → `containers-mesh`: assigned by product/service family rule
- `cilium-wireguard` → `containers-mesh`: assigned by product/service family rule
- `cisco-secure-client` → `vpn`: assigned by product/service family rule
- `citrix-cgp` → `vdi`: assigned by product/service family rule
- `citrix-edt` → `vdi`: assigned by product/service family rule
- `citrix-gateway` → `vdi`: assigned by product/service family rule
- `citrix-hdx-audio-udp` → `vdi`: assigned by product/service family rule
- `citrix-ica` → `vdi`: assigned by product/service family rule
- `citrix-rendezvous` → `vdi`: assigned by product/service family rule
- `citrix-sta` → `vdi`: assigned by product/service family rule
- `citrix-storefront-client` → `vdi`: assigned by product/service family rule
- `citrix-storefront-xml` → `vdi`: assigned by product/service family rule
- `citrix-vda-registration` → `vdi`: assigned by product/service family rule
- `citrix-vda-ssl` → `vdi`: assigned by product/service family rule
- `clickhouse-compat` → `bigdata`: assigned by product/service family rule
- `clickhouse-http` → `bigdata`: assigned by product/service family rule
- `clickhouse-interserver` → `bigdata`: assigned by product/service family rule
- `clickhouse-keeper` → `bigdata`: assigned by product/service family rule
- `clickhouse-metrics` → `bigdata`: assigned by product/service family rule
- `clickhouse-native` → `bigdata`: assigned by product/service family rule
- `cluster-heartbeat` → `windows-ad`: assigned by product/service family rule
- `cluster-mgmt` → `windows-ad`: assigned by product/service family rule
- `cockroachdb-console` → `messaging`: assigned by product/service family rule
- `cockroachdb-sql-rpc` → `messaging`: assigned by product/service family rule
- `cohesity-agent` → `backup`: assigned by product/service family rule
- `collectd-exporter` → `monitoring`: assigned by product/service family rule
- `collectd-network` → `monitoring`: assigned by product/service family rule
- `commvault-command-center` → `backup`: assigned by product/service family rule
- `commvault-commcell-console` → `backup`: assigned by product/service family rule
- `commvault-cvd` → `backup`: assigned by product/service family rule
- `commvault-tunnel` → `backup`: assigned by product/service family rule
- `confluent-rest-ksqldb` → `messaging`: assigned by product/service family rule
- `confluent-schema-registry` → `messaging`: assigned by product/service family rule
- `connectwise-automate-agent` → `remote-access`: assigned by product/service family rule
- `consul-dns` → `containers-mesh`: assigned by product/service family rule
- `consul-exporter` → `containers-mesh`: assigned by product/service family rule
- `consul-grpc` → `containers-mesh`: assigned by product/service family rule
- `consul-http` → `containers-mesh`: assigned by product/service family rule
- `consul-https` → `containers-mesh`: assigned by product/service family rule
- `consul-serf-lan` → `containers-mesh`: assigned by product/service family rule
- `consul-serf-wan` → `containers-mesh`: assigned by product/service family rule
- `consul-server-rpc` → `containers-mesh`: assigned by product/service family rule
- `consul-sidecar-range` → `containers-mesh`: assigned by product/service family rule
- `container-registry` → `containers-mesh`: assigned by product/service family rule
- `coredns-dns` → `kubernetes`: assigned by product/service family rule
- `coredns-metrics` → `kubernetes`: assigned by product/service family rule
- `couchbase-client-data` → `bigdata`: assigned by product/service family rule
- `couchbase-client-http` → `bigdata`: assigned by product/service family rule
- `couchbase-metrics` → `bigdata`: assigned by product/service family rule
- `couchbase-node-to-node` → `bigdata`: assigned by product/service family rule
- `couchbase-xdcr` → `bigdata`: assigned by product/service family rule
- `couchdb-epmd` → `messaging`: assigned by product/service family rule
- `couchdb-erlang-dist` → `messaging`: assigned by product/service family rule
- `couchdb-http` → `messaging`: assigned by product/service family rule
- `datadog-apm` → `monitoring`: assigned by product/service family rule
- `datadog-dogstatsd` → `monitoring`: assigned by product/service family rule
- `db2-instance` → `messaging`: assigned by product/service family rule
- `db2-ssl` → `messaging`: assigned by product/service family rule
- `dfsr-legacy-5722` → `windows-ad`: assigned by product/service family rule
- `dfsr-rpc` → `windows-ad`: assigned by product/service family rule
- `dhcp-failover` → `windows-ad`: assigned by product/service family rule
- `dhcp-madcap` → `windows-ad`: assigned by product/service family rule
- `dhcp-mgmt-rpc` → `windows-ad`: assigned by product/service family rule
- `dhcp-server` → `windows-ad`: assigned by product/service family rule
- `dns-over-https` → `windows-ad`: assigned by product/service family rule
- `dns-over-quic` → `windows-ad`: assigned by product/service family rule
- `dns-over-tls` → `windows-ad`: assigned by product/service family rule
- `dns-socket-pool` → `windows-ad`: assigned by product/service family rule
- `docker-daemon-plain` → `containers-mesh`: assigned by product/service family rule
- `docker-daemon-tls` → `containers-mesh`: assigned by product/service family rule
- `docker-swarm-gossip` → `containers-mesh`: assigned by product/service family rule
- `docker-swarm-manager` → `containers-mesh`: assigned by product/service family rule
- `docker-swarm-overlay` → `containers-mesh`: assigned by product/service family rule
- `duo-authproxy-radius` → `identity`: assigned by product/service family rule
- `elastic-elasticsearch-http` → `logging-siem`: assigned by product/service family rule
- `elastic-elasticsearch-transport` → `logging-siem`: assigned by product/service family rule
- `elastic-fleet-server` → `logging-siem`: assigned by product/service family rule
- `elastic-kibana` → `logging-siem`: assigned by product/service family rule
- `elastic-logstash-api` → `logging-siem`: assigned by product/service family rule
- `elasticsearch-exporter` → `logging-siem`: assigned by product/service family rule
- `elasticsearch-http` → `bigdata`: assigned by product/service family rule
- `elasticsearch-remote-cluster` → `bigdata`: assigned by product/service family rule
- `elasticsearch-transport` → `bigdata`: assigned by product/service family rule
- `esxi-cim` → `virtualization`: assigned by product/service family rule
- `esxi-dvs` → `virtualization`: assigned by product/service family rule
- `esxi-ft` → `virtualization`: assigned by product/service family rule
- `esxi-ha` → `virtualization`: assigned by product/service family rule
- `esxi-host-client` → `virtualization`: assigned by product/service family rule
- `esxi-to-vcenter-heartbeat` → `virtualization`: assigned by product/service family rule
- `esxi-vmotion` → `virtualization`: assigned by product/service family rule
- `etcd-client` → `messaging`: assigned by product/service family rule
- `etcd-peer` → `messaging`: assigned by product/service family rule
- `firebird` → `messaging`: assigned by product/service family rule
- `flannel-udp` → `monitoring`: assigned by product/service family rule
- `flannel-vxlan` → `monitoring`: assigned by product/service family rule
- `flannel-wireguard` → `monitoring`: assigned by product/service family rule
- `fluentd-forward` → `monitoring`: assigned by product/service family rule
- `fortigate-ssl-vpn` → `vpn`: assigned by product/service family rule
- `frs-rpc` → `windows-ad`: assigned by product/service family rule
- `galera-ist` → `messaging`: assigned by product/service family rule
- `galera-replication` → `messaging`: assigned by product/service family rule
- `galera-sst` → `messaging`: assigned by product/service family rule
- `globalprotect-ipsec` → `vpn`: assigned by product/service family rule
- `globalprotect-portal-gateway` → `vpn`: assigned by product/service family rule
- `grafana-web` → `monitoring`: assigned by product/service family rule
- `graylog-datanode` → `logging-siem`: assigned by product/service family rule
- `graylog-forwarder` → `logging-siem`: assigned by product/service family rule
- `graylog-gelf` → `logging-siem`: assigned by product/service family rule
- `graylog-raw` → `logging-siem`: assigned by product/service family rule
- `graylog-syslog` → `logging-siem`: assigned by product/service family rule
- `graylog-web-api` → `logging-siem`: assigned by product/service family rule
- `hana-additional-tenants` → `sap`: assigned by product/service family rule
- `hana-first-tenant-sql` → `sap`: assigned by product/service family rule
- `hana-system-replication` → `sap`: assigned by product/service family rule
- `hana-systemdb-sql` → `sap`: assigned by product/service family rule
- `hana-systemdb-sql-restricted` → `sap`: assigned by product/service family rule
- `haproxy-exporter` → `monitoring`: assigned by product/service family rule
- `harbor-http` → `monitoring`: assigned by product/service family rule
- `harbor-https` → `monitoring`: assigned by product/service family rule
- `harbor-notary` → `monitoring`: assigned by product/service family rule
- `hazelcast-member` → `messaging`: assigned by product/service family rule
- `hazelcast-multicast` → `messaging`: assigned by product/service family rule
- `hbase-master` → `bigdata`: assigned by product/service family rule
- `hbase-master-ui` → `bigdata`: assigned by product/service family rule
- `hbase-regionserver` → `bigdata`: assigned by product/service family rule
- `hbase-regionserver-ui` → `bigdata`: assigned by product/service family rule
- `hbase-rest-thrift` → `bigdata`: assigned by product/service family rule
- `hbase-rest-thrift-ui` → `bigdata`: assigned by product/service family rule
- `hdfs-datanode-data` → `bigdata`: assigned by product/service family rule
- `hdfs-datanode-http` → `bigdata`: assigned by product/service family rule
- `hdfs-datanode-ipc` → `bigdata`: assigned by product/service family rule
- `hdfs-journalnode` → `bigdata`: assigned by product/service family rule
- `hdfs-namenode-http` → `bigdata`: assigned by product/service family rule
- `hdfs-namenode-rpc` → `bigdata`: assigned by product/service family rule
- `hdfs-namenode-rpc-9000` → `bigdata`: assigned by product/service family rule
- `hdfs-secondary-namenode` → `bigdata`: assigned by product/service family rule
- `hive-metastore` → `bigdata`: assigned by product/service family rule
- `hive-server2` → `bigdata`: assigned by product/service family rule
- `hive-server2-webui` → `bigdata`: assigned by product/service family rule
- `horizon-blast-agent` → `vdi`: assigned by product/service family rule
- `horizon-blast-gateway` → `vdi`: assigned by product/service family rule
- `horizon-connection-server` → `vdi`: assigned by product/service family rule
- `horizon-mmr-cdr` → `vdi`: assigned by product/service family rule
- `horizon-pcoip` → `vdi`: assigned by product/service family rule
- `horizon-usb-redirection` → `vdi`: assigned by product/service family rule
- `hyperv-live-migration` → `virtualization`: assigned by product/service family rule
- `hyperv-live-migration-smb` → `virtualization`: assigned by product/service family rule
- `hyperv-replica` → `virtualization`: assigned by product/service family rule
- `ibm-mq-listener` → `messaging`: assigned by product/service family rule
- `ignite-communication` → `messaging`: assigned by product/service family rule
- `ignite-discovery` → `messaging`: assigned by product/service family rule
- `ignite-rest-jmx` → `messaging`: assigned by product/service family rule
- `ignite-thin-client` → `messaging`: assigned by product/service family rule
- `illumio-nen-flow-collection` → `illumio`: assigned by product/service family rule
- `illumio-pce-eventservice` → `illumio`: assigned by product/service family rule
- `illumio-pce-intra-consul-nginx` → `containers-mesh`: assigned by product/service family rule
- `illumio-pce-intra-datacollector` → `illumio`: assigned by product/service family rule
- `illumio-pce-intra-dataservices` → `illumio`: assigned by product/service family rule
- `illumio-pce-intra-memcached` → `illumio`: assigned by product/service family rule
- `illumio-pce-intra-monitoring` → `illumio`: assigned by product/service family rule
- `illumio-pce-mgmt-separate` → `illumio`: assigned by product/service family rule
- `illumio-saas-ven` → `illumio`: assigned by product/service family rule
- `illumio-supercluster-consul` → `containers-mesh`: assigned by product/service family rule
- `illumio-supercluster-db` → `illumio`: assigned by product/service family rule
- `influxdb-enterprise-meta` → `messaging`: assigned by product/service family rule
- `influxdb-http` → `messaging`: assigned by product/service family rule
- `influxdb-rpc` → `messaging`: assigned by product/service family rule
- `informix` → `messaging`: assigned by product/service family rule
- `ipsec-ah` → `vpn`: assigned by product/service family rule
- `ipsec-esp` → `vpn`: assigned by product/service family rule
- `ipsec-ike` → `vpn`: assigned by product/service family rule
- `ipsec-nat-t` → `vpn`: assigned by product/service family rule
- `istio-sidecar-local` → `containers-mesh`: assigned by product/service family rule
- `istio-sidecar-telemetry` → `containers-mesh`: assigned by product/service family rule
- `istio-sidecar-traffic` → `containers-mesh`: assigned by product/service family rule
- `istiod-monitoring` → `containers-mesh`: assigned by product/service family rule
- `istiod-webhook` → `containers-mesh`: assigned by product/service family rule
- `istiod-xds` → `containers-mesh`: assigned by product/service family rule
- `jaeger-agent-thrift` → `monitoring`: assigned by product/service family rule
- `jaeger-collector` → `monitoring`: assigned by product/service family rule
- `jaeger-query` → `monitoring`: assigned by product/service family rule
- `jaeger-sampling` → `monitoring`: assigned by product/service family rule
- `jmx-exporter` → `monitoring`: assigned by product/service family rule
- `k3s-spegel` → `kubernetes`: assigned by product/service family rule
- `k3s-supervisor` → `kubernetes`: assigned by product/service family rule
- `k8s-cloud-controller-manager` → `kubernetes`: assigned by product/service family rule
- `k8s-etcd` → `kubernetes`: assigned by product/service family rule
- `k8s-kube-controller-manager` → `kubernetes`: assigned by product/service family rule
- `k8s-kube-proxy-health` → `kubernetes`: assigned by product/service family rule
- `k8s-kube-scheduler` → `kubernetes`: assigned by product/service family rule
- `k8s-kubelet` → `kubernetes`: assigned by product/service family rule
- `k8s-kubelet-readonly` → `kubernetes`: assigned by product/service family rule
- `k8s-nodeport` → `kubernetes`: assigned by product/service family rule
- `kafka-broker` → `messaging`: assigned by product/service family rule
- `kafka-broker-tls` → `messaging`: assigned by product/service family rule
- `kafka-connect-rest` → `messaging`: assigned by product/service family rule
- `kafka-exporter` → `monitoring`: assigned by product/service family rule
- `kafka-kraft-controller` → `messaging`: assigned by product/service family rule
- `keycloak-http` → `identity`: assigned by product/service family rule
- `keycloak-https` → `identity`: assigned by product/service family rule
- `keycloak-management` → `identity`: assigned by product/service family rule
- `l2tp` → `vpn`: assigned by product/service family rule
- `libvirt-tcp` → `monitoring`: assigned by product/service family rule
- `libvirt-tls` → `monitoring`: assigned by product/service family rule
- `loki-grpc` → `monitoring`: assigned by product/service family rule
- `loki-http` → `monitoring`: assigned by product/service family rule
- `mapreduce-jobhistory-ui` → `bigdata`: assigned by product/service family rule
- `memcached-tcp` → `messaging`: assigned by product/service family rule
- `memcached-udp` → `messaging`: assigned by product/service family rule
- `mongodb-exporter` → `monitoring`: assigned by product/service family rule
- `mqtt` → `messaging`: assigned by product/service family rule
- `ms-rpc-dynamic-high` → `windows-ad`: assigned by product/service family rule
- `ms-rpc-dynamic-legacy` → `windows-ad`: assigned by product/service family rule
- `ms-rpc-epm` → `windows-ad`: assigned by product/service family rule
- `mssql-browser` → `database-core`: assigned by product/service family rule
- `mssql-ssas` → `database-core`: assigned by product/service family rule
- `mssql-ssas-browser` → `database-core`: assigned by product/service family rule
- `mysql-x-protocol` → `database-core`: assigned by product/service family rule
- `mysqld-exporter` → `monitoring`: assigned by product/service family rule
- `nable-ncentral-agent` → `remote-access`: assigned by product/service family rule
- `nagios-ncpa` → `monitoring`: assigned by product/service family rule
- `nagios-nrpe` → `monitoring`: assigned by product/service family rule
- `nagios-nsca` → `monitoring`: assigned by product/service family rule
- `nats-client` → `messaging`: assigned by product/service family rule
- `nats-cluster` → `messaging`: assigned by product/service family rule
- `nats-leafnode` → `messaging`: assigned by product/service family rule
- `nats-monitoring` → `messaging`: assigned by product/service family rule
- `neo4j-backup` → `messaging`: assigned by product/service family rule
- `neo4j-bolt` → `messaging`: assigned by product/service family rule
- `neo4j-cluster` → `messaging`: assigned by product/service family rule
- `neo4j-http` → `messaging`: assigned by product/service family rule
- `neo4j-https` → `messaging`: assigned by product/service family rule
- `neo4j-metrics` → `messaging`: assigned by product/service family rule
- `netbackup-legacy` → `backup`: assigned by product/service family rule
- `netbackup-msdp` → `backup`: assigned by product/service family rule
- `netbackup-pbx` → `backup`: assigned by product/service family rule
- `netbackup-vnetd` → `backup`: assigned by product/service family rule
- `netbackup-web` → `backup`: assigned by product/service family rule
- `nginx-exporter` → `monitoring`: assigned by product/service family rule
- `ninjaone-agent` → `remote-access`: assigned by product/service family rule
- `ninjaone-remote` → `remote-access`: assigned by product/service family rule
- `nomad-http` → `monitoring`: assigned by product/service family rule
- `nomad-rpc` → `monitoring`: assigned by product/service family rule
- `nomad-serf` → `monitoring`: assigned by product/service family rule
- `nsclient-checknt` → `monitoring`: assigned by product/service family rule
- `nsclient-web` → `monitoring`: assigned by product/service family rule
- `nutanix-cerebro` → `virtualization`: assigned by product/service family rule
- `nutanix-dr-grpc` → `virtualization`: assigned by product/service family rule
- `nutanix-prism` → `virtualization`: assigned by product/service family rule
- `nutanix-stargate` → `virtualization`: assigned by product/service family rule
- `okta-ad-agent` → `identity`: assigned by product/service family rule
- `opensearch-dashboards` → `bigdata`: assigned by product/service family rule
- `opensearch-http` → `bigdata`: assigned by product/service family rule
- `opensearch-transport` → `bigdata`: assigned by product/service family rule
- `openshift-host-services` → `kubernetes`: assigned by product/service family rule
- `openshift-ingress-metrics` → `kubernetes`: assigned by product/service family rule
- `openshift-ipsec` → `kubernetes`: assigned by product/service family rule
- `openshift-mcs` → `kubernetes`: assigned by product/service family rule
- `openshift-ovn-geneve` → `kubernetes`: assigned by product/service family rule
- `openvpn` → `vpn`: assigned by product/service family rule
- `oracle-db-listener` → `database-core`: assigned by product/service family rule
- `oracle-db-listener-tcps` → `database-core`: assigned by product/service family rule
- `otlp-grpc` → `monitoring`: assigned by product/service family rule
- `otlp-http` → `monitoring`: assigned by product/service family rule
- `patroni-rest` → `messaging`: assigned by product/service family rule
- `pgbouncer` → `messaging`: assigned by product/service family rule
- `pingaccess-engine` → `identity`: assigned by product/service family rule
- `pingfederate-admin` → `identity`: assigned by product/service family rule
- `pingfederate-cluster` → `identity`: assigned by product/service family rule
- `pingfederate-runtime` → `identity`: assigned by product/service family rule
- `postgres-exporter` → `monitoring`: assigned by product/service family rule
- `process-exporter` → `monitoring`: assigned by product/service family rule
- `prometheus-pushgateway` → `monitoring`: assigned by product/service family rule
- `prometheus-server` → `monitoring`: assigned by product/service family rule
- `proxmox-corosync` → `virtualization`: assigned by product/service family rule
- `proxmox-migration` → `virtualization`: assigned by product/service family rule
- `proxmox-rpcbind` → `virtualization`: assigned by product/service family rule
- `proxmox-spice` → `virtualization`: assigned by product/service family rule
- `proxmox-ssh` → `virtualization`: assigned by product/service family rule
- `proxmox-vnc` → `virtualization`: assigned by product/service family rule
- `proxmox-web` → `virtualization`: assigned by product/service family rule
- `prtg-cluster` → `monitoring`: assigned by product/service family rule
- `prtg-probe` → `monitoring`: assigned by product/service family rule
- `prtg-web` → `monitoring`: assigned by product/service family rule
- `pulsar-binary` → `messaging`: assigned by product/service family rule
- `pulsar-bookkeeper` → `messaging`: assigned by product/service family rule
- `pulsar-http` → `messaging`: assigned by product/service family rule
- `qradar-app-registry` → `monitoring`: assigned by product/service family rule
- `qradar-console-https` → `monitoring`: assigned by product/service family rule
- `qradar-imq` → `monitoring`: assigned by product/service family rule
- `qradar-inter-component` → `monitoring`: assigned by product/service family rule
- `qradar-syslog` → `logging-siem`: assigned by product/service family rule
- `rabbitmq-amqp` → `messaging`: assigned by product/service family rule
- `rabbitmq-cli` → `messaging`: assigned by product/service family rule
- `rabbitmq-dist` → `messaging`: assigned by product/service family rule
- `rabbitmq-epmd` → `messaging`: assigned by product/service family rule
- `rabbitmq-exporter` → `monitoring`: assigned by product/service family rule
- `rabbitmq-management` → `messaging`: assigned by product/service family rule
- `rabbitmq-mqtt` → `messaging`: assigned by product/service family rule
- `rabbitmq-prometheus` → `messaging`: assigned by product/service family rule
- `rabbitmq-stomp` → `messaging`: assigned by product/service family rule
- `rabbitmq-stream` → `messaging`: assigned by product/service family rule
- `rabbitmq-stream-replication` → `messaging`: assigned by product/service family rule
- `rabbitmq-websockets` → `messaging`: assigned by product/service family rule
- `rds-rdp` → `windows-ad`: assigned by product/service family rule
- `redis-exporter` → `monitoring`: assigned by product/service family rule
- `rke2-canal-health` → `kubernetes`: assigned by product/service family rule
- `rke2-supervisor` → `kubernetes`: assigned by product/service family rule
- `rubrik-rbs` → `backup`: assigned by product/service family rule
- `salt-master` → `monitoring`: assigned by product/service family rule
- `sap-as-java-http` → `sap`: assigned by product/service family rule
- `sap-ase` → `sap`: assigned by product/service family rule
- `sap-ase-backup` → `sap`: assigned by product/service family rule
- `sap-db2-communication` → `sap`: assigned by product/service family rule
- `sap-dispatcher` → `sap`: assigned by product/service family rule
- `sap-enqueue` → `sap`: assigned by product/service family rule
- `sap-gateway` → `sap`: assigned by product/service family rule
- `sap-gateway-secure` → `sap`: assigned by product/service family rule
- `sap-host-agent` → `sap`: assigned by product/service family rule
- `sap-icm-http` → `sap`: assigned by product/service family rule
- `sap-icm-https` → `sap`: assigned by product/service family rule
- `sap-message-server` → `sap`: assigned by product/service family rule
- `sap-message-server-http` → `sap`: assigned by product/service family rule
- `sap-start-service` → `sap`: assigned by product/service family rule
- `saprouter` → `messaging`: assigned by product/service family rule
- `screenconnect-onprem-relay` → `remote-access`: assigned by product/service family rule
- `screenconnect-onprem-web` → `remote-access`: assigned by product/service family rule
- `scylladb-admin` → `bigdata`: assigned by product/service family rule
- `scylladb-client` → `bigdata`: assigned by product/service family rule
- `scylladb-internode` → `bigdata`: assigned by product/service family rule
- `scylladb-metrics` → `bigdata`: assigned by product/service family rule
- `snmp-exporter` → `monitoring`: assigned by product/service family rule
- `solarwinds-agent-active` → `monitoring`: assigned by product/service family rule
- `solarwinds-agent-passive` → `monitoring`: assigned by product/service family rule
- `solr-embedded-zk` → `messaging`: assigned by product/service family rule
- `solr-http` → `messaging`: assigned by product/service family rule
- `spark-app-ui` → `bigdata`: assigned by product/service family rule
- `spark-history-server` → `bigdata`: assigned by product/service family rule
- `spark-rest-submission` → `bigdata`: assigned by product/service family rule
- `spark-shuffle-service` → `bigdata`: assigned by product/service family rule
- `spark-standalone-master` → `bigdata`: assigned by product/service family rule
- `spark-standalone-ui` → `bigdata`: assigned by product/service family rule
- `splashtop-cloud` → `remote-access`: assigned by product/service family rule
- `splashtop-local` → `remote-access`: assigned by product/service family rule
- `splunk-appserver` → `logging-siem`: assigned by product/service family rule
- `splunk-hec` → `logging-siem`: assigned by product/service family rule
- `splunk-idx-replication` → `logging-siem`: assigned by product/service family rule
- `splunk-kvstore` → `logging-siem`: assigned by product/service family rule
- `splunk-mgmt` → `logging-siem`: assigned by product/service family rule
- `splunk-s2s` → `logging-siem`: assigned by product/service family rule
- `splunk-shc-replication` → `logging-siem`: assigned by product/service family rule
- `splunk-web` → `logging-siem`: assigned by product/service family rule
- `statsd` → `monitoring`: assigned by product/service family rule
- `statsd-exporter` → `monitoring`: assigned by product/service family rule
- `syslogng-network` → `logging-siem`: assigned by product/service family rule
- `teamviewer` → `remote-access`: assigned by product/service family rule
- `telegraf-prometheus-client` → `monitoring`: assigned by product/service family rule
- `tempo-grpc` → `monitoring`: assigned by product/service family rule
- `tempo-http` → `monitoring`: assigned by product/service family rule
- `teradata` → `messaging`: assigned by product/service family rule
- `thanos-grpc` → `monitoring`: assigned by product/service family rule
- `thanos-http` → `monitoring`: assigned by product/service family rule
- `trino-http` → `bigdata`: assigned by product/service family rule
- `vcenter-https` → `virtualization`: assigned by product/service family rule
- `vcenter-to-esxi-mgmt` → `virtualization`: assigned by product/service family rule
- `vcenter-vami` → `virtualization`: assigned by product/service family rule
- `veeam-agent-linux` → `backup`: assigned by product/service family rule
- `veeam-agent-windows` → `backup`: assigned by product/service family rule
- `veeam-console` → `backup`: assigned by product/service family rule
- `veeam-data-mover` → `backup`: assigned by product/service family rule
- `veeam-guest-interaction` → `backup`: assigned by product/service family rule
- `veeam-installer` → `backup`: assigned by product/service family rule
- `veeam-log-shipping` → `backup`: assigned by product/service family rule
- `veeam-mount-service` → `backup`: assigned by product/service family rule
- `veeam-mount-to-server` → `backup`: assigned by product/service family rule
- `veeam-rest-api` → `backup`: assigned by product/service family rule
- `veeam-vpower-nfs` → `backup`: assigned by product/service family rule
- `veeam-wan-accelerator` → `backup`: assigned by product/service family rule
- `vsan-cmmds` → `virtualization`: assigned by product/service family rule
- `vsan-rdt` → `virtualization`: assigned by product/service family rule
- `vsan-vasa` → `virtualization`: assigned by product/service family rule
- `vsphere-lifecycle-to-esxi` → `virtualization`: assigned by product/service family rule
- `vsphere-lifecycle-to-vcenter` → `virtualization`: assigned by product/service family rule
- `vsphere-replication` → `virtualization`: assigned by product/service family rule
- `weave-control` → `monitoring`: assigned by product/service family rule
- `weave-data` → `monitoring`: assigned by product/service family rule
- `weave-metrics` → `monitoring`: assigned by product/service family rule
- `windows-exporter` → `monitoring`: assigned by product/service family rule
- `winrm` → `windows-ad`: assigned by product/service family rule
- `wireguard` → `vpn`: assigned by product/service family rule
- `yarn-nodemanager-ui` → `bigdata`: assigned by product/service family rule
- `yarn-resourcemanager-ui` → `bigdata`: assigned by product/service family rule
- `yarn-rm-admin` → `bigdata`: assigned by product/service family rule
- `yarn-rm-client` → `bigdata`: assigned by product/service family rule
- `yarn-rm-cluster` → `bigdata`: assigned by product/service family rule
- `yarn-timeline` → `bigdata`: assigned by product/service family rule
- `zabbix-agent` → `monitoring`: assigned by product/service family rule
- `zabbix-java-gateway` → `monitoring`: assigned by product/service family rule
- `zabbix-trapper` → `monitoring`: assigned by product/service family rule
- `zabbix-web-service` → `monitoring`: assigned by product/service family rule
- `zipkin` → `monitoring`: assigned by product/service family rule
- `zookeeper-adminserver` → `messaging`: assigned by product/service family rule
- `zookeeper-client` → `messaging`: assigned by product/service family rule
- `zookeeper-quorum` → `messaging`: assigned by product/service family rule
- `zookeeper-secure-client` → `messaging`: assigned by product/service family rule

## Colliding port names

- None

## R1 port ownership changes

- Partially trimmed objects: 98
- Objects changed to reference after all ports were removed: 65

| Original object | Result | Owner |
|---|---|---|
| `SVC-ACTIVEMQ-ARTEMIS` | trimmed overlapping port rows | see description |
| `SVC-ACTIVEMQ-OTHER-PROTOCOLS` | reference (all port rows removed) | SVC-MQTT, SVC-RABBITMQ-AMQP, SVC-RABBITMQ-STOMP |
| `SVC-AD-DFSN` | trimmed overlapping port rows | see description |
| `SVC-AD-GPUPDATE-REMOTE` | trimmed overlapping port rows | see description |
| `SVC-AD-IPSEC-NATT` | reference (all port rows removed) | SVC-IKE, SVC-IPSEC-NAT-T |
| `SVC-AD-LDAP` | reference (all port rows removed) | SVC-CLDAP, SVC-LDAP |
| `SVC-AD-NETBIOS` | reference (all port rows removed) | SVC-NETBIOS-DGM, SVC-NETBIOS-NS, SVC-NETBIOS-SSN |
| `SVC-ADCS-RPC-ENROLLMENT` | trimmed overlapping port rows | see description |
| `SVC-ADFS` | trimmed overlapping port rows | see description |
| `SVC-ANYDESK-RELAY` | trimmed overlapping port rows | see description |
| `SVC-APPLE-APNS-DEVICE` | trimmed overlapping port rows | see description |
| `SVC-APPLE-APNS-PROVIDER` | trimmed overlapping port rows | see description |
| `SVC-ARCSIGHT-LOGGER-RECEIVERS` | trimmed overlapping port rows | see description |
| `SVC-ARCSIGHT-SMARTCONNECTOR-SYSLOG` | reference (all port rows removed) | SVC-SYSLOG-TCP, SVC-SYSLOG-UDP |
| `SVC-ARGOCD-COMMIT-SERVER` | trimmed overlapping port rows | see description |
| `SVC-ARGOCD-REPO-SERVER` | trimmed overlapping port rows | SVC-TCP-8081-SHARED |
| `SVC-ARGOCD-SERVER` | reference (all port rows removed) | SVC-KAFKA-CONNECT-REST, SVC-TCP-8080-SHARED |
| `SVC-ARTIFACTORY-EXTERNAL` | trimmed overlapping port rows | SVC-TCP-8081-SHARED |
| `SVC-ARTIFACTORY-INTERNAL` | trimmed overlapping port rows | see description |
| `SVC-ATERA-AGENT` | trimmed overlapping port rows | see description |
| `SVC-CALICO-WIREGUARD` | trimmed overlapping port rows | see description |
| `SVC-CHEF-INFRA-SERVER` | reference (all port rows removed) | SVC-HTTP, SVC-HTTPS |
| `SVC-CHROME-REMOTE-DESKTOP` | reference (all port rows removed) | SVC-HTTPS, SVC-STUN-TURN, SVC-UDP-3478-SHARED |
| `SVC-CISCO-ISE-PORTALS` | reference (all port rows removed) | SVC-SEPM-REPORTING, SVC-TCP-8443-SHARED, SVC-TCP-8444-SHARED |
| `SVC-CISCO-ISE-RADIUS` | reference (all port rows removed) | SVC-RADIUS-ACCT, SVC-RADIUS-AUTH |
| `SVC-CISCO-ISE-RADIUS-COA` | trimmed overlapping port rows | see description |
| `SVC-CISCO-SECURE-CLIENT` | reference (all port rows removed) | SVC-HTTP3-QUIC, SVC-HTTPS |
| `SVC-CITRIX-STA` | reference (all port rows removed) | SVC-HTTP, SVC-HTTPS, SVC-TCP-8080-SHARED |
| `SVC-CLICKHOUSE-HTTP` | trimmed overlapping port rows | SVC-TCP-8443-SHARED |
| `SVC-CLICKHOUSE-NATIVE` | trimmed overlapping port rows | SVC-TCP-9000-SHARED |
| `SVC-CLUSTER-MGMT` | trimmed overlapping port rows | see description |
| `SVC-CONFLUENT-REST-KSQLDB` | reference (all port rows removed) | SVC-TCP-8082-SHARED, SVC-TCP-8088-SHARED |
| `SVC-CONFLUENT-SCHEMA-REGISTRY` | reference (all port rows removed) | SVC-TCP-8081-SHARED |
| `SVC-CONNECTWISE-AUTOMATE-AGENT` | trimmed overlapping port rows | see description |
| `SVC-CONSUL-SERF-LAN` | trimmed overlapping port rows | see description |
| `SVC-CONSUL-SERF-WAN` | trimmed overlapping port rows | see description |
| `SVC-COUCHBASE-CLIENT-HTTP` | trimmed overlapping port rows | see description |
| `SVC-COUCHBASE-NODE-TO-NODE` | trimmed overlapping port rows | SVC-TCP-9100-SHARED |
| `SVC-COUCHBASE-XDCR` | trimmed overlapping port rows | see description |
| `SVC-DAMEWARE-CENTRAL` | trimmed overlapping port rows | see description |
| `SVC-DOCKER-SWARM-OVERLAY` | reference (all port rows removed) | SVC-ESP, SVC-VXLAN |
| `SVC-DUO-AUTHPROXY-RADIUS` | reference (all port rows removed) | SVC-RADIUS-AUTH, SVC-RADSEC |
| `SVC-ELASTIC-LOGSTASH-BEATS` | reference (all port rows removed) | SVC-5044-ELASTIC-OR-GRAYLOG-BEATS |
| `SVC-ENTRA-CLOUD-SYNC` | reference (all port rows removed) | SVC-AD-GC, SVC-HTTP, SVC-HTTPS, SVC-LDAP, SVC-TCP-8080-SHARED |
| `SVC-ENTRA-CONNECT-TO-AD` | trimmed overlapping port rows | see description |
| `SVC-ENTRA-CONNECT-TO-CLOUD` | reference (all port rows removed) | SVC-HTTP, SVC-HTTPS, SVC-RABBITMQ-AMQP |
| `SVC-ESET-EPNS-PUSH` | reference (all port rows removed) | SVC-HTTPS, SVC-MQTT |
| `SVC-ESXI-DVS` | reference (all port rows removed) | SVC-UDP-8301-SHARED, SVC-UDP-8302-SHARED |
| `SVC-ESXI-FT` | trimmed overlapping port rows | see description |
| `SVC-EXCHANGE-CLIENT-POP-IMAP-SMTP` | reference (all port rows removed) | SVC-IMAP, SVC-IMAPS, SVC-POP3, SVC-POP3S, SVC-SMTP-SUBMISSION |
| `SVC-EXCHANGE-INTERNAL-TRANSPORT` | trimmed overlapping port rows | see description |
| `SVC-FORESCOUT-SECURECONNECTOR-LINUX` | trimmed overlapping port rows | see description |
| `SVC-FORTIGATE-SSL-VPN` | trimmed overlapping port rows | see description |
| `SVC-FORTINET-FORTIGUARD-QUERIES` | trimmed overlapping port rows | see description |
| `SVC-FRS-RPC` | trimmed overlapping port rows | see description |
| `SVC-GALERA-SST` | reference (all port rows removed) | SVC-TCP-4444-SHARED |
| `SVC-GOOGLE-FCM-DEVICE` | trimmed overlapping port rows | see description |
| `SVC-GOTO-LOGMEIN-PRO-CENTRAL` | trimmed overlapping port rows | see description |
| `SVC-GOTO-RESOLVE` | trimmed overlapping port rows | see description |
| `SVC-GRAYLOG-BEATS` | reference (all port rows removed) | SVC-5044-ELASTIC-OR-GRAYLOG-BEATS |
| `SVC-GRAYLOG-DATANODE` | trimmed overlapping port rows | see description |
| `SVC-GRAYLOG-SYSLOG` | trimmed overlapping port rows | see description |
| `SVC-GRAYLOG-WEB-API` | reference (all port rows removed) | SVC-TCP-9000-SHARED |
| `SVC-H323-RAS` | trimmed overlapping port rows | see description |
| `SVC-HBASE-REST-THRIFT` | reference (all port rows removed) | SVC-PROMETHEUS-SERVER, SVC-TCP-8080-SHARED |
| `SVC-HBASE-REST-THRIFT-UI` | trimmed overlapping port rows | see description |
| `SVC-HDFS-NAMENODE-RPC-9000` | reference (all port rows removed) | SVC-TCP-9000-SHARED |
| `SVC-HORIZON-BLAST-GATEWAY` | trimmed overlapping port rows | SVC-TCP-8443-SHARED |
| `SVC-HYPERV-LIVE-MIGRATION` | reference (all port rows removed) | SVC-CLUSTER-HEARTBEAT, SVC-HYPERV-LIVE-MIGRATION-CLOUD, SVC-SMB |
| `SVC-HYPERV-LIVE-MIGRATION-SMB` | reference (all port rows removed) | SVC-CLUSTER-HEARTBEAT, SVC-SMB |
| `SVC-HYPERV-REPLICA` | trimmed overlapping port rows | see description |
| `SVC-IGNITE-REST-JMX` | trimmed overlapping port rows | see description |
| `SVC-ILLUMIO-CVEN-KUBELINK` | reference (all port rows removed) | SVC-TCP-8080-SHARED, SVC-TCP-8081-SHARED, SVC-TCP-9000-SHARED |
| `SVC-ILLUMIO-KUBELINK-PCE` | reference (all port rows removed) | SVC-HTTPS, SVC-TCP-8443-SHARED |
| `SVC-ILLUMIO-NEN-FLOW-COLLECTION` | trimmed overlapping port rows | see description |
| `SVC-ILLUMIO-SUPERCLUSTER-CONSUL` | reference (all port rows removed) | SVC-CONSUL-SERF-WAN, SVC-CONSUL-SERVER-RPC, SVC-UDP-8302-SHARED |
| `SVC-ILLUMIO-SUPERCLUSTER-DB` | trimmed overlapping port rows | see description |
| `SVC-INFLUXDB-ENTERPRISE-META` | trimmed overlapping port rows | see description |
| `SVC-ISTIOD-WEBHOOK` | trimmed overlapping port rows | see description |
| `SVC-K8S-ETCD` | reference (all port rows removed) | SVC-ETCD-CLIENT, SVC-ETCD-PEER |
| `SVC-KEYCLOAK-HTTPS` | reference (all port rows removed) | SVC-TCP-8443-SHARED |
| `SVC-KEYCLOAK-MANAGEMENT` | reference (all port rows removed) | SVC-TCP-9000-SHARED |
| `SVC-MDI-SENSOR` | reference (all port rows removed) | SVC-DNS, SVC-EXCHANGE-BACKEND-444, SVC-HTTPS, SVC-MS-RPC-EPM, SVC-NETBIOS-NS, SVC-RADIUS-ACCT, SVC-RDP |
| `SVC-MECM-AD` | trimmed overlapping port rows | see description |
| `SVC-MECM-CMG` | trimmed overlapping port rows | see description |
| `SVC-MECM-DP` | trimmed overlapping port rows | see description |
| `SVC-MECM-MP` | trimmed overlapping port rows | see description |
| `SVC-MECM-MULTICAST` | trimmed overlapping port rows | see description |
| `SVC-MECM-PXE` | trimmed overlapping port rows | see description |
| `SVC-MECM-REMOTE-ASSISTANCE` | reference (all port rows removed) | SVC-MS-RPC-EPM, SVC-RDP |
| `SVC-MECM-SITE-SYSTEM-RPC` | trimmed overlapping port rows | see description |
| `SVC-MECM-SQL` | reference (all port rows removed) | SVC-MSSQL, SVC-SQL-BROWSER, SVC-SQL-SERVICE-BROKER |
| `SVC-MECM-SUP` | reference (all port rows removed) | SVC-HTTP, SVC-HTTPS, SVC-WSUS-CLIENT |
| `SVC-MESHCENTRAL-SERVER` | trimmed overlapping port rows | see description |
| `SVC-MS-RD-GATEWAY` | trimmed overlapping port rows | see description |
| `SVC-MS-TEAMS-MEDIA-RELAY` | trimmed overlapping port rows | see description |
| `SVC-MS-TEAMS-QOS-CLIENT-PORTS` | trimmed overlapping port rows | see description |
| `SVC-MSSQL-SSAS` | reference (all port rows removed) | SVC-SSAS |
| `SVC-MSSQL-SSAS-BROWSER` | reference (all port rows removed) | SVC-SSAS |
| `SVC-NABLE-NCENTRAL-AGENT` | trimmed overlapping port rows | SVC-TCP-8443-SHARED |
| `SVC-NEO4J-CLUSTER` | trimmed overlapping port rows | see description |
| `SVC-NETBACKUP-WEB` | trimmed overlapping port rows | SVC-TCP-8443-SHARED |
| `SVC-NEXUS-REPOSITORY` | reference (all port rows removed) | SVC-TCP-8081-SHARED |
| `SVC-NINJAONE-REMOTE` | trimmed overlapping port rows | see description |
| `SVC-NSCLIENT-WEB` | reference (all port rows removed) | SVC-TCP-8443-SHARED |
| `SVC-OPENSHIFT-IPSEC` | reference (all port rows removed) | SVC-ESP, SVC-IKE, SVC-IPSEC-NAT-T |
| `SVC-OPENVPN` | reference (all port rows removed) | SVC-OPENVPN-TCP, SVC-OPENVPN-UDP |
| `SVC-PPTP` | trimmed overlapping port rows | SVC-GRE |
| `SVC-PRINTER-RAW-9100` | reference (all port rows removed) | SVC-TCP-9100-SHARED |
| `SVC-PROMETHEUS-NODE-EXPORTER` | reference (all port rows removed) | SVC-TCP-9100-SHARED |
| `SVC-PROXMOX-RPCBIND` | reference (all port rows removed) | SVC-RPCBIND |
| `SVC-PULSAR-HTTP` | trimmed overlapping port rows | SVC-TCP-8443-SHARED |
| `SVC-PUPPET-CONSOLE` | trimmed overlapping port rows | see description |
| `SVC-PUPPETDB` | reference (all port rows removed) | SVC-TCP-8081-SHARED |
| `SVC-QRADAR-SYSLOG` | reference (all port rows removed) | SVC-SYSLOG-TCP, SVC-SYSLOG-TLS, SVC-SYSLOG-UDP |
| `SVC-RD-LICENSING` | trimmed overlapping port rows | see description |
| `SVC-RDP-3389` | reference (all port rows removed) | SVC-RDP |
| `SVC-REALVNC-CONNECT-CLOUD` | trimmed overlapping port rows | see description |
| `SVC-RISK-COBALT-STRIKE-TEAMSERVER-50050` | reference (all port rows removed) | SVC-MS-TEAMS-QOS-CLIENT-PORTS |
| `SVC-RISK-CRYPTOMINER-STRATUM-PORTS` | trimmed overlapping port rows | SVC-TCP-4444-SHARED |
| `SVC-RISK-METASPLOIT-HANDLER-4444` | reference (all port rows removed) | SVC-TCP-4444-SHARED |
| `SVC-RISK-SLIVER-MTLS-8888` | reference (all port rows removed) | SVC-TCP-8888-SHARED |
| `SVC-RISK-SLIVER-WIREGUARD-53-UDP` | reference (all port rows removed) | SVC-DNS |
| `SVC-RISK-TOR-RELAY-ORPORT-DIRPORT` | trimmed overlapping port rows | see description |
| `SVC-SCOM-DB` | trimmed overlapping port rows | see description |
| `SVC-SCOM-MISC` | trimmed overlapping port rows | see description |
| `SVC-SCYLLADB-CLIENT` | trimmed overlapping port rows | see description |
| `SVC-SCYLLADB-INTERNODE` | reference (all port rows removed) | SVC-CASSANDRA-INTERNODE, SVC-CASSANDRA-INTERNODE-SSL-LEGACY |
| `SVC-SCYLLADB-METRICS` | trimmed overlapping port rows | SVC-TCP-9100-SHARED |
| `SVC-SEPM-CLIENT-COMM` | trimmed overlapping port rows | see description |
| `SVC-SEPM-CONSOLE` | trimmed overlapping port rows | SVC-TCP-8443-SHARED |
| `SVC-SEPM-DATABASE` | trimmed overlapping port rows | see description |
| `SVC-SHAREPOINT-SEARCH-INDEX` | trimmed overlapping port rows | see description |
| `SVC-SHAREPOINT-WCF-SQL-SMTP` | trimmed overlapping port rows | see description |
| `SVC-SIMPLEHELP-SERVER` | trimmed overlapping port rows | see description |
| `SVC-SMB-445` | reference (all port rows removed) | SVC-NETBIOS-DGM, SVC-NETBIOS-NS, SVC-NETBIOS-SSN, SVC-SMB |
| `SVC-SOCKS-1080` | trimmed overlapping port rows | see description |
| `SVC-SONARQUBE` | reference (all port rows removed) | SVC-TCP-9000-SHARED |
| `SVC-SOPHOS-CENTRAL-UPDATE-CACHE-RELAY` | trimmed overlapping port rows | see description |
| `SVC-SPARK-STANDALONE-UI` | trimmed overlapping port rows | SVC-TCP-8081-SHARED |
| `SVC-SPLASHTOP-CLOUD` | reference (all port rows removed) | SVC-HTTPS, SVC-UDP-3479-SHARED |
| `SVC-SPLASHTOP-LOCAL` | trimmed overlapping port rows | see description |
| `SVC-SPLUNK-IDX-REPLICATION` | reference (all port rows removed) | SVC-TCP-8080-SHARED, SVC-TCP-9887-SHARED |
| `SVC-SPLUNK-SHC-REPLICATION` | trimmed overlapping port rows | SVC-TCP-8081-SHARED |
| `SVC-STUN-TURN` | trimmed overlapping port rows | see description |
| `SVC-SYSLOGNG-NETWORK` | trimmed overlapping port rows | see description |
| `SVC-TEAMVIEWER` | trimmed overlapping port rows | see description |
| `SVC-TELEPORT-PROXY-WEB` | trimmed overlapping port rows | see description |
| `SVC-TFE-ADMIN` | reference (all port rows removed) | SVC-TCP-8443-SHARED |
| `SVC-TRELLIX-AGENT-WAKEUP` | reference (all port rows removed) | SVC-TCP-8081-SHARED |
| `SVC-TRELLIX-EPO-CONSOLE` | reference (all port rows removed) | SVC-TCP-8443-SHARED |
| `SVC-TREND-APEXONE-SERVER-WEB` | trimmed overlapping port rows | see description |
| `SVC-TRINO-HTTP` | trimmed overlapping port rows | SVC-TCP-8443-SHARED |
| `SVC-VEEAM-REST-API` | reference (all port rows removed) | SVC-HTTPS, SVC-RABBITMQ-EXPORTER |
| `SVC-VEEAM-VPOWER-NFS` | trimmed overlapping port rows | see description |
| `SVC-VNC-HTTP-AND-LISTEN` | reference (all port rows removed) | SVC-ORACLE-EM-EXPRESS, SVC-VNC-HTTP |
| `SVC-VNC-RFB` | trimmed overlapping port rows | see description |
| `SVC-VSPHERE-LIFECYCLE-TO-ESXI` | trimmed overlapping port rows | see description |
| `SVC-WAZUH-AGENT-CONNECTION` | trimmed overlapping port rows | see description |
| `SVC-WEBEX-MEDIA` | trimmed overlapping port rows | see description |
| `SVC-YARN-RESOURCEMANAGER-UI` | trimmed overlapping port rows | see description |
| `SVC-YARN-TIMELINE` | trimmed overlapping port rows | see description |
| `SVC-ZOOM-MEETINGS` | trimmed overlapping port rows | see description |

## Shared-port objects

Names before curation; the workloader path renames, folds or leaves out each one (see Curation below).

| Shared object | Member research IDs |
|---|---|
| `SVC-5044-ELASTIC-OR-GRAYLOG-BEATS` | elastic-logstash-beats, graylog-beats |
| `SVC-TCP-10000-SHARED` | hive-server2, scylladb-admin |
| `SVC-TCP-10005-SHARED` | forescout-secureconnector-macos, veeam-agent-windows |
| `SVC-TCP-13000-SHARED` | forescout-console-em-appliance, ksc-agent-tls |
| `SVC-TCP-2222-SHARED` | eset-protect-agent, forescout-ha-ssh |
| `SVC-TCP-3000-SHARED` | grafana-web, pingaccess-engine |
| `SVC-TCP-3200-SHARED` | sap-dispatcher, tempo-http |
| `SVC-TCP-4369-SHARED` | couchdb-epmd, rabbitmq-epmd |
| `SVC-TCP-4443-SHARED` | harbor-notary, nomachine-web |
| `SVC-TCP-4444-SHARED` | galera-sst, metasploit-handler-4444, cryptominer-stratum-ports |
| `SVC-TCP-5000-SHARED` | container-registry, qradar-app-registry, sap-ase |
| `SVC-TCP-50000-SHARED` | db2-instance, jenkins-agent, sap-as-java-http |
| `SVC-TCP-5001-SHARED` | k3s-spegel, sap-ase-backup |
| `SVC-TCP-5601-SHARED` | elastic-kibana, opensearch-dashboards |
| `SVC-TCP-7443-SHARED` | covenant-ui-7443, mythic-ui-7443 |
| `SVC-TCP-8000-SHARED` | esxi-vmotion, sap-icm-http, splunk-web |
| `SVC-TCP-8080-SHARED` | chisel-server-8080, cockroachdb-console, jenkins-web, keycloak-http, ksc-web-console, pulsar-http, spark-standalone-ui, trino-http, vsan-vasa, zookeeper-adminserver |
| `SVC-TCP-8081-SHARED` | confluent-schema-registry, spark-standalone-ui, splunk-shc-replication, puppetdb, nexus-repository, artifactory-external, argocd-repo-server, trellix-agent-wakeup |
| `SVC-TCP-8082-SHARED` | argocd-controller-metrics, artifactory-external |
| `SVC-TCP-8088-SHARED` | influxdb-rpc, splunk-hec |
| `SVC-TCP-8443-SHARED` | clickhouse-http, pulsar-http, trino-http, nsclient-web, netbackup-web, tfe-admin, keycloak-https, horizon-blast-gateway, nable-ncentral-agent, sepm-console, trellix-epo-console, cisco-ise-portals |
| `SVC-TCP-8444-SHARED` | illumio-pce-eventservice, trellix-epo-client-server-auth |
| `SVC-TCP-8888-SHARED` | fortinet-fortiguard-queries, sliver-mtls-8888 |
| `SVC-TCP-9000-SHARED` | clickhouse-native, hdfs-namenode-rpc-9000, graylog-web-api, sonarqube, keycloak-management |
| `SVC-TCP-9093-SHARED` | alertmanager-web, kafka-kraft-controller |
| `SVC-TCP-9095-SHARED` | loki-grpc, tempo-grpc |
| `SVC-TCP-9100-SHARED` | raw-printing-9100, scylladb-metrics, couchbase-node-to-node, couchdb-erlang-dist, node-exporter |
| `SVC-TCP-9440-SHARED` | clickhouse-native, nutanix-prism |
| `SVC-TCP-9887-SHARED` | splunk-idx-replication, splunk-shc-replication |
| `SVC-UDP-3478-SHARED` | avd-stun-turn, tailscale-stun |
| `SVC-UDP-3479-SHARED` | ms-teams-media-relay, splashtop-cloud, zoom-meetings |
| `SVC-UDP-8301-SHARED` | consul-serf-lan, esxi-dvs |
| `SVC-UDP-8302-SHARED` | consul-serf-wan, esxi-dvs |
| `SVC-UDP-8472-SHARED` | cilium-vxlan, flannel-vxlan |

## Curation (workloader path, research/curation.json)

One meaningful name per flow. Released Segmentation Templates keep the original objects.

- Optional import file `3b-services-optional.csv`: 31 wide-range and 171 niche or product-internal objects, 9 S-GRP-* bundles
- Optional import file `2b-iplists-optional.csv`: 8 IP lists (a second name on most addresses, or never seen in an enterprise network)
- Ports with no object (no product dominates them): TCP 9100, TCP 9000, TCP 9093, TCP 8081, TCP 8082, TCP 8000, TCP 8888, TCP 7443, TCP 5000, TCP 5001, TCP 50000, TCP 4443, TCP 10000, TCP 10005, TCP 13000, UDP 8301, UDP 8302, TCP 4444

### Renamed

| Before | After |
|---|---|
| `SVC-RISK-TOR-RELAY-ORPORT-DIRPORT` | `SVC-TOR-RELAY` |
| `SVC-RISK-TOR-SOCKS-9050-9150` | `SVC-TOR-SOCKS` |
| `SVC-RISK-TELNET-ALT-2323` | `SVC-TELNET-ALT-2323` |
| `SVC-RISK-CRYPTOMINER-STRATUM-PORTS` | `SVC-CRYPTOMINER-STRATUM` |
| `SVC-VAULT-KMIP` | `SVC-KMIP` |
| `SVC-SYSLOGNG-NETWORK` | `SVC-SYSLOG-TCP-601` |
| `SVC-RABBITMQ-STOMP` | `SVC-STOMP` |
| `SVC-SHAREPOINT-WCF-SQL-SMTP` | `SVC-WCF-NET-TCP` |
| `SVC-RTP-AVT-PROFILE` | `SVC-RTP-5004` |
| `SVC-SOCKS-1080` | `SVC-SOCKS-UDP` |
| `SVC-5044-ELASTIC-OR-GRAYLOG-BEATS` | `SVC-BEATS-5044` |
| `SVC-HYPERV-LIVE-MIGRATION-CLOUD` | `SVC-HYPERV-LIVE-MIGRATION` |
| `SVC-PROXMOX-COROSYNC` | `SVC-COROSYNC` |

### Dropped (not shipped on the workloader path)

| Object | Reason |
|---|---|
| `SVC-ANYDESK-DIRECT` | TCP 7070 被 gRPC 範例、RealServer 等大量使用（LAB 的 cartservice 就在 7070），名稱多半是錯的 |
| `SVC-ANYDESK-DISCOVERY` | UDP 50001-50003 與 Teams、MECM PXE 的範圍重疊，又只是區網探索廣播 |
| `SVC-ARCSIGHT-CONNECTOR-MGMT` | TCP 9001 也是 MinIO console、Supervisor、Tor ORPort 的預設，名稱常常錯 |
| `SVC-ATERA-AGENT` | UDP 8883 一般是 MQTT over TLS；Atera 走雲端，內網看不到 |
| `SVC-CASSANDRA-THRIFT-LEGACY` | Cassandra 4.0 已移除 Thrift |
| `SVC-DFSR-LEGACY-5722` | 只有 Windows Server 2008/2008 R2 的 DC 用，均已停止支援 |
| `SVC-DHCP-MADCAP` | MADCAP 幾乎沒有人在用 |
| `SVC-DHCPV4-LEASEQUERY-TCP` | 只有電信 BNG／relay 會用，企業內網不會出現 |
| `SVC-DHCPV6-BULK-LEASEQUERY` | 只有電信 BNG／relay 會用，企業內網不會出現 |
| `SVC-FLANNEL-UDP` | Flannel 的 UDP 後端只用於除錯，正式環境不會出現 |
| `SVC-GRAYLOG-RAW` | TCP/UDP 5555 也是 Android ADB 等的預設，且 raw input 不是 Graylog 預設啟用 |
| `SVC-INFLUXDB-ENTERPRISE-META` | TCP 8091 在企業裡更常是 Couchbase 管理介面，InfluxDB Enterprise 很少見 |
| `SVC-ISCSI-SYSTEM` | TCP 860 幾乎沒有 iSCSI 實作使用，3260 才是 |
| `SVC-ISTIO-SIDECAR-LOCAL` | 這些 port 只在 Pod 內部，VEN 不會看到流量 |
| `SVC-JAEGER-AGENT-THRIFT` | Jaeger agent 已停止維護，改用 OTLP |
| `SVC-MEMCACHED-UDP` | Memcached 1.5.6 起預設關閉 UDP；看到這種流量要當異常處理，不是辨識 |
| `SVC-MONGODB-HTTP-LEGACY` | MongoDB 3.6 起已移除這個 HTTP 介面 |
| `SVC-MONGODB-MONGOCRYPTD` | mongocryptd 只在本機與驅動程式之間，不會出現在網路流量 |
| `SVC-MS-TEAMS-QOS-CLIENT-PORTS` | 這是 Teams 用戶端的「來源」port，當目的 port 看會誤導；50000-50059 又撞 SAP／Db2 |
| `SVC-PINGFEDERATE-ADMIN` | TCP 9999 是許多產品的管理 port，名稱多半是錯的 |
| `SVC-SOPHOS-ENTERPRISE-CONSOLE-LEGACY` | Sophos Enterprise Console 已於 2023 停止支援 |
| `SVC-TERADATA` | TCP 1025 是舊版 Windows 動態 port 的起點，多數流量不是 Teradata |
| `SVC-TFE-REPLICATED-LEGACY` | Terraform Enterprise 舊安裝方式已停用，8800 又是常見的通用 port |
| `SVC-WEAVE-CONTROL` | Weave Net 已於 2024 停止維護 |
| `SVC-WEAVE-DATA` | Weave Net 已於 2024 停止維護 |
| `SVC-WEAVE-METRICS` | Weave Net 已於 2024 停止維護 |

## 標記擁擠度 / Service marker crowding

| Endpoint | Core | All importable |
|---|---:|---:|
| `tcp/443` | 1 | 1 |
| `tcp/80` | 1 | 1 |
| `tcp/22` | 1 | 1 |
| `tcp/53` | 1 | 1 |
| `tcp/445` | 1 | 1 |
| `tcp/135` | 1 | 1 |
| `tcp/3389` | 1 | 3 |
| `tcp/8080` | 1 | 2 |
| `tcp/8443` | 1 | 1 |
| `tcp/50000` | 1 | 1 |
| `tcp/9000` | 0 | 1 |
| `tcp/9100` | 0 | 2 |
| `udp/53` | 1 | 1 |
| `udp/161` | 1 | 1 |
| `udp/514` | 1 | 1 |
| `udp/123` | 1 | 1 |

## workloader CSV (build/workloader/)

| File | Rows |
|---|---:|
| `1-labels.csv` | 2 |
| `2-iplists-initial.csv` | 11 |
| `2-iplists.csv` | 15 |
| `2b-iplists-optional.csv` | 8 |
| `3-services.csv` | 563 |
| `3b-services-optional.csv` | 438 |
| `4-services-meta.csv` | 417 |
| `4b-services-meta-optional.csv` | 211 |
| `5-rulesets.csv` | 2 |
| `6-rules.csv` | 7 |

## Name lengths

- Maximum service name length: 39
- Maximum IP list name length: 31

## Validation

- Build-time validator exit: `0`
- validation passed: services=632 iplists=33 templates=26 rule_sets=2 rules=7
