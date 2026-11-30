#!/usr/bin/env python3
"""Build the deterministic, reviewable OPS service and IP list catalog."""
from __future__ import annotations

import csv
import hashlib
import ipaddress
import json
import re
import subprocess
import sys
import copy
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
PORT_FILES = ("core_network.json", "microsoft.json", "data_messaging.json", "cloudnative_ops.json", "remote_security.json")
PROTO_NUMBERS = {"tcp": 6, "udp": 17, "sctp": 132}
INSTANCE_00_IDS = {
    "sap-dispatcher", "sap-gateway", "sap-gateway-secure", "sap-message-server", "sap-message-server-http",
    "sap-icm-http", "sap-icm-https", "sap-enqueue", "sap-start-service", "sap-as-java-http",
    "hana-systemdb-sql", "hana-systemdb-sql-restricted", "hana-first-tenant-sql", "hana-additional-tenants",
    "hana-system-replication",
}
SAP_INSTANCE_WHOLE_RANGES = {
    "sap-dispatcher", "sap-gateway", "sap-gateway-secure", "sap-message-server", "sap-message-server-http",
    "sap-icm-http", "sap-icm-https", "sap-enqueue",
}

# Explicit routing for items whose destination module is not obvious from their source family.
MODULE_OVERRIDES = {
    "dns": "core-network", "ntp": "core-network", "ssh": "core-network", "rdp": "core-network",
    "ldap": "core-network", "ldaps": "core-network", "snmp": "core-network", "syslog": "core-network",
    "mssql-db-engine": "database-core", "mysql-classic": "database-core", "postgresql": "database-core",
    "mongodb": "database-core", "redis": "database-core", "k8s-apiserver": "kubernetes",
    "node-exporter": "monitoring", "elastic-logstash-beats": "logging-siem", "graylog-beats": "logging-siem",
    "illumio-pce-https": "illumio", "illumio-pce-intra-https": "illumio", "illumio-supercluster-mgmt": "illumio",
    "illumio-kubelink-pce": "illumio", "illumio-cven-kubelink": "illumio",
}

# These deliberately use product-specific names because a generic port name would hide the collision.
NAME_OVERRIDES = {
    "dns": "SVC-DNS", "ssh": "SVC-SSH", "https": "SVC-HTTPS", "ldap": "SVC-LDAP",
    "mssql-db-engine": "SVC-MSSQL", "mssql-browser": "SVC-MSSQL-BROWSER",
    "k8s-apiserver": "SVC-K8S-APISERVER", "kafka-broker": "SVC-KAFKA-BROKER",
    "node-exporter": "SVC-PROMETHEUS-NODE-EXPORTER", "raw-printing-9100": "SVC-PRINTER-RAW-9100",
}
SOURCE_NAME_OVERRIDES = {
    ("remote_security.json", "sip"): "SVC-SIP-REMOTE",
    ("remote_security.json", "ipsec-nat-t"): "SVC-IPSEC-NAT-T-REMOTE",
    ("remote_security.json", "l2tp"): "SVC-L2TP-REMOTE",
    ("remote_security.json", "wireguard"): "SVC-WIREGUARD-REMOTE",
    ("cloudnative_ops.json", "hyperv-replica"): "SVC-HYPERV-REPLICA-CLOUD",
    ("cloudnative_ops.json", "hyperv-live-migration"): "SVC-HYPERV-LIVE-MIGRATION-CLOUD",
}

# Source groups map to default selectable modules. Fine-grained exceptions are in MODULE_OVERRIDES.
FAMILY_MODULE = {
    "core_network.json": "core-network", "microsoft.json": "microsoft-apps",
    "data_messaging.json": "database-ext", "cloudnative_ops.json": "devops",
    "remote_security.json": "security-tools",
}

# v1.1 explicit ownership and curation decisions. The tuple is (IP protocol, port).
# These named base services take precedence over product-specific port objects.
GENERIC_PORT_OWNERS = {
    (6, 22): "ssh", (6, 53): "dns", (17, 53): "dns", (6, 80): "http",
    (6, 88): "kerberos", (17, 88): "kerberos", (6, 111): "rpcbind", (17, 111): "rpcbind",
    (6, 135): "ms-rpc-epm", (6, 139): "netbios-ssn", (17, 137): "netbios-ns",
    (17, 138): "netbios-dgm", (6, 389): "ldap", (17, 389): "cldap",
    (6, 445): "smb", (6, 443): "https", (6, 636): "ldaps", (6, 3389): "rdp",
    (17, 3389): "rdp", (6, 1723): "pptp", (47, None): "gre", (6, 2049): "nfs",
    (17, 2049): "nfs", (6, 23): "telnet", (6, 25): "smtp", (6, 49): "tacacs-plus",
    (6, 110): "pop3", (6, 143): "imap", (6, 179): "bgp", (6, 464): "kpasswd",
    (17, 464): "kpasswd", (6, 465): "smtps-submissions", (6, 587): "smtp-submission",
    (6, 993): "imaps", (6, 995): "pop3s", (6, 1080): "socks", (6, 1194): "openvpn-tcp",
    (17, 1194): "openvpn-udp", (6, 1433): "mssql-db-engine", (17, 1434): "sql-browser",
    (6, 1434): "sql-dac", (6, 1521): "oracle-db-listener", (6, 1720): "h323",
    (17, 1719): "h323", (17, 1718): "h323-gk-discovery", (6, 2382): "ssas",
    (6, 2383): "ssas", (6, 3128): "squid-proxy", (6, 3478): "stun-turn",
    (6, 4022): "sql-service-broker", (6, 5022): "sql-ag-endpoint",
    (6, 5432): "postgresql", (6, 5500): "oracle-em-express", (6, 5900): "vnc",
    (6, 5985): "winrm", (6, 5986): "winrm", (6, 6379): "redis", (6, 6443): "k8s-apiserver",
    (6, 6514): "syslog-tls", (6, 6667): "irc", (17, 443): "http3-quic",
    (17, 161): "snmp", (17, 162): "snmp-trap",
    (17, 123): "ntp", (17, 514): "syslog-udp", (6, 514): "syslog-tcp",
    # v1.2: the protocol's own object owns well-known product ports; bundles never win.
    (6, 3268): "ad-gc", (6, 3269): "ad-gc", (6, 3306): "mysql-classic", (6, 2379): "etcd-client",
    (6, 2181): "zookeeper-client", (6, 1883): "mqtt", (6, 8883): "mqtt", (6, 61616): "activemq-openwire",
    (6, 9092): "kafka-broker", (6, 9200): "elasticsearch-http", (6, 9300): "elasticsearch-transport",
    (6, 5672): "rabbitmq-amqp", (6, 5671): "rabbitmq-amqp", (6, 11211): "memcached-tcp",
    (17, 11211): "memcached-udp", (6, 9090): "prometheus-server", (6, 27017): "mongodb",
    (6, 4317): "otlp-grpc", (17, 67): "dhcpv4", (17, 68): "dhcpv4", (17, 500): "ike",
    (17, 1645): "radius-legacy", (17, 1646): "radius-legacy", (17, 4789): "vxlan", (17, 6081): "geneve",
    (17, 8125): "statsd", (6, 1515): "wazuh-agent-enrollment", (6, 2375): "docker-daemon-plain",
    (6, 2376): "docker-daemon-tls", (6, 5061): "sips", (6, 8161): "activemq-web-console",
    (6, 8834): "tenable-nessus-ui-api", (6, 9389): "ad-adws", (6, 10250): "k8s-kubelet",
    (6, 4567): "galera-replication", (6, 4648): "nomad-serf", (6, 2049): "nfs",
    (17, 1701): "l2tp", (17, 4500): "ipsec-nat-t", (17, 51820): "wireguard", (17, 3343): "cluster-heartbeat",
    (17, 1812): "radius-auth", (17, 1813): "radius-acct",
}
# Ports where the fewest-ports winner is not representative: always a shared object.
FORCE_SHARED = {(6, 8888), (17, 3479)}


def is_risk(record: dict) -> bool:
    """Deny-watchlist objects never name a legitimate port (v1.2)."""
    return record.get("module") == "risk-watchlist" or record.get("name", "").startswith("SVC-RISK-")
# Rows spanning at least this many ports are ranges: kept whole, never owners, never trimmed.
RANGE_SPAN = 64
# LAB: a 255-char description was stored as 254 (last char lost) → keep a margin.
DESC_MAX = 250
RPC_RANGE_OWNERS = {
    (6, 49152, 65535): "ms-rpc-dynamic-high",
    (6, 1025, 5000): "ms-rpc-dynamic-legacy",
}
CURATED_RANGE_RECORDS = {
    "ms-rpc-dynamic-high": {
        "name": "SVC-MS-RPC-DYNAMIC-HIGH", "module": "windows-ad", "ship": "core",
        "service_ports": [{"proto": 6, "port": 49152, "to_port": 65535}],
        "description": "Windows Server 2008+ MS-RPC dynamic server endpoint range. Range required: TCP 49152-65535. [ops-catalog v1]",
        "source_url": "https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/default-dynamic-port-range-tcpip-chang",
    },
}
# Shared objects are indexed by the destination (proto, port); source IDs are listed
# explicitly so additions or membership changes require a visible curation edit.
SHARED_PORT_GROUPS = {
    (6, 9100): {"name":"SVC-TCP-9100-SHARED", "module":"monitoring", "members":("raw-printing-9100", "scylladb-metrics", "couchbase-node-to-node", "couchdb-erlang-dist", "node-exporter")},
    (6, 8081): {"name":"SVC-TCP-8081-SHARED", "module":"devops", "members":("confluent-schema-registry", "spark-standalone-ui", "splunk-shc-replication", "puppetdb", "nexus-repository", "artifactory-external", "argocd-repo-server", "trellix-agent-wakeup")},
    (6, 9000): {"name":"SVC-TCP-9000-SHARED", "module":"monitoring", "members":("clickhouse-native", "hdfs-namenode-rpc-9000", "graylog-web-api", "sonarqube", "keycloak-management")},
    (6, 8443): {"name":"SVC-TCP-8443-SHARED", "module":"bigdata", "members":("clickhouse-http", "pulsar-http", "trino-http", "nsclient-web", "netbackup-web", "tfe-admin", "keycloak-https", "horizon-blast-gateway", "nable-ncentral-agent", "sepm-console", "trellix-epo-console", "cisco-ise-portals")},
    (6, 4444): {"name":"SVC-TCP-4444-SHARED", "module":"database-ext", "members":("galera-sst", "metasploit-handler-4444", "cryptominer-stratum-ports")},
    (6, 5044): {"name":"SVC-5044-ELASTIC-OR-GRAYLOG-BEATS", "module":"logging-siem", "members":("elastic-logstash-beats", "graylog-beats")},
}
SPECIAL_SHIP = {
    "dns-socket-pool": ("do-not-import", "source port / socket pool, not a destination service"),
    "sftp-rfc913": ("reference", "obsolete RFC 913 protocol retained for reference"),
    "ms-rpc-dynamic-legacy": ("module", "Windows Server 2003/XP-era range only; current Windows uses SVC-MS-RPC-DYNAMIC-HIGH"),
}
EXACT_SET_RENAMES = {
    "ad-dns": "SVC-DNS", "ad-kerberos": "SVC-KERBEROS", "ad-kpasswd": "SVC-KPASSWD",
    "ad-ldap": "SVC-LDAP", "ad-ldaps": "SVC-LDAPS", "nfsv4": "SVC-NFS",
    "dns-over-https": "SVC-HTTPS", "sftp-over-ssh": "SVC-SSH",
}
REFERENCE_ALIAS_OVERRIDES = {
    "dns-over-https": "SVC-HTTPS", "sftp-over-ssh": "SVC-SSH",
}
PORT_ALIAS_MERGES = {"nfsv4": "nfs"}
PROCESS_PORT_OWNERS = {
    "ad-kdc-process": ("SVC-KERBEROS", "SVC-KPASSWD"), "ad-ldap-process": ("SVC-LDAP", "SVC-LDAPS", "SVC-AD-GC"),
    "ad-rpc-lsass-process": ("SVC-MS-RPC-DYNAMIC-HIGH",), "dns-server-process": ("SVC-DNS",),
    "ad-w32time-process": ("SVC-NTP",), "dfsr-process": ("SVC-MS-RPC-DYNAMIC-HIGH",),
    "adcs-process": ("SVC-MS-RPC-DYNAMIC-HIGH",), "dhcp-process": ("SVC-DHCPV4", "SVC-DHCP-FAILOVER"),
    "cluster-process": ("SVC-CLUSTER-HEARTBEAT", "SVC-MS-RPC-DYNAMIC-HIGH"), "rds-rdp-process": ("SVC-RDP",),
    "winrm-process": ("SVC-WINRM",), "wmi-fixed-port": (),
    "mecm-remote-control-process": ("SVC-MECM-REMOTE-CONTROL",),
    "mecm-client-agent-process": ("SVC-MECM-MP",), "exchange-transport-process": ("SVC-SMTP", "SVC-SMTP-SUBMISSION", "SVC-EXCHANGE-INTERNAL-TRANSPORT"),
    "sql-engine-process": ("SVC-MSSQL",), "sql-engine-named-dynamic": ("SVC-MSSQL",),
    "sql-browser-process": ("SVC-MSSQL-BROWSER", "SVC-MSSQL-SSAS-BROWSER"),
    "sql-ag-endpoint-process": ("SVC-MSSQL-AG-ENDPOINT",), "ssas-process": ("SVC-MSSQL-SSAS",),
}


def contains_template_marker(value) -> bool:
    if isinstance(value, str):
        return "<" in value or ">" in value
    if isinstance(value, dict):
        return any(contains_template_marker(k) or contains_template_marker(v) for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return any(contains_template_marker(v) for v in value)
    return False


def note_description(record: dict, note: str) -> None:
    tag = " [ops-catalog v1]"
    base = record["description"].removesuffix(tag).rstrip(" .")
    extra = "; " + note
    if len(extra) + len(tag) >= DESC_MAX:
        extra = extra[:DESC_MAX-len(tag)-1]
    base = base[:DESC_MAX-len(extra)-len(tag)].rstrip(" .")
    record["description"] = base + extra + tag


def is_range_row(row: dict) -> bool:
    port = row.get("port")
    return port is not None and row.get("to_port", port) - port + 1 >= RANGE_SPAN


def row_bounds(row: dict) -> tuple[int, int | None, int | None]:
    return (row["proto"], row.get("port"), row.get("to_port"))


def apply_v11(records: list[dict]) -> tuple[list[dict], list[str], list[tuple[str, str]]]:
    """Apply explicit shared-port curation, exact-set de-duplication and R1 ownership."""
    history: list[str] = []
    shared_members: list[tuple[str, str]] = []
    active_modules = {"core-network", "windows-ad", "database-core"}
    for record in records:
        if record["module"] in active_modules and record["ship"] == "module":
            record["ship"] = "core"
        for research_id in record["research_ids"]:
            if research_id in SPECIAL_SHIP:
                record["ship"], reason = SPECIAL_SHIP[research_id]
                note_description(record, reason)

    # Shared-port members are removed from their source objects and represented by the
    # explicitly named shared object. Membership is deliberately not inferred at runtime.
    for (proto, port), spec in sorted(SHARED_PORT_GROUPS.items()):
        member_set = set(spec["members"])
        found: set[str] = set()
        sources: set[str] = set()
        confidences: list[str] = []
        for record in records:
            ids = member_set.intersection(record["research_ids"])
            if not ids or record["kind"] != "port":
                continue
            rows = record["service_ports"]
            matched = [p for p in rows if p.get("proto") == proto and p.get("port") is not None and not is_range_row(p) and p["port"] <= port <= p.get("to_port", p["port"])]
            if not matched:
                continue
            found.update(ids)
            sources.update(record["sources"])
            confidences.append(record["confidence"])
            retained = [p for p in rows if p not in matched]
            for p in matched:
                start, end = p["port"], p.get("to_port", p["port"])
                if start < port:
                    retained.append({"proto": proto, "port": start, "to_port": port - 1})
                if end > port:
                    retained.append({"proto": proto, "port": port + 1, "to_port": end})
            record["service_ports"] = retained
            record.setdefault("_needs", set()).add(spec["name"])
            history.append(f"{record['name']} → trimmed port {proto}/{port}; owner {spec['name']}")
            if not record["service_ports"]:
                record["ship"] = "reference"
                history.append(f"{record['name']} → reference; owner {spec['name']}")
        # A member whose only matching row is a range keeps that range whole (v1.2).
        in_range = {i for record in records for i in member_set.intersection(record["research_ids"])
                    if any(p.get("proto") == proto and is_range_row(p) and p["port"] <= port <= p["to_port"] for p in record.get("service_ports", []))}
        missing = member_set - found - in_range
        for i in sorted(in_range - found):
            history.append(f"{i} → keeps range covering {proto}/{port}; not a member of {spec['name']}")
        if missing:
            raise SystemExit(f"shared-port mapping {proto}/{port} members not found: {sorted(missing)}")
        display = ", ".join(spec["members"])
        shared = {
            "id": spec["name"], "name": spec["name"], "module": spec["module"], "ship": "module",
            "kind": "port", "service_ports": [{"proto": proto, "port": port}],
            "description": f"Shared endpoint used by {display}. [ops-catalog v1]",
            "external_data_reference": spec["name"] + "@v1", "sources": sorted(sources),
            "confidence": "high" if "high" in confidences else "medium", "range_required": False,
            "collides_with": [], "research_ids": sorted(member_set), "_shared": True,
        }
        records.append(shared)
        shared_members.append((spec["name"], display))

    # Explicit protocol aliases and service bundles that duplicate base endpoints.
    for record in records:
        ids = set(record["research_ids"])
        for research_id, target in REFERENCE_ALIAS_OVERRIDES.items():
            if research_id in ids and record["kind"] == "port":
                if research_id == "nfsv4":
                    note_description(record, "NFSv4 is included in " + target)
                else:
                    record["ship"] = "reference"
                    note_description(record, "use " + target)
                    history.append(f"{record['name']} → reference; alias owner {target}")
        if "pptp" in ids:
            for row in list(record["service_ports"]):
                if row.get("proto") == 47 and "port" not in row:
                    record["service_ports"].remove(row)
                    record.setdefault("_needs", set()).add("SVC-GRE")
                    history.append(f"{record['name']} → trimmed IP protocol 47; owner SVC-GRE")

    by_research_id = {research_id: record for record in records for research_id in record["research_ids"]}
    removed_aliases: set[int] = set()
    for alias_id, target_id in PORT_ALIAS_MERGES.items():
        alias = by_research_id.get(alias_id)
        target = by_research_id.get(target_id)
        if alias is None or target is None:
            raise SystemExit(f"port alias mapping has no source/target: {alias_id} → {target_id}")
        note_description(target, "includes " + alias_id.upper() + " on the same base service")
        target["research_ids"] = sorted(set(target["research_ids"] + alias["research_ids"]))
        target["sources"] = sorted(set(target["sources"] + alias["sources"]))
        removed_aliases.add(id(alias))
        history.append(f"{alias['name']} → merged into {target['name']}; explicit port alias")
    if removed_aliases:
        records = [r for r in records if id(r) not in removed_aliases]

    # Merge globally identical port sets. The canonical generic object wins, then the
    # core module, windows-ad, database-core, and finally stable module/name order.
    def exact_signature(record):
        return json.dumps(record.get("service_ports", []), sort_keys=True, separators=(",", ":"))
    by_signature: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        if record["kind"] == "port" and record["service_ports"] and record["ship"] in {"core", "module"}:
            by_signature[exact_signature(record)].append(record)
    discarded: set[int] = set()
    module_rank = {"core-network": 0, "windows-ad": 1, "database-core": 2}
    for signature, group in sorted(by_signature.items()):
        if len(group) < 2:
            continue
        tuple_keys = {(p.get("proto"), p.get("port")) for p in group[0]["service_ports"]}
        generic_ids = {GENERIC_PORT_OWNERS[k] for k in tuple_keys if k in GENERIC_PORT_OWNERS}
        def canonical_key(item):
            ids = set(item["research_ids"])
            exact_target = any(i in ids and item["name"] == name for i, name in EXACT_SET_RENAMES.items())
            direct_owner = item["ship"] in {"core", "module"} and bool(ids.intersection(generic_ids))
            rpc_owner = any(owner_id in ids and any(p.get("proto") == proto and p.get("port") == start and p.get("to_port") == end for p in item["service_ports"])
                            for (proto, start, end), owner_id in RPC_RANGE_OWNERS.items())
            return (0 if item["ship"] in {"core", "module"} else 1,
                    0 if rpc_owner else 1,
                    0 if direct_owner else 1, 0 if exact_target else 1,
                    0 if item.get("_shared") else 1, 1 if is_risk(item) else 0,
                    module_rank.get(item["module"], 9), item["name"])
        group.sort(key=canonical_key)
        head = group[0]
        rows = head["service_ports"]
        if (canonical_key(head)[1:5] == (1, 1, 1, 1) and len(rows) == 1 and rows[0].get("port") is not None
                and "to_port" not in rows[0] and len({i for g in group for i in g["research_ids"]}) > 1):
            # Different products on one identical single port: name the port, not one product (v1.2).
            proto_name = {6: "TCP", 17: "UDP"}.get(rows[0]["proto"], str(rows[0]["proto"]))
            sname = f"SVC-{proto_name}-{rows[0]['port']}-SHARED"
            members = sorted({i for g in group for i in g["research_ids"]})
            history.append(f"{head['name']} → renamed {sname}; identical single port across products")
            head.update(id=sname, name=sname, external_data_reference=sname + "@v1", _shared=True,
                        description="Shared endpoint used by " + ", ".join(members) + ". [ops-catalog v1]")
            if len(head["description"]) > DESC_MAX:
                head["description"] = head["description"][:DESC_MAX - 20].rsplit(",", 1)[0] + ", … [ops-catalog v1]"
            shared_members.append((sname, ", ".join(members)))
        for other in group[1:]:
            target = head["name"]
            head["research_ids"] = sorted(set(head["research_ids"] + other["research_ids"]))
            head["sources"] = sorted(set(head["sources"] + other["sources"]))
            if other["ship"] in {"core", "module"}:
                head["ship"] = "core" if head["module"] in active_modules else head["ship"]
            discarded.add(id(other))
            history.append(f"{other['name']} → merged into {target}; identical port set")
    records = [r for r in records if id(r) not in discarded]

    # R1 (v1.2): ownership is decided per discrete endpoint. Range rows (span >= RANGE_SPAN)
    # neither own nor lose ports. Priority: the protocol's generic object, then a curated
    # shared object, then the object with the fewest discrete ports (single-protocol objects
    # beat bundles). Peers tied on all three become an auto shared object.
    importable = [r for r in records if r["kind"] == "port" and r["ship"] in {"core", "module"}]
    shared_names = {spec["name"] for spec in SHARED_PORT_GROUPS.values()} | {r["name"] for r in records if r.get("_shared")}
    for r in importable:
        if any(is_range_row(p) for p in r["service_ports"]):
            r["range_required"] = True
    def discrete_count(r):
        return sum(p.get("to_port", p["port"]) - p["port"] + 1 for p in r["service_ports"]
                   if p.get("port") is not None and not is_range_row(p))
    def claim_key(r, k):
        ids = set(r["research_ids"])
        return (0 if GENERIC_PORT_OWNERS.get(k) in ids else 1, 0 if r["name"] in shared_names else 1,
                1 if is_risk(r) else 0, discrete_count(r), module_rank.get(r["module"], 9), r["name"])
    claims: dict = defaultdict(dict)
    for r in importable:
        for p in r["service_ports"]:
            if p.get("port") is None:
                claims[(p["proto"], None)][id(r)] = r
            elif not is_range_row(p):
                for q in range(p["port"], p.get("to_port", p["port"]) + 1):
                    claims[(p["proto"], q)][id(r)] = r
    owner: dict = {}
    auto_shared: dict = {}
    for k, recs in sorted(claims.items(), key=lambda x: (x[0][0], -1 if x[0][1] is None else x[0][1])):
        ranked = sorted(recs.values(), key=lambda r: claim_key(r, k))
        head = claim_key(ranked[0], k)
        ties = [r for r in ranked if claim_key(r, k)[:4] == head[:4]]
        if k in FORCE_SHARED and head[0] == 1 and head[1] == 1:
            ties = ranked  # every claimant, watchlist objects included, is listed as a member
        if k[1] is not None and head[0] == 1 and head[1] == 1 and len(ties) > 1:
            proto_name = {6: "TCP", 17: "UDP"}.get(k[0], str(k[0]))
            name = f"SVC-{proto_name}-{k[1]}-SHARED"
            members = sorted({i for r in ties for i in r["research_ids"]})
            auto_shared[k] = {
                "id": name, "name": name, "module": min((r["module"] for r in ties), key=lambda m: (module_rank.get(m, 9), m)),
                "ship": "core" if any(r["ship"] == "core" for r in ties) else "module", "kind": "port",
                "service_ports": [{"proto": k[0], "port": k[1]}],
                "description": "Shared endpoint used by " + ", ".join(members) + ". [ops-catalog v1]",
                "external_data_reference": name + "@v1", "sources": sorted({u for r in ties for u in r["sources"]}),
                "confidence": "high" if any(r["confidence"] == "high" for r in ties) else "medium",
                "range_required": False, "collides_with": [], "research_ids": members,
            }
            shared_members.append((name, ", ".join(members)))
            history.append(f"{name} → auto shared object for tied peers: {', '.join(r['name'] for r in ties)}")
            owner[k] = name
        else:
            owner[k] = ranked[0]["name"]
    for r in importable:
        kept, lost_to = [], set()
        for p in r["service_ports"]:
            if p.get("port") is None:
                if owner[(p["proto"], None)] == r["name"]:
                    kept.append(p)
                else:
                    lost_to.add(owner[(p["proto"], None)])
                continue
            if is_range_row(p):
                kept.append(p)
                continue
            owned = []
            for q in range(p["port"], p.get("to_port", p["port"]) + 1):
                o = owner[(p["proto"], q)]
                if o == r["name"]:
                    owned.append(q)
                else:
                    lost_to.add(o)
            for q in owned:
                last = kept[-1] if kept else None
                if last and last.get("proto") == p["proto"] and last.get("port") is not None and not is_range_row(last) \
                        and last.get("to_port", last["port"]) == q - 1 and last.get("_run"):
                    last["to_port"] = q
                else:
                    kept.append({"proto": p["proto"], "port": q, "_run": True})
        for p in kept:
            p.pop("_run", None)
        if lost_to:
            r["service_ports"] = sorted(kept, key=lambda p: (p["proto"], p.get("port", -1), p.get("to_port", -1)))
            r.setdefault("_needs", set()).update(lost_to)
            history.append(f"{r['name']} → trimmed {len(lost_to)} overlapping owner(s): {', '.join(sorted(lost_to))}")
            if not kept:
                r["ship"] = "reference"
                history.append(f"{r['name']} → reference; owners {', '.join(sorted(lost_to))}")
    range_sig: dict = {}
    for r in sorted(importable, key=lambda r: (0 if r["name"] == "SVC-MS-RPC-DYNAMIC-HIGH" else 1, len(r["research_ids"]) == 0, r["name"])):
        if r["ship"] not in {"core", "module"} or not r["service_ports"] or not all(is_range_row(p) for p in r["service_ports"]):
            continue
        sig = json.dumps(sorted(r["service_ports"], key=lambda p: json.dumps(p, sort_keys=True)), sort_keys=True)
        if sig in range_sig and r.get("_needs"):
            r["ship"] = "reference"
            r["_needs"].add(range_sig[sig])
            history.append(f"{r['name']} → reference; only the range of {range_sig[sig]} remained")
        else:
            range_sig.setdefault(sig, r["name"])
    records.extend(auto_shared.values())
    auto_names = {r["name"] for r in auto_shared.values()}
    final = {r["name"]: r for r in records}
    for r in records:
        needs = sorted(n for n in r.pop("_needs", set()) if n != r["name"])
        if not needs:
            continue
        # "also needs" must point at an importable discrete object; never truncate a name.
        needs = [n for n in needs if final.get(n, {}).get("ship") in {"core", "module"}]
        tag = " [ops-catalog v1]"
        base = r["description"].removesuffix(tag).rstrip(" .")
        shown = list(needs)
        while shown:
            more = len(needs) - len(shown)
            note = "; also needs " + ", ".join(shown) + (f" (+{more} more)" if more else "")
            room = DESC_MAX - len(tag) - len(note)
            if room >= 40:
                r["description"] = base[:room].rstrip(" .") + note + tag
                break
            shown.pop()
        r["also_needs"] = needs
    for record in records:
        if record["kind"] == "proc-win":
            target = PROCESS_PORT_OWNERS.get(record["research_ids"][0])
            if target:
                note_description(record, "process-qualified view of " + ", ".join(target))
    for r in records:
        if r.pop("_shared", None) or r["name"] in shared_names or r["name"] in auto_names:
            # v1.2: shared endpoints form their own module and ship as core, so every
            # "also needs SVC-...-SHARED" pointer resolves whichever module is installed.
            r["module"] = "shared-ports"
            r["ship"] = "core"
    return records, history, shared_members


def read_json(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def slug(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9]+", "-", value.upper()).strip("-")
    return re.sub(r"-+", "-", value)


def service_name(item: dict, source: str) -> str:
    item_id = item["id"]
    if (source, item_id) in SOURCE_NAME_OVERRIDES:
        return SOURCE_NAME_OVERRIDES[(source, item_id)]
    if item_id in NAME_OVERRIDES:
        return NAME_OVERRIDES[item_id] + ("-00" if item_id in INSTANCE_00_IDS else "")
    prefix = "PROC-WIN-" if item.get("kind") == "process" else ("SVC-RISK-" if item.get("use") == "deny-watchlist" else "SVC-")
    tail = slug(item_id)
    if item_id in INSTANCE_00_IDS:
        tail += "-00"
    full = prefix + tail
    if len(full) > 48:
        # Keep names reviewable and deterministic while avoiding collisions after truncation.
        suffix = "-" + hashlib.sha256(item_id.encode("utf-8")).hexdigest()[:4].upper()
        full = prefix + tail[:48 - len(prefix) - len(suffix)].rstrip("-") + suffix
    return full


def module_for(item: dict, source: str) -> str:
    item_id = item["id"]
    if item.get("kind") == "process":
        return "proc-windows"
    if item.get("use") == "deny-watchlist":
        return "risk-watchlist"
    if item_id in MODULE_OVERRIDES:
        return MODULE_OVERRIDES[item_id]
    if item_id.startswith(("ad-", "ms-rpc", "dns-", "dhcp-", "dfsr-", "frs-", "cluster-")) or item_id in {"wmi-fixed-port", "winrm", "rds-rdp"}:
        return "windows-ad"
    if item_id in {"mssql-db-engine", "mysql-classic", "postgresql", "mongodb", "redis"}:
        return "database-core"
    if source == "core_network.json":
        category = item.get("category", "")
        return "core-network" if category != "reference-range" else "core-network"
    if source == "microsoft.json":
        if item_id.startswith(("ad-", "ms-rpc", "dns-", "dhcp-", "dfsr-", "frs-", "cluster-")):
            return "windows-ad"
        return "microsoft-apps"
    if source == "data_messaging.json":
        product = (item.get("product", "") + " " + item.get("id", "")).lower()
        if item_id.startswith(("sap-", "hana-")):
            return "sap"
        if any(w in product for w in ("kafka", "pulsar", "rabbitmq", "activemq", "nats", "mqtt", "solace", "messaging", "mq")):
            return "messaging"
        if any(w in product for w in ("hadoop", "hdfs", "spark", "flink", "hive", "hbase", "clickhouse", "cassandra", "scylla", "couchbase", "elasticsearch", "opensearch", "trino", "presto", "kafka")):
            return "bigdata"
        if any(w in product for w in ("oracle database", "microsoft sql", "mysql", "postgres", "mongodb", "redis")) and item.get("function") in ("client", "client-tls", "discovery"):
            return "database-core"
        if any(w in product for w in ("oracle", "mssql", "sql server", "mysql", "postgres", "mongodb", "redis", "database", "cassandra", "couchbase", "scylladb")):
            return "database-ext"
        return "messaging"
    if source == "cloudnative_ops.json":
        product = (item.get("product", "") + " " + item.get("id", "")).lower()
        routes = (
            (("kubernetes", "k8s-", "openshift", "rke2", "k3s"), "kubernetes"),
            (("containerd", "docker", "podman", "cri-o", "istio", "linkerd", "envoy", "cilium", "calico", "consul", "traefik", "nginx ingress"), "containers-mesh"),
            (("prometheus", "grafana", "zabbix", "nagios", "checkmk", "datadog", "new relic", "icinga", "victoriametrics", "opentelemetry", "thanos", "alertmanager"), "monitoring"),
            (("elastic", "elasticsearch", "logstash", "graylog", "splunk", "arcsight", "syslog", "wazuh", "siem"), "logging-siem"),
            (("vmware", "vsphere", "esxi", "proxmox", "nutanix", "hyper-v"), "virtualization"),
            (("veeam", "commvault", "cohesity", "netbackup", "rubrik", "backup", "dataprotect"), "backup"),
            (("illumio",), "illumio"),
            (("ansible", "puppet", "chef", "terraform", "argocd", "jenkins", "gitlab", "artifactory", "nexus", "sonarqube", "vault", "rundeck", "awx"), "devops"),
            (("keycloak", "okta", "duo", "identity", "ldap", "saml", "oidc"), "identity"),
        )
        for terms, module in routes:
            if any(term in product for term in terms):
                return module
        return "monitoring"
    if source == "remote_security.json":
        product = (item.get("product", "") + " " + item.get("id", "")).lower()
        if any(w in product for w in ("vdi", "citrix", "horizon", "avd", "virtual desktop", "blast", "pcoip")):
            return "vdi"
        if any(w in product for w in ("vpn", "wireguard", "openvpn", "ipsec", "anyconnect", "globalprotect", "pulse secure", "forticlient")):
            return "vpn"
        if any(w in product for w in ("teamviewer", "anydesk", "screenconnect", "connectwise", "atera", "n-able", "ninja", "rmm", "remote support", "beyondtrust", "bomgar", "splashtop", "chrome remote", "ammyy")):
            return "remote-access"
        if item.get("use") == "both":
            return "security-tools"
        return "security-tools"
    return FAMILY_MODULE[source]


def normalized_ports(ports: list, source: str, item: dict) -> list:
    result = []
    wire = set(re.findall(r"\b(?:tcp|udp|sctp)\b", (item.get("used_on_wire") or "").lower())) if source == "core_network.json" else None
    for entry in ports or []:
        proto_text = str(entry.get("proto", "")).lower()
        if wire and proto_text in {"tcp", "udp", "sctp"} and proto_text not in wire:
            continue
        proto = PROTO_NUMBERS.get(proto_text)
        if proto is None:
            try:
                proto = int(proto_text)
            except ValueError:
                continue
        row = {"proto": proto}
        if entry.get("port") is not None:
            row["port"] = int(entry["port"])
            if entry.get("to_port") is not None:
                row["to_port"] = int(entry["to_port"])
        result.append(row)
    return sorted(result, key=lambda p: (p.get("proto", -1), p.get("port", -1), p.get("to_port", -1)))


def normalized_windows(rows: list) -> list:
    result = []
    for row in rows:
        out = {}
        if row.get("port") is not None:
            out["port"] = int(row["port"])
        if row.get("proto") is not None:
            p = str(row["proto"]).lower()
            out["proto"] = PROTO_NUMBERS.get(p, int(p) if p.isdigit() else 0)
        if row.get("to_port") is not None:
            out["to_port"] = int(row["to_port"])
        if row.get("process_name"):
            out["process_name"] = row["process_name"].replace("\\", "/").split("/")[-1]
        if row.get("service_name"):
            out["service_name"] = row["service_name"]
        result.append(out)
    return sorted(result, key=lambda x: json.dumps(x, sort_keys=True))


def ship_for(item: dict, source: str) -> tuple[str, str | None]:
    if item.get("do_not_import") or item.get("import_policy") == "do-not-import":
        return "do-not-import", "explicitly marked do_not_import / do-not-import policy"
    if item.get("confidence") == "low":
        return "reference", "low confidence"
    if source == "core_network.json":
        policy = item.get("import_policy")
        if policy == "import-after-pin":
            return "reference", "requires server-side pinning before a usable port object can be imported"
        if item["id"] in {"tftp", "vnc", "rtsp", "h323", "traceroute-udp"}:
            return "reference", "negotiated or server-selected destination range must be pinned / handled first"
    module = module_for(item, source)
    if module in {"core-network", "windows-ad", "database-core"}:
        return "core", None
    return ("module" if item.get("kind") == "process" or item.get("use") == "deny-watchlist" or source != "core_network.json" else "core"), None


def make_description(item: dict, item_id: str, ship: str, source: str) -> str:
    sentence = re.sub(r"\s+", " ", item.get("description_en") or item.get("protocol_name") or item.get("product") or item_id).strip()
    extras = []
    if item_id in INSTANCE_00_IDS:
        extras.append("Only instance 00 is listed; derive other ports by instance number.")
    if item.get("range_required"):
        extras.append("Range required: " + str(item.get("range_why") or item.get("narrowing") or "see narrowing guidance"))
    if item.get("narrowing"):
        extras.append(str(item["narrowing"]))
    if item.get("kind") == "process" and any(x.get("shared_process") for x in item.get("windows_services", [])):
        extras.append("broad: shared process")
    if ship == "reference" and item_id in {"ftp-data-passive", "nfsv3-aux", "rtp-media", "turn-relay", "tftp", "vnc", "rtsp", "h323"}:
        extras.append("Pin the server-side range before use.")
    text = sentence + ((" " + " ".join(extras)) if extras else "") + " [ops-catalog v1]"
    if len(text) > DESC_MAX:
        tag = " [ops-catalog v1]"
        text = text[:DESC_MAX-len(tag)-1].rstrip(" .") + "…" + tag
    return text


def parse_proto_note(text: str) -> None:
    pass


def main() -> int:
    research_items = []
    for source in PORT_FILES:
        for raw in read_json(ROOT / "research" / source):
            research_items.append((source, raw))

    # Exclude the import policy's client-side sources/ephemeral ranges and retain a traceable CSV/report row.
    records = []
    dropped = []
    low_medium = []
    nonobvious = []
    merge_buckets = defaultdict(list)
    for source, raw in research_items:
        item_id = raw["id"]
        if raw.get("kind") == "process":
            # Windows process objects come only from research/proc_win_curated.json (rules from lab tests on PCE 26.2.20).
            dropped.append((item_id, "superseded by research/proc_win_curated.json"))
            continue
        raw = dict(raw)
        # v1.2: only fields that reach the PCE are checked. Arrows/comparisons are rewritten;
        # a real placeholder removes just that guidance text, or the row if it is in ports/processes.
        for field in ("description_en", "narrowing", "range_why", "product", "protocol_name"):
            if isinstance(raw.get(field), str):
                raw[field] = raw[field].replace("->", "→").replace(">=", "≥").replace("<=", "≤")
                if contains_template_marker(raw[field]):
                    if field in ("narrowing", "range_why"):
                        raw.pop(field)
                        dropped.append((item_id, f"note only: {field} text with a placeholder omitted from description"))
                    else:
                        raw[field] = re.sub(r"<([^<>]*)>", r"\1", raw[field]).replace("<", "").replace(">", "")
        if contains_template_marker(raw.get("ports")) or contains_template_marker(raw.get("windows_services")):
            dropped.append((item_id, "removed unexpanded template marker (< or >) in ports/windows_services"))
            continue
        if item_id in SAP_INSTANCE_WHOLE_RANGES:
            raw["ports"] = [dict(p, **({} if p.get("to_port") is None else {"to_port": None})) for p in raw.get("ports", [])]
            for p in raw["ports"]:
                if p.get("to_port") is None:
                    p.pop("to_port", None)
        ship, drop_reason = ship_for(raw, source)
        if item_id in SPECIAL_SHIP:
            ship, drop_reason = SPECIAL_SHIP[item_id]
        kind = "proc-win" if raw.get("kind") == "process" else "port"
        ports = normalized_ports(raw.get("ports", []), source, raw)
        windows = normalized_windows(raw.get("windows_services", [])) if kind == "proc-win" else None
        # A process item with a port row only uses those rows as the corresponding service tuple source.
        if kind == "proc-win" and not windows and ports:
            windows = ports
        if kind == "port" and not ports:
            ship, drop_reason = "do-not-import", "no usable destination port/protocol after wire-use filtering"
        module = module_for(raw, source)
        record = {
            "id": service_name(raw, source), "name": service_name(raw, source), "module": module, "ship": ship,
            "kind": kind,
            ("windows_services" if kind == "proc-win" else "service_ports"): windows if kind == "proc-win" else ports,
            "description": make_description(raw, item_id, ship, source),
            "external_data_reference": service_name(raw, source) + "@v1",
            "sources": [raw["source_url"]] if raw.get("source_url") else [],
            "confidence": raw.get("confidence", "unknown"), "range_required": bool(raw.get("range_required", False)),
            "collides_with": [], "research_ids": [item_id],
        }
        if raw.get("narrowing"):
            record["narrowing"] = raw["narrowing"]
        if drop_reason:
            record["_drop_reason"] = drop_reason
            dropped.append((item_id, drop_reason))
        if raw.get("confidence") == "medium":
            low_medium.append((item_id, module))
        default_mod = FAMILY_MODULE[source]
        if module != default_mod and item_id not in MODULE_OVERRIDES and kind != "proc-win" and raw.get("use") != "deny-watchlist":
            nonobvious.append((item_id, module, "assigned by product/service family rule"))
        if kind == "port":
            merge_owner = raw.get("product") or raw.get("protocol_name") or item_id
            key = (kind, merge_owner.casefold(), json.dumps(ports, sort_keys=True))
        else:
            merge_owner = raw.get("product") or item_id
            key = (kind, merge_owner.casefold(), json.dumps(windows, sort_keys=True))
        merge_buckets[key].append(record)

    merged = []
    for key, group in sorted(merge_buckets.items(), key=lambda x: x[0]):
        # Merge only active candidates with the same effective endpoint condition and module.
        buckets = defaultdict(list)
        for record in group:
            buckets[(record["module"], record["ship"], record["kind"])].append(record)
        for (_, _, _), same in sorted(buckets.items(), key=lambda x: x[0]):
            same.sort(key=lambda r: r["research_ids"])
            head = same[0]
            if len(same) > 1:
                for extra in same[1:]:
                    head["research_ids"].extend(extra["research_ids"])
                    head["sources"].extend(extra["sources"])
                    dropped.append((extra["research_ids"][0], "merged into identical effective port/process condition: " + head["research_ids"][0]))
                head["research_ids"] = sorted(set(head["research_ids"]))
                head["sources"] = sorted(set(head["sources"]))
            merged.append(head)
    records = merged
    if not any("ms-rpc-dynamic-high" in r["research_ids"] for r in records):
        curated = CURATED_RANGE_RECORDS["ms-rpc-dynamic-high"]
        records.append({
            "id": curated["name"], "name": curated["name"], "module": curated["module"], "ship": curated["ship"],
            "kind": "port", "service_ports": copy.deepcopy(curated["service_ports"]),
            "description": curated["description"], "external_data_reference": curated["name"] + "@v1",
            "sources": [curated["source_url"]], "confidence": "high", "range_required": True,
            "collides_with": [], "research_ids": ["ms-rpc-dynamic-high"],
        })
    records, r1_history, shared_members = apply_v11(records)
    for c in read_json(ROOT / "research" / "proc_win_curated.json"):
        egress = c["direction"] == "outbound"
        field = "windows_egress_services" if egress else "windows_services"
        rows = c[field]
        records.append({
            "id": c["name"], "name": c["name"], "module": "proc-windows-outbound" if egress else "proc-windows",
            "ship": "module", "kind": "proc-win-egress" if egress else "proc-win", field: rows,
            "description": c["description"] + " [ops-catalog v1]", "external_data_reference": c["name"] + "@v1",
            "sources": c["sources"], "confidence": c["confidence"], "lab_verified": c["lab_verified"],
            "range_required": any(x.get("to_port", 0) - x.get("port", 0) >= RANGE_SPAN for x in rows if x.get("to_port")),
            "collides_with": [], "research_ids": [c["id"]],
        })

    # Mark shared port collisions across distinct service objects, including both ends of ranges.
    by_port = defaultdict(set)
    for r in records:
        if r["kind"] != "port" or r["ship"] not in {"core", "module"}:
            continue
        for p in r["service_ports"]:
            # Collision names describe fixed destination ports. Broad/dynamic ranges are
            # tracked as range constraints, not as tens of thousands of apparent collisions.
            if "port" in p and "to_port" not in p:
                by_port[(p["proto"], p["port"])].add(r["name"])
    colliding_names = defaultdict(set)
    for (_, port), names in by_port.items():
        if len(names) > 1:
            for name in names:
                colliding_names[name].update(names - {name})
    for r in records:
        r["collides_with"] = sorted(colliding_names.get(r["name"], set()))
        if r["collides_with"]:
            note = "Port collision with " + ", ".join(r["collides_with"]) + "."
            tag = " [ops-catalog v1]"
            desc = r["description"].removesuffix(tag)
            r["description"] = (desc + " " + note + tag)[:DESC_MAX-len(tag)] + tag if len(desc + " " + note + tag) > DESC_MAX else desc + " " + note + tag
    # Because generated names are stable identifiers, references need to use the final name.
    name_counts = Counter(r["name"].upper() for r in records)
    if any(n > 1 for n in name_counts.values()):
        raise SystemExit("name collision after curation: " + repr([k for k,v in name_counts.items() if v > 1]))

    # IP list normalization retains reference-only records in CSV/JSON metadata but not templates.
    ip_records = []
    for raw in read_json(ROOT / "research" / "iplists.json"):
        if contains_template_marker(raw):
            dropped.append((raw["id"], "removed unexpanded template marker (< or >) in source fields"))
            continue
        ship_in = raw["ship"]
        module = {"static": "core-network", "fqdn": "egress-fqdn", "placeholder": "site-placeholders", "do-not-ship": "reference"}[ship_in]
        # FQDN-only IP lists cannot ship in a template (lab test, PCE 26.2.20: installer drops fqdns → 406); hand-built from MANUAL-FQDN-IPLISTS.md.
        ship = "core" if ship_in == "static" else ("module" if ship_in == "placeholder" else ("manual" if ship_in == "fqdn" else "reference"))
        name = "IPL-" + slug(raw["id"])
        ranges = []
        for r in raw.get("ip_ranges", []):
            row = {"from_ip": r["from_ip"]}
            if r.get("exclusion"):
                row["exclusion"] = True
            ranges.append(row)
        fqdns = [{"fqdn": f["fqdn"]} for f in raw.get("fqdns", [])]
        description = re.sub(r"\s+", " ", raw.get("description_en") or raw.get("purpose") or raw["id"]).strip()
        if ship_in == "placeholder":
            ranges = [{"from_ip": "192.0.2.1"}]
            fqdns = []
            description = "PLACEHOLDER: replace with " + str(raw.get("purpose", "the site-specific value"))
        description += " [ops-catalog v1]"
        ip_records.append({"id": name, "name": name, "module": module, "ship": ship, "ip_ranges": ranges,
                           "fqdns": fqdns, "description": description,
                           "external_data_reference": name + "@v1", "sources": [raw["source_url"]] if raw.get("source_url") else [],
                           "confidence": raw.get("confidence", "unknown"), "research_ids": [raw["id"]]})
        if ship_in == "do-not-ship":
            dropped.append((raw["id"], "IP list ship=do-not-ship"))

    # PCE rejects a repeated (proto, port, to_port) inside one service even when service_name differs
    # (LAB 406 duplicate_service_ports_and_protocols_not_allowed). Collapse such rows; keep process_name
    # only when every collapsed row agrees, and drop service_name when they differ.
    for r in records:
        if r.get("kind") != "proc-win": continue
        merged = {}
        for w in r.get("windows_services", []):
            k = (w.get("proto"), w.get("port"), w.get("to_port"))
            if k not in merged: merged[k] = dict(w); continue
            m = merged[k]
            for f in ("service_name", "process_name"):
                if m.get(f) != w.get(f): m.pop(f, None)
        if len(merged) != len(r.get("windows_services", [])):
            r["windows_services"] = list(merged.values())
    # Ransomware risk metadata + risk bundles (research/risk_groups.json, API path; lab test, PCE 26.2.20).
    rg = read_json(ROOT / "research" / "risk_groups.json")
    by_name = {r["name"]: r for r in records if r["ship"] in {"core", "module"}}
    for name, spec in rg["ransomware_risk"].items():
        if name not in by_name or by_name[name]["kind"] != "port":
            raise SystemExit(f"risk_groups.json: ransomware_risk target {name} is not a shipped port object")
        by_name[name]["risk_details"] = {"ransomware": dict(spec["ransomware"])}
    for g in rg["groups"]:
        missing = [m for m in g["members"] if m not in by_name or by_name[m]["kind"] != "port"]
        if missing or g["name"] in by_name:
            raise SystemExit(f"risk_groups.json: {g['name']} bad members {missing} or name taken")
        rows = {}
        for m in g["members"]:
            for p in by_name[m]["service_ports"]:
                rows.setdefault(json.dumps(p, sort_keys=True), dict(p))
        records.append({
            "id": g["name"], "name": g["name"], "module": "risk-groups", "ship": "module", "kind": "group",
            "service_ports": sorted(rows.values(), key=lambda x: (x.get("proto"), x.get("port"), x.get("to_port") or 0)),
            "members": list(g["members"]), "description": g["description"],
            "external_data_reference": g["name"] + "@v1", "sources": sorted(g["sources"]), "confidence": "high",
            "range_required": False, "collides_with": [], "research_ids": [g["name"]],
        })
    # windows_egress_services objects are API-only: a template containing them is rejected as invalid (lab test, PCE 26.2.20).
    modules = sorted({r["module"] for r in records if r["ship"] in {"core", "module"} and r["kind"] != "proc-win-egress"} | {r["module"] for r in ip_records if r["ship"] in {"core", "module"}})
    # A fixed key namespace produces stable keys while ensuring cross-type global uniqueness.
    importable_services = sorted((r for r in records if r["ship"] in {"core", "module"}), key=lambda r: (r["module"], r["name"]))
    importable_ips = sorted((r for r in ip_records if r["ship"] in {"core", "module"}), key=lambda r: (r["module"], r["name"]))
    for i, r in enumerate(importable_services, 1):
        r["_template_key"] = r["name"]  # stable across versions: Update matches objects by key
    for i, r in enumerate(importable_ips, 1):
        r["_template_key"] = r["name"]

    # The catalogs avoid private build-only fields and sort every array/key source deterministically.
    clean_services = []
    for r in sorted(records, key=lambda r: (r["module"], r["name"])):
        clean_services.append({k: v for k, v in sorted(r.items()) if not k.startswith("_")})
    clean_ips = [{k: v for k, v in sorted(r.items()) if not k.startswith("_")} for r in sorted(ip_records, key=lambda r: (r["module"], r["name"]))]
    catalog_services = [r for r in clean_services if r["ship"] != "reference"]
    catalog_ips = [r for r in clean_ips if r["ship"] != "reference"]

    BUILD.mkdir(parents=True, exist_ok=True)
    (BUILD / "templates").mkdir(parents=True, exist_ok=True)
    (BUILD / "catalog_services.json").write_text(json.dumps(catalog_services, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (BUILD / "catalog_iplists.json").write_text(json.dumps(catalog_ips, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    manual_ips = [r for r in clean_ips if r["ship"] == "manual"]
    md = ["# 需手動建立的 FQDN IP list", "",
          "Segmentation Template 安裝時會丟掉 `fqdns` 欄位（PCE 回 406），所以這些 IP list 不在範本裡，需要時請在 PCE UI 手動建立。",
          "只有出站（consumer 為受管主機、provider 為此 IP list）的規則用得到 FQDN；VEN 需能看到 DNS 回應才會解析。", "",
          f"共 {len(manual_ips)} 個。", ""]
    for r in manual_ips:
        md += [f"## {r['name']}", "", f"- 說明欄：`{r['description']}`", f"- FQDN（{len(r['fqdns'])} 個）："]
        md += [f"  - `{f['fqdn']}`" for f in r["fqdns"]]
        md += [""]
    (BUILD / "MANUAL-FQDN-IPLISTS.md").write_text("\n".join(md), encoding="utf-8")

    with (BUILD / "catalog_services.csv").open("w", encoding="utf-8-sig", newline="") as f:
        fields = ["name", "module", "ship", "kind", "ports", "process", "windows_service", "description", "confidence", "collides_with", "source_url"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in clean_services:
            ports = r.get("service_ports", r.get("windows_services", []))
            w.writerow({"name":r["name"],"module":r["module"],"ship":r["ship"],"kind":r["kind"],
                        "ports":"; ".join((f"{p.get('proto')}:{p.get('port','IP-proto')}"+(f"-{p['to_port']}" if p.get("to_port") else "")) for p in ports),
                        "process":"; ".join(sorted({p.get("process_name", "") for p in r.get("windows_services",[]) if p.get("process_name")})),
                        "windows_service":"; ".join(sorted({p.get("service_name", "") for p in r.get("windows_services",[]) if p.get("service_name")})),
                        "description":r["description"],"confidence":r["confidence"],"collides_with":"; ".join(r["collides_with"]),"source_url":"; ".join(r["sources"])})
    with (BUILD / "catalog_iplists.csv").open("w", encoding="utf-8-sig", newline="") as f:
        fields = ["name", "module", "ship", "kind", "ports", "process", "windows_service", "description", "confidence", "collides_with", "source_url"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in clean_ips:
            w.writerow({"name":r["name"],"module":r["module"],"ship":r["ship"],"kind":"ip-list",
                        "ports":"", "process":"", "windows_service":"", "description":r["description"],
                        "confidence":r["confidence"],"collides_with":"","source_url":"; ".join(r["sources"])})

    templates = []
    stamp = "2026-11-29T00:00:00Z"
    for module in modules:
        services = []
        for r in importable_services:
            if r["module"] != module or r["kind"] == "proc-win-egress": continue
            row = {"key":r["_template_key"], "name":r["name"], "description":r["description"]}
            row["windows_services" if r["kind"] == "proc-win" else "service_ports"] = r["windows_services"] if r["kind"] == "proc-win" else r["service_ports"]
            services.append(row)
        ips = []
        for r in importable_ips:
            if r["module"] != module: continue
            row = {"key":r["_template_key"], "name":r["name"], "description":r["description"], "ip_ranges":r["ip_ranges"]}
            if r["fqdns"]: row["fqdns"] = r["fqdns"]
            ips.append(row)
        templates.append({"name":"OPS " + module, "version":1, "os_family":"All", "dependencies":[],
                          "icon":"OC", "compatible_pce_versions":[], "updated_at":stamp,
                          "services":services,"rule_sets":[],"labels":[],"label_groups":[],"ip_lists":ips})
    template_doc = [{"illumio_security_templates":templates}]
    (BUILD / "templates" / "ops-catalog-segmentation-templates.json").write_text(json.dumps(template_doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    notes = ["# 範本安裝說明", "",
             "檔案：`templates/ops-catalog-segmentation-templates.json`。位置：PCE UI → Troubleshoot → Segmentation Templates → Load File。", "",
             "## 安裝時要注意", "",
             "1. **安裝中不要離開或關閉頁面**：安裝是瀏覽器逐筆呼叫 API，中途離開會悄悄中斷，UI 仍顯示 Installed。",
             "2. **裝完對照下表的物件數**（Policy Objects → Services／IP Lists 以名稱前綴搜尋）。少了就把該範本的 version 加 1 再按 Update，會補建缺的物件。",
             "3. 名稱撞到**手動建立**的同名物件（service、IP list、label）會整批中止；與其他 OPS 範本同名則共用同一物件，不算衝突。",
             "4. 安裝只寫入 Draft；確認後再 Provision。",
             "5. **升版（Update）**：會重寫範本內每個物件（整個範本變成待 Provision），新版拿掉的物件不會被刪，請依版本說明手動刪除。",
             "6. **Uninstall**：只刪該範本獨有的物件，與其他範本共用的保留。",
             "7. FQDN IP list 不在範本內，需要時依 `MANUAL-FQDN-IPLISTS.md` 手動建立。",
             "8. PCE 安裝範本時會丟掉 **IP list 的說明欄**（原廠範本也一樣）；辨識靠 `IPL-` 前綴與 External Data Reference（`… - OPS <模組> - Version N`）。",
             "9. **PCE 上 service 超過 500 個時，範本清單的狀態不可信**：UI 只讀前 500 個 service，已裝好的範本可能仍顯示「Install」。以物件數對照為準；誤按 Install 時會跳出「External data reference must be unique.」，不會產生重複物件，按 OK 關掉即可。", "",
             "## 各範本物件數", "", "| 範本 | Services | IP lists |", "|---|---:|---:|"]
    notes += [f"| {t['name']} | {len(t['services'])} | {len(t['ip_lists'])} |" for t in templates]
    notes += [f"| **合計** | **{sum(len(t['services']) for t in templates)}** | **{sum(len(t['ip_lists']) for t in templates)}** |", ""]
    egress_n = sum(1 for r in records if r["kind"] == "proc-win-egress" and r["ship"] in {"core", "module"})
    notes[notes.index("## 各範本物件數")-1:notes.index("## 各範本物件數")-1] = [
        f"10. **範本不含 Windows 發起端物件**（{egress_n} 個 `PROC-WIN-OUT-*`，windows_egress_services）：範本裡只要有一個，整份檔就被判為無效（LAB 實測），只能用 `apply.py` 建立。",
        "11. **範本不含 AD 規則模組**（`RS-AD-*` ruleset、`TPL-AD-*` 標籤、`IPL-TPL-AD-UNMANAGED-CLIENTS`）：規則用到發起端物件，而且範本安裝的 ruleset 一律是啟用狀態；只能用 `apply.py` 建立（建立時為停用）。",
        "12. **範本不帶勒索防護值**（23 個物件的 risk_details）：本範本檔不帶這個欄位（範本能不能承載未實測），Ransomware Protection 儀表板要的值只能用 `apply.py` 寫入，或在 PCE UI 逐一設定 Severity。合集物件（`SVC-GRP-*`）在 `OPS risk-groups` 範本裡，但這個範本還沒有在 GUI 實際匯入過。", ""]
    # AD rule module (API-only): research/ad_rules.json -> build/catalog_rules.json, rulesets always disabled.
    ad = read_json(ROOT / "research" / "ad_rules.json")
    ad_rules = {"module": ad["module"], "labels": ad["labels"],
                "ip_lists": [dict(i, module=ad["module"], ship="module") for i in ad["ip_lists"]],
                "rule_sets": [dict(rs, enabled=False) for rs in ad["rule_sets"]]}
    (BUILD / "catalog_rules.json").write_text(json.dumps(ad_rules, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (BUILD / "INSTALL-NOTES.md").write_text("\n".join(notes), encoding="utf-8")
    # Full plain-text list of everything this catalog ships (API path), grouped by module.
    P = {1: "ICMP", 6: "TCP", 17: "UDP", 58: "ICMPv6"}
    def fmt_row(x):
        if "port" not in x:
            s = (P.get(x.get("proto"), "IP-proto-" + str(x.get("proto"))) + " any port") if x.get("proto") else "any port"
        else:
            s = f"{P.get(x.get('proto'), 'IP-proto-' + str(x.get('proto')))} {x['port']}" + (f"-{x['to_port']}" if x.get("to_port") else "")
        if x.get("process_name") or x.get("service_name"):
            s += " [" + " / ".join(v for v in (x.get("process_name"), x.get("service_name")) if v) + "]"
        return s
    ship_svc = [r for r in records if r["ship"] in {"core", "module"}]
    ship_ip = [r for r in ip_records if r["ship"] in {"core", "module", "manual"}]
    L = ["OPS PCE 服務目錄：完整清單", f"service {len(ship_svc)} 個、IP list {len(ship_ip)} 個（皆由 apply.py 建立；範本備援不含 PROC-WIN-OUT-* 與 FQDN IP list）",
         "格式：名稱 | port／IP 範圍／FQDN | 說明。[] 內是 Windows 程式名／服務名；any port 表示只比對程式；! 表示排除範圍",
         "［勒索風險 分類／嚴重度／OS］：Ransomware Protection 儀表板用的值（照 PCE 內建 S-* 物件，只由 apply.py 寫入，範本不帶）",
         "［合集成員］：risk-groups 模組的合集物件，port 是成員物件的聯集，方便一條規則涵蓋一整類；合集不帶勒索風險值，避免儀表板重複計算", ""]
    for mod in sorted({r["module"] for r in ship_svc} | {r["module"] for r in ship_ip}):
        svcs = sorted((r for r in ship_svc if r["module"] == mod), key=lambda r: r["name"])
        ips = sorted((r for r in ship_ip if r["module"] == mod), key=lambda r: r["name"])
        L += ["=" * 80, f"{mod}（service {len(svcs)}、IP list {len(ips)}）", "=" * 80]
        for r in svcs:
            rows = r.get("service_ports") or r.get("windows_services") or []
            body = ", ".join(fmt_row(x) for x in rows) if rows else "outbound process: " + ", ".join(x["process_name"] for x in r["windows_egress_services"])
            extra = ""
            if r.get("risk_details"):
                rw = r["risk_details"]["ransomware"]
                extra += f"［勒索風險 {rw['category']}／{rw['severity']}／{'+'.join(rw['os_platforms'])}］"
            if r.get("members"):
                extra += f"［合集成員：{', '.join(r['members'])}］"
            L.append(f"{r['name']} | {body}{extra} | {r['description']}")
        for r in ips:
            body = ", ".join(("!" if x.get("exclusion") else "") + x["from_ip"] + (f"-{x['to_ip']}" if x.get("to_ip") else "") for x in r["ip_ranges"]) or ", ".join(f["fqdn"] for f in r["fqdns"])
            L.append(f"{r['name']} | {body} | {r['description']}")
        L.append("")
    def actor(a):
        return "All Workloads" if a.get("actors") == "ams" else (f"label role={a['label']}" if "label" in a else f"IP list {a['ip_list']}")
    L += ["=" * 80, f"{ad_rules['module']}（ruleset {len(ad_rules['rule_sets'])}、標籤 {len(ad_rules['labels'])}、IP list {len(ad_rules['ip_lists'])}；只能用 apply.py 建立，建立時停用）", "=" * 80]
    L += [f"label {lb['key']}={lb['value']} | 佔位標籤；部署時在規則裡換成既有標籤（每台主機每個維度只能有一個標籤，直接改貼會換掉原本的標籤）" for lb in ad_rules["labels"]]
    L += [f"{i['name']} | {', '.join(x['from_ip'] for x in i['ip_ranges'])} | {i['description']}" for i in ad_rules["ip_lists"]]
    for rs in ad_rules["rule_sets"]:
        L.append(f"{rs['name']} | ruleset（scope 全部、停用） | {rs['description']}")
        for n, ru in enumerate(rs["rules"], 1):
            L.append(f"  規則 {n}：{', '.join(map(actor, ru['consumers']))} -> {', '.join(map(actor, ru['providers']))} | "
                     f"服務：{', '.join(ru['ingress_services'])}"
                     + (f"；發起端程式：{', '.join(ru['egress_services'])}" if ru.get("egress_services") else "") + f" | {ru['description']}")
    L.append("")
    text = "\n".join(L) + "\n"
    missing = [r["name"] for r in ship_svc + ship_ip + ad_rules["ip_lists"] + ad_rules["rule_sets"] if f"{r['name']} | " not in text or r["description"] not in text]
    missing += [ru["description"] for rs in ad_rules["rule_sets"] for ru in rs["rules"] if ru["description"] not in text]
    if missing:
        raise SystemExit("CATALOG-LIST.txt incomplete: " + ", ".join(missing))
    (BUILD / "CATALOG-LIST.txt").write_text(text, encoding="utf-8")
    # Ransomware values, bundles, and where every researched attacker / remote-access port ended up.
    singles = [r for r in ship_svc if r["kind"] == "port"]
    bundles = [r for r in ship_svc if r["kind"] == "group"]
    def owners_of(proto, port):
        return [r for r in singles for p in r["service_ports"] if p.get("proto") == proto and p.get("port") is not None
                and p["port"] <= port <= p.get("to_port", p["port"]) and p.get("to_port", p["port"]) - p["port"] < RANGE_SPAN]
    G = ["# 勒索防護值與合集物件", "", "由 `bin/build_catalog.py` 依 `research/risk_groups.json` 產生。", "",
         "## 勒索防護值（照 PCE 內建 S-* 的值，LAB 26.2.20）", "", "| 目錄物件 | 原廠物件 | 分類 | 嚴重度 | OS |", "|---|---|---|---|---|"]
    for name, spec in rg["ransomware_risk"].items():
        rw = spec["ransomware"]
        G.append(f"| `{name}` | {', '.join(spec['vendor'])} | {rw['category']} | {rw['severity']} | {', '.join(rw['os_platforms'])} |")
    G += ["", "原廠 port 中目錄沒有物件、因此沒有值的：", ""]
    G += [f"- {g['port']}（{g['vendor']}）" + (f"：{g['note']}" if g.get("note") else "") for g in rg["vendor_gaps"]]
    G += ["", "## 合集物件", ""]
    for r in bundles:
        G += [f"### `{r['name']}`", "", r["description"], "", f"- 成員：{', '.join(r['members'])}",
              f"- port：{', '.join(fmt_row(x) for x in r['service_ports'])}", f"- 來源：{'；'.join(r['sources'])}", ""]
    G += ["## 研究清單的每個 port 落在哪裡", "", "來源：`research/part_attacker.json`（攻擊工具與常被濫用的服務）、`research/part_remote.json`（遠端控制工具）。", "",
          "| 研究項目 | port | 目錄物件 | 合集 | 沒放進合集的原因 |", "|---|---|---|---|---|"]
    PN = {"tcp": 6, "udp": 17}
    for src in ("part_attacker.json", "part_remote.json"):
        for item in read_json(ROOT / "research" / src):
            for pt in item["ports"]:
                proto = PN.get(pt["proto"], pt["proto"]); port = pt["port"]
                own = owners_of(proto, port)
                names = sorted({o["name"] for o in own})
                grp = sorted({b["name"] for b in bundles if set(b["members"]) & set(names)})
                mine = [r for r in ship_svc if r["kind"] == "port" and item["id"] in r.get("research_ids", [])
                        and any(p.get("proto") == proto and p.get("port") is not None and p["port"] <= port <= p.get("to_port", p["port"]) for p in r["service_ports"])]
                if grp:
                    why = ""
                elif set(names) & {"SVC-HTTP", "SVC-HTTPS", "SVC-DNS", "SVC-HTTP3-QUIC"}:
                    why = "通用 port（HTTP／HTTPS／DNS），用 port 擋不住，也會擋掉一般流量"
                elif any(o["module"] == "shared-ports" for o in own):
                    why = "多個產品共用的 port，擋了會連帶擋掉其他產品"
                elif mine and any(q.get("to_port", q.get("port", 0)) - q.get("port", 0) >= RANGE_SPAN for r in mine for q in r["service_ports"] if q.get("port") is not None):
                    why = "本項物件含大範圍 port，不放合集"
                elif mine:
                    why = "本項有專屬物件，未放進合集（可加）"
                elif own:
                    why = f"port 歸另一個物件（{', '.join(names)}），不放合集"
                else:
                    why = "沒有專屬物件：只落在其他物件的大範圍內"
                rng = f"{pt['proto']}/{port}" + (f"-{pt['to_port']}" if pt.get("to_port") else "")
                G.append(f"| {item['id']} | {rng} | {', '.join(names) or '—'} | {', '.join(g.replace('SVC-GRP-', '') for g in grp) or '—'} | {why or '—'} |")
    G.append("")
    (BUILD / "RISK-GROUPS.md").write_text("\n".join(G), encoding="utf-8")
    validation = subprocess.run([sys.executable, "-I", str(ROOT / "bin" / "validate_catalog.py")],
                                cwd=ROOT, capture_output=True, text=True, check=False)
    validation_summary = (validation.stdout + validation.stderr).strip() or f"validator exit {validation.returncode}"

    reason_counts = Counter(reason.split(":", 1)[0] for _, reason in dropped)
    collisions = defaultdict(set)
    for r in clean_services:
        for other in r["collides_with"]:
            collisions[r["name"]].add(other)
    lines = ["# OPS Catalog Build Report", "", "Deterministic output generated from the read-only research inputs.", "",
             "## Objects by module", "", "Counts include service and IP list rows for every ship value.", ""]
    ship_counts = Counter((r["module"], r["ship"]) for r in clean_services + clean_ips)
    lines += [f"- `{module}` / `{ship}`: {ship_counts[module, ship]}" for module, ship in sorted(ship_counts)]
    lines += ["", "Counts include all service and IP list rows, including reference and do-not-import.", "", "## Dropped / not imported research entries", "", f"Total entries reported: {len(dropped)}", ""]
    lines += [f"- `{reason}`: {count}" for reason, count in sorted(reason_counts.items())]
    lines += ["", "| Research ID | Reason |", "|---|---|"]
    lines += [f"| `{item_id}` | {reason.replace('|', '/')} |" for item_id, reason in sorted(dropped)]
    lines += ["", "## Medium confidence entries", ""]
    lines += [f"- `{item_id}` → `{module}`" for item_id, module in sorted(low_medium)] or ["- None"]
    lines += ["", "## Non-obvious module assignments", "", "Assignments use the source-family routing table and explicit overrides in `bin/build_catalog.py`.", ""]
    lines += [f"- `{item_id}` → `{module}`: {reason}" for item_id, module, reason in sorted(nonobvious)] or ["- Explicit table and family routing assignments only; no individual exceptions outside the table."]
    lines += ["", "## Colliding port names", ""]
    collision_ports = defaultdict(set)
    for (proto, port), names in by_port.items():
        if len(names) > 1:
            collision_ports[port].update(names)
    for port, names in sorted(collision_ports.items()):
        lines.append(f"- `{port}`: " + ", ".join(f"`{n}`" for n in sorted(names)))
    if not collision_ports: lines.append("- None")
    ownership_events = [entry for entry in set(r1_history) if "trimmed port " in entry or "trimmed IP protocol " in entry or "trimmed " in entry and "overlapping owner(s)" in entry or "reference; owner " in entry or "reference; owners " in entry]
    changes = defaultdict(lambda: {"trimmed": False, "reference": False, "owners": set()})
    for entry in ownership_events:
        original, result = entry.split(" → ", 1)
        status = changes[original]
        status["trimmed"] |= "trimmed " in result
        status["reference"] |= "reference; owner " in result or "reference; owners " in result
        owner_text = result.split("owner ", 1)[1] if "owner " in result else result.split("owners ", 1)[1] if "owners " in result else ""
        status["owners"].update(x.strip() for x in owner_text.split(",") if x.strip())
    trimmed_objects = {name for name, status in changes.items() if status["trimmed"]}
    reference_objects = {name for name, status in changes.items() if status["reference"]}
    lines += ["", "## R1 port ownership changes", "", f"- Partially trimmed objects: {len(trimmed_objects - reference_objects)}", f"- Objects changed to reference after all ports were removed: {len(reference_objects)}", "", "| Original object | Result | Owner |", "|---|---|---|"]
    for original, status in sorted(changes.items()):
        outcome = "reference (all port rows removed)" if status["reference"] else "trimmed overlapping port rows"
        owner = ", ".join(sorted(status["owners"])) or "see description"
        lines.append(f"| `{original}` | {outcome} | {owner} |")
    lines += ["", "## Shared-port objects", "", "| Shared object | Member research IDs |", "|---|---|"]
    lines += [f"| `{name}` | {members} |" for name, members in sorted(shared_members)] or ["| None | — |"]
    proto_alias = {6: "tcp", 17: "udp", 132: "sctp"}
    crowding = ((6,443),(6,80),(6,22),(6,53),(6,445),(6,135),(6,3389),(6,8080),(6,8443),(6,50000),(6,9000),(6,9100),(17,53),(17,161),(17,514),(17,123))
    def covers(record, proto, port):
        if record["kind"] != "port" or record["ship"] not in {"core", "module"}: return False
        return any(p.get("proto") == proto and ((p.get("port") is None) or p["port"] <= port <= p.get("to_port", p["port"])) for p in record["service_ports"])
    lines += ["", "## 標記擁擠度 / Service marker crowding", "", "| Endpoint | Core | All importable |", "|---|---:|---:|"]
    for proto, port in crowding:
        core_count = sum(covers(r, proto, port) for r in clean_services if r["ship"] == "core")
        all_count = sum(covers(r, proto, port) for r in clean_services)
        lines.append(f"| `{proto_alias.get(proto, proto)}/{port}` | {core_count} | {all_count} |")
    lines += ["", "## Name lengths", "", f"- Maximum service name length: {max((len(r['name']) for r in clean_services), default=0)}", f"- Maximum IP list name length: {max((len(r['name']) for r in clean_ips), default=0)}", "",
              "## Validation", "", f"- Build-time validator exit: `{validation.returncode}`", "- " + validation_summary.replace("\n", "\n  "), ""]
    (BUILD / "BUILD-REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"built services={len(catalog_services)} iplists={len(catalog_ips)} templates={len(templates)} reference_only={len(clean_services)-len(catalog_services)+len(clean_ips)-len(catalog_ips)} dropped={len(dropped)}")
    if validation.returncode:
        print(validation_summary, file=sys.stderr)
        return validation.returncode
    print(validation_summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
