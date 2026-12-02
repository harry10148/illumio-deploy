#!/usr/bin/env python3
"""Validate generated catalogs and provide isolated injected-defect self-tests."""
from __future__ import annotations

import ipaddress
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
NAME_RE = re.compile(r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$")


def read(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def validate_data(services, iplists, templates):
    errors = []

    def fail(code, where, message):
        errors.append((code, where, message))

    seen = {}
    for idx, item in enumerate(services):
        where = f"service[{idx}] {item.get('name', '<unnamed>')}"
        name = item.get("name")
        vendor = bool(item.get("vendor_builtin"))  # Illumio's built-ins ship verbatim (check_vendor_services compares them)
        if not vendor and (not isinstance(name, str) or not NAME_RE.fullmatch(name)):
            fail("name_format", where, "name must use uppercase A-Z, 0-9 and hyphens")
        elif len(name) > 48:
            fail("name_length", where, "name exceeds 48 characters")
        else:
            folded = name.casefold()
            if folded in seen:
                fail("name_unique", where, f"duplicate name also used by {seen[folded]}")
            else:
                seen[folded] = where
        description = item.get("description")
        if contains_marker(item):
            fail("template_marker", where, "no field may contain < or > template markers")
        if not isinstance(description, str) or len(description) > 250:
            fail("description_length", where, "description must be at most 255 characters")
        if not vendor and (not isinstance(description, str) or not description.endswith(" [ops-catalog v1]")):
            fail("description_marker", where, "description must end with [ops-catalog v1]")
        want_field = {"port": "service_ports", "group": "service_ports", "proc-win": "windows_services", "proc-win-egress": "windows_egress_services"}.get(item.get("kind"))
        present = [f for f in ("service_ports", "windows_services", "windows_egress_services") if f in item]
        if want_field is None or present != [want_field]:
            fail("kind_exactly_one", where, "exactly the kind-appropriate service_ports, windows_services or windows_egress_services field is required")
        for j, row in enumerate(item.get("windows_egress_services", []) if isinstance(item.get("windows_egress_services"), list) else []):
            pw = f"{where}.windows_egress_services[{j}]"
            if not isinstance(row, dict) or set(row) != {"process_name"} or any(c in str(row.get("process_name")) for c in ("\\", "/", "%")):
                fail("egress_process_only", pw, "egress rows carry only a process_name basename (PCE drops ports on egress objects, lab test, PCE 26.2.20)")
        for field in ("service_ports", "windows_services"):
            for j, row in enumerate(item.get(field, []) if isinstance(item.get(field, []), list) else []):
                pw = f"{where}.{field}[{j}]"
                proto = row.get("proto") if isinstance(row, dict) else None
                if proto is not None and (not isinstance(proto, int) or isinstance(proto, bool) or not 0 <= proto <= 255):
                    fail("proto_valid", pw, "proto must be an integer in 0..255")
                port = row.get("port") if isinstance(row, dict) else None
                to_port = row.get("to_port") if isinstance(row, dict) else None
                if port is not None and (not isinstance(port, int) or isinstance(port, bool) or not 0 <= port <= 65535):
                    fail("port_bounds", pw, "port must be an integer in 0..65535")
                if to_port is not None and (not isinstance(to_port, int) or isinstance(to_port, bool) or not 0 <= to_port <= 65535):
                    fail("port_bounds", pw, "to_port must be an integer in 0..65535")
                if to_port is not None and (not isinstance(port, int) or to_port <= port):
                    fail("to_port_order", pw, "to_port must be greater than port")
                if item.get("kind") == "proc-win":
                    process = row.get("process_name") if isinstance(row, dict) else None
                    if process is not None and any(c in process for c in ("\\", "/", "%")):
                        fail("process_basename", pw, "process_name must be an executable basename")

    for idx, item in enumerate(iplists):
        where = f"iplist[{idx}] {item.get('name', '<unnamed>')}"
        name = item.get("name")
        if contains_marker(item):
            fail("template_marker", where, "no field may contain < or > template markers")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name):
            fail("name_format", where, "name must use uppercase A-Z, 0-9 and hyphens")
        elif len(name) > 48:
            fail("name_length", where, "name exceeds 48 characters")
        else:
            folded = name.casefold()
            if folded in seen:
                fail("name_unique", where, f"duplicate name also used by {seen[folded]}")
            else:
                seen[folded] = where
        if name == "Any (0.0.0.0/0 and ::/0)":
            fail("builtin_any", where, "the built-in Any IP list name is reserved")
        ranges = item.get("ip_ranges", [])
        fqdns = item.get("fqdns", [])
        if ranges and fqdns:
            fail("ip_fqdn_mixing", where, "an IP list cannot mix IP ranges and FQDNs")
        includes = []
        exclusions = []
        for j, row in enumerate(ranges if isinstance(ranges, list) else []):
            rw = f"{where}.ip_ranges[{j}]"
            try:
                net = ipaddress.ip_network(row["from_ip"], strict=False)
                (exclusions if row.get("exclusion") else includes).append(net)
            except (KeyError, ValueError, TypeError):
                fail("cidr_valid", rw, "from_ip must be a valid IP address or CIDR")
        for net in exclusions:
            if not any(parent.version == net.version and net.subnet_of(parent) for parent in includes):
                fail("exclusion_contained", where, f"exclusion {net} is outside all included ranges")

    if not isinstance(templates, list) or len(templates) != 1 or not isinstance(templates[0], dict) or set(templates[0]) != {"illumio_security_templates"}:
        fail("template_outer_shape", "templates", "expected one outer object with illumio_security_templates")
        template_rows = []
    else:
        template_rows = templates[0].get("illumio_security_templates")
        if not isinstance(template_rows, list):
            fail("template_outer_shape", "templates", "illumio_security_templates must be a list")
            template_rows = []
    global_keys = set()
    required_template_keys = {"name", "version", "os_family", "dependencies", "icon", "compatible_pce_versions", "updated_at", "services", "rule_sets", "labels", "label_groups", "ip_lists"}
    for ti, template in enumerate(template_rows):
        tw = f"template[{ti}]"
        if not isinstance(template, dict) or not required_template_keys.issubset(template):
            fail("template_shape", tw, "template is missing keys from the vendor sample shape")
            continue
        if contains_marker(template):
            fail("template_marker", tw, "no field may contain < or > template markers")
        if any(not isinstance(template.get(k), list) for k in ("services", "ip_lists", "rule_sets", "labels", "label_groups")):
            fail("template_shape", tw, "template collection fields must be lists")
        for field in ("services", "ip_lists"):
            for idx, row in enumerate(template.get(field, []) if isinstance(template.get(field), list) else []):
                rw = f"{tw}.{field}[{idx}]"
                if not isinstance(row, dict):
                    fail("template_entry_fields", rw, "entry must be an object")
                    continue
                for key in ("key", "name", "description"):
                    if key not in row:
                        fail("template_entry_fields", rw, f"missing {key}")
                if "key" in row:
                    if not isinstance(row["key"], str):
                        fail("template_key_string", rw, "key must be a string")
                    elif row["key"] in global_keys:
                        fail("template_key_unique", rw, f"duplicate template key {row['key']}")
                    else:
                        global_keys.add(row["key"])
                if field == "services":
                    seen = set()
                    for w in row.get("service_ports", []) + row.get("windows_services", []):
                        k = (w.get("proto"), w.get("port"), w.get("to_port"))
                        if w.get("port") is not None and k in seen:
                            fail("template_dup_port", rw, f"repeated proto/port {k} in one service (PCE 406)")
                        seen.add(k)
                if field == "services" and "windows_egress_services" in row:
                    fail("template_egress", rw, "templates cannot carry windows_egress_services (file rejected as invalid, lab test, PCE 26.2.20)")
                if field == "services" and not any(k in row for k in ("service_ports", "windows_services")):
                    fail("template_service_payload", rw, "service needs service_ports or windows_services")
                if field == "ip_lists" and not row.get("ip_ranges"):
                    fail("template_ip_payload", rw, "template IP list needs non-empty ip_ranges")
                if field == "ip_lists":
                    for r in row.get("ip_ranges") or []:
                        for k in ("from_ip", "to_ip"):
                            v = str(r.get(k) or "")
                            if v.endswith("/32") and ":" not in v or v.endswith("/128"):
                                fail("template_ip_host_prefix", rw, f"{v}: PCE stores host addresses without /32 or /128 (lab test, PCE 26.2.20); write the bare address")
                if field == "ip_lists" and row.get("fqdns"):
                    fail("template_ip_fqdn", rw, "template installer drops fqdns (lab test, PCE 26.2.20); ship FQDN lists as manual")

    # v1.2: range rows (span >= RANGE_SPAN) are whole, flagged, and never an "also needs" target.
    importable_names = {s.get("name") for s in services if s.get("ship") in {"core", "module"}}
    range_only = set()
    for idx, item in enumerate(services):
        if item.get("kind") != "port" or item.get("ship") not in {"core", "module"}:
            continue
        where = f"service[{idx}] {item.get('name', '<unnamed>')}"
        rows = [r for r in item.get("service_ports", []) if isinstance(r, dict) and isinstance(r.get("port"), int)]
        ranges = [r for r in rows if is_range_row(r)]
        if ranges and not item.get("range_required"):
            fail("range_flag", where, "a row spanning >= %d ports requires range_required" % RANGE_SPAN)
        if rows and len(ranges) == len(rows):
            range_only.add(item.get("name"))
    for idx, item in enumerate(services):
        if item.get("ship") not in {"core", "module"}:
            continue
        where = f"service[{idx}] {item.get('name', '<unnamed>')}"
        for target in re.findall(r"also needs ([A-Z0-9., -]+?)(?:;| \[|$)", item.get("description", "")):
            for name in [t.strip() for t in target.split(",") if t.strip()]:
                if name in range_only:
                    fail("also_needs_range", where, f"'also needs' points at range object {name}")
                elif name not in importable_names:
                    fail("also_needs_exists", where, f"'also needs' target {name} is not importable")

        m = re.search(r"process-qualified view of ([A-Z0-9., -]+?)(?: \[|;|$)", item.get("description", ""))
        for name in ([t.strip() for t in m.group(1).split(",") if t.strip()] if m else []):
            if name not in importable_names:
                fail("proc_target_exists", where, f"process object refers to missing {name}")

    # R1: every active discrete port/protocol endpoint has at most one port-kind owner.
    # Range rows are exempt: a dynamic range must stay contiguous and named services keep their ports.
    occupied = {}
    signatures = {}
    active_core_modules = set()
    for idx, item in enumerate(services):
        if item.get("ship") not in {"core", "module"} or item.get("kind") != "port":
            continue
        if item.get("ship") == "core":
            active_core_modules.add(item.get("module"))
        where = f"service[{idx}] {item.get('name', '<unnamed>')}"
        rows = item.get("service_ports", [])
        signature = json.dumps(sorted(rows, key=lambda p: json.dumps(p, sort_keys=True)), sort_keys=True)
        if signature in signatures:
            fail("duplicate_port_set", where, f"identical port set also owned by {signatures[signature]}")
        else:
            signatures[signature] = where
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict) or not isinstance(row.get("proto"), int):
                continue
            if is_range_row(row):
                continue
            proto = row["proto"]
            if row.get("port") is None:
                key = (proto, None)
                if key in occupied and occupied[key][0] != where:
                    fail("port_ownership", where, f"protocol {proto} also covered by {occupied[key][0]}")
                else:
                    occupied[key] = (where, None, None)
                continue
            start = row["port"]
            end = row.get("to_port", start)
            for (old_proto, old_start), (owner, old_end, _) in occupied.items():
                if old_proto != proto or old_start is None:
                    continue
                if start <= old_end and old_start <= end and owner != where:
                    fail("port_ownership", where, f"{proto}/{start}-{end} overlaps {owner}")
            occupied[(proto, start)] = (where, end, None)
    errors += validate_risk(services)
    if not {"core-network", "windows-ad", "database-core"}.issubset(active_core_modules):
        fail("core_modules", "services", "ship=core must include core-network, windows-ad, and database-core")
    return errors


RISK_CATEGORIES = {"admin", "legacy"}
RISK_SEVERITIES = {"low", "medium", "high", "critical"}
RISK_OS = {"windows", "linux"}
# Never inside a bundle: a deny on these would cut ordinary traffic (web, DNS) or ports shared by several products.
GROUP_FORBIDDEN = {"S-HTTP", "S-HTTPS", "S-DNS", "S-METASPLOIT"}  # METASPLOIT: TCP 4444 is shared by other products


def validate_risk(services):
    """risk_details only on single port objects with vendor-shaped values; bundles are the exact union of their members."""
    errors = []
    by_name = {s.get("name"): s for s in services if s.get("ship") in {"core", "module"}}
    for idx, item in enumerate(services):
        where = f"service[{idx}] {item.get('name', '<unnamed>')}"
        rd = item.get("risk_details")
        if rd is not None:
            rw = rd.get("ransomware") if isinstance(rd, dict) else None
            if item.get("kind") != "port":
                errors.append(("risk_kind", where, "risk_details only on single port objects (bundles would count a port twice)"))
            if (not isinstance(rd, dict) or set(rd) != {"ransomware"} or not isinstance(rw, dict)
                    or set(rw) != {"category", "severity", "os_platforms"} or rw.get("category") not in RISK_CATEGORIES
                    or rw.get("severity") not in RISK_SEVERITIES or not isinstance(rw.get("os_platforms"), list)
                    or not rw["os_platforms"] or not set(rw["os_platforms"]) <= RISK_OS):
                errors.append(("risk_values", where, "risk_details.ransomware needs category admin|legacy, severity low..critical, os_platforms windows/linux"))
            if not item.get("vendor_builtin") and any(
                    isinstance(p, dict) and p.get("to_port") is not None for p in item.get("service_ports", [])):
                # The PCE expands a tagged range into one risk entry per port on every workload of that OS.
                errors.append(("risk_range", where, "risk_details only on objects of single ports (no port ranges)"))
        if item.get("kind") != "group" or item.get("ship") not in {"core", "module"}:
            continue
        if not str(item.get("name", "")).startswith("S-GRP-"):
            errors.append(("group_name", where, "bundle names start with S-GRP-"))
        members = item.get("members") if isinstance(item.get("members"), list) else []
        bad = [m for m in members if m not in by_name or by_name[m].get("kind") != "port"]
        if not members or bad:
            errors.append(("group_member", where, f"members must be shipped single port objects; bad: {bad}"))
            continue
        forbidden = [m for m in members if m in GROUP_FORBIDDEN or by_name[m].get("module") == "shared-ports"]
        if forbidden:
            errors.append(("group_forbidden", where, f"bundle must not contain web/DNS or shared-port objects: {forbidden}"))
        union = {json.dumps(p, sort_keys=True) for m in members for p in by_name[m].get("service_ports", [])}
        rows = [json.dumps(p, sort_keys=True) for p in item.get("service_ports", [])]
        if len(rows) != len(set(rows)) or set(rows) != union:
            errors.append(("group_union", where, "service_ports must be exactly the de-duplicated union of the members' ports"))
        if any(isinstance(p, dict) and is_range_row(p) for p in item.get("service_ports", [])):
            errors.append(("group_range", where, "bundles carry no wide ranges (a deny would cut every port in it)"))
        gname = str(item.get("name", ""))
        sev = gname[len("S-GRP-RANSOMWARE-"):].lower()  # no str.removeprefix: Python 3.8 support
        if gname.startswith("S-GRP-RANSOMWARE-") and sev in RISK_SEVERITIES:
            want = {n for n, s in by_name.items() if s.get("kind") == "port"
                    and ((s.get("risk_details") or {}).get("ransomware") or {}).get("severity") == sev
                    and n not in GROUP_FORBIDDEN and s.get("module") != "shared-ports" and s.get("risk_bundle") is not False
                    and not any(isinstance(p, dict) and is_range_row(p) for p in s.get("service_ports", []))}
            if set(members) != want:
                errors.append(("group_severity", where, f"severity bundle must hold exactly the eligible {sev}-tagged objects; "
                               f"missing {sorted(want - set(members))}, extra {sorted(set(members) - want)}"))
    return errors


TEST_NETS = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]


def validate_rules(rules, services, iplists):
    """AD rule module (build/catalog_rules.json): API-only, disabled rulesets, TPL- placeholders only."""
    errors = []
    def fail(code, where, message):
        errors.append((code, where, message))
    ship = {"core", "module", "manual"}
    svc = {s["name"]: s for s in services if s.get("ship") in ship}
    ips = {i["name"] for i in iplists if i.get("ship") in ship}
    optional_ips = {i["name"] for i in iplists if i.get("ship") in ship and i.get("optional")}
    for ip in rules.get("ip_lists", []):
        where = f"rules ip_list {ip.get('name')}"
        if "-TPL-" not in ip.get("name", "") or not ip.get("name", "").startswith("IPL-"):
            fail("rules_iplist_placeholder", where, "placeholder IP list name must be IPL-TPL-…")
        for r in ip.get("ip_ranges", []):
            net = ipaddress.ip_network(r["from_ip"], strict=False)
            if r.get("to_ip") or not any(net.subnet_of(t) for t in TEST_NETS if t.version == net.version):
                fail("rules_iplist_placeholder", where, f"{r} is not inside an RFC 5737 documentation range")
        if ip.get("name") in ips:
            fail("rules_iplist_placeholder", where, "name collides with a catalog IP list")
        ips.add(ip.get("name"))
    labels = set()
    for lb in rules.get("labels", []):
        if not str(lb.get("value", "")).startswith("TPL-"):
            fail("rules_label_tpl", f"rules label {lb}", "every label must be a TPL- placeholder")
        labels.add(lb.get("value"))
    seen = set()
    for rs in rules.get("rule_sets", []):
        where = f"rule_set {rs.get('name')}"
        if not NAME_RE.fullmatch(rs.get("name", "")) or rs["name"] in seen:
            fail("rules_name", where, "ruleset name must be unique and use A-Z, 0-9, hyphens")
        seen.add(rs.get("name"))
        d = rs.get("description", "")
        if len(d) > 250 or "[ops-catalog v" not in d:
            fail("rules_name", where, "description must carry the version marker and stay <= 250 chars")
        if rs.get("enabled") is not False:
            fail("rules_disabled", where, "rulesets must be created disabled")
        for n, rule in enumerate(rs.get("rules", [])):
            w = f"{where} rule[{n}]"
            if len(rule.get("description", "")) > 250:
                fail("rules_name", w, "rule description > 250 chars")
            for side in ("consumers", "providers"):
                if not rule.get(side):
                    fail("rules_ref_exists", w, f"{side} empty")
                for a in rule.get(side, []):
                    if "label" in a and a["label"] not in labels:
                        fail("rules_ref_exists", w, f"label {a['label']} not declared")
                    elif "ip_list" in a and a["ip_list"] not in ips:
                        fail("rules_ref_exists", w, f"IP list {a['ip_list']} not importable")
                    elif "ip_list" in a and a["ip_list"] in optional_ips:
                        fail("rules_ref_optional", w, f"IP list {a['ip_list']} is in an optional import file; a shipped rule needs it imported")
                    elif not ({"label", "ip_list"} & a.keys()) and a.get("actors") != "ams":
                        fail("rules_ref_exists", w, f"unknown actor {a}")
            if not rule.get("ingress_services"):
                fail("rules_ref_exists", w, "ingress_services empty")
            for side in ("ingress_services", "egress_services"):
                for name in rule.get(side, []):
                    s = svc.get(name)
                    if not s:
                        fail("rules_ref_exists", w, f"service {name} not importable")
                    elif (s.get("kind") == "proc-win-egress") != (side == "egress_services"):
                        fail("rules_egress_kind", w, f"{name} ({s.get('kind')}) cannot be used in {side}")
                    elif s.get("optional"):
                        fail("rules_ref_optional", w, f"{name} is in an optional import file; a shipped rule needs it imported")
    return errors


RANGE_SPAN = 64


def is_range_row(row):
    port = row.get("port")
    if not isinstance(port, int):
        return False
    end = row.get("to_port", port)
    return isinstance(end, int) and end - port + 1 >= RANGE_SPAN


# Golden owner table: the single discrete owner of each well-known endpoint must carry this
# research id (or be this shared object). Written by hand; do not derive from build output.
GOLDEN_OWNERS = {
    (6, 22): "ssh", (6, 53): "dns", (17, 53): "dns", (6, 80): "http", (6, 443): "https",
    (6, 88): "kerberos", (17, 88): "kerberos", (6, 135): "ms-rpc-epm", (6, 389): "ldap",
    (17, 389): "cldap", (6, 445): "smb", (6, 636): "ldaps", (6, 3268): "ad-gc", (6, 3269): "ad-gc",
    (6, 3389): "rdp", (6, 9389): "ad-adws", (6, 5985): "winrm", (6, 5986): "winrm",
    (6, 1433): "mssql-db-engine", (6, 1521): "oracle-db-listener", (6, 3306): "mysql-classic",
    (6, 5432): "postgresql", (6, 27017): "mongodb", (6, 6379): "redis", (6, 11211): "memcached-tcp",
    (6, 9200): "elasticsearch-http", (6, 9300): "elasticsearch-transport", (6, 9092): "kafka-broker",
    (6, 2181): "zookeeper-client", (6, 2379): "etcd-client", (6, 6443): "k8s-apiserver",
    (6, 10250): "k8s-kubelet", (6, 5672): "rabbitmq-amqp", (6, 1883): "mqtt", (6, 8883): "mqtt",
    (6, 61616): "activemq-openwire", (6, 9090): "prometheus-server", (6, 4317): "otlp-grpc",
    (6, 4567): "galera-replication", (6, 4648): "nomad-serf", (6, 1723): "pptp", (6, 2049): "nfs",
    (6, 111): "rpcbind", (6, 25): "smtp", (17, 123): "ntp", (17, 161): "snmp", (17, 514): "syslog-udp",
    (17, 443): "http3-quic", (17, 67): "dhcpv4", (17, 500): "ike", (17, 4789): "vxlan", (17, 6081): "geneve",
    (6, 8080): "S-ALT-HTTP", (6, 8443): "S-ALT-HTTPS",
    (17, 1701): "l2tp", (17, 4500): "ipsec-nat-t", (17, 51820): "wireguard", (17, 3343): "cluster-heartbeat",
    (17, 1812): "radius-auth", (47, None): "gre", (50, None): "esp", (1, None): "icmp",
}
# Research rows whose ports are deliberately not covered by any importable object.
COVERAGE_EXCLUSIONS = {
    "kerberos-iv": "obsolete", "sftp-rfc913": "obsolete RFC 913", "ftp-data-passive": "pin server range first",
    "ftp-data-active": "client-side source port", "nfsv3-aux": "pin server range first", "rtsp": "pin server range first",
    "traceroute-udp": "negotiated destination range", "ephemeral-linux": "client ephemeral range",
}


def curation_uncovered():
    """(proto, port) pairs the API path names on purpose with no object (research/curation.json)."""
    cur = read(ROOT / "research" / "curation.json")
    out = {tuple(p) for p in cur["unnamed"]}
    for spec in cur["drop_ports"].values():
        out |= {tuple(p) for p in spec["ports"]}
    # Dropped objects ship only in the released templates; their ports are uncovered on purpose.
    dropped = set(cur.get("dropped", {}))
    for t in read(BUILD / "templates" / "ops-catalog-segmentation-templates.json")[0]["illumio_security_templates"]:
        for svc in t["services"]:
            if svc["name"] in dropped:
                for row in svc.get("service_ports", []):
                    if isinstance(row.get("port"), int):
                        out |= {(row["proto"], q) for q in range(row["port"], row.get("to_port", row["port"]) + 1)}
    return out


def check_coverage(services, research_rows, exclusions=COVERAGE_EXCLUSIONS, uncovered=None):
    """Every research port must be covered by some importable port object unless excluded by id, or left unnamed on
    purpose (curation.json)."""
    if uncovered is None:
        uncovered = curation_uncovered()
    cov = set(uncovered)
    for item in services:
        if item.get("kind") != "port" or item.get("ship") not in {"core", "module"}:
            continue
        for row in item.get("service_ports", []):
            if not isinstance(row.get("port"), int):
                cov.add((row.get("proto"), None))
                continue
            for q in range(row["port"], row.get("to_port", row["port"]) + 1):
                cov.add((row["proto"], q))
    names = {"tcp": 6, "udp": 17}
    errors = []
    for rid, ports in research_rows:
        if rid in exclusions:
            continue
        for p in ports:
            proto = p.get("proto")
            proto = names.get(proto, int(proto) if str(proto).isdigit() else proto)
            port = p.get("port") if isinstance(p.get("port"), int) else None
            if (proto, port) not in cov:
                errors.append(("coverage", rid, f"{proto}/{port} is not covered by any importable object"))
    return errors


def research_port_rows():
    rows = []
    for name in ("microsoft", "core_network", "data_messaging", "cloudnative_ops", "remote_security"):
        for item in read(ROOT / "research" / f"{name}.json"):
            if item.get("kind", "port") == "port":
                rows.append((item["id"], item.get("ports", [])))
    return rows
def canon_rows(rows):
    return sorted(json.dumps({k: v for k, v in r.items() if v is not None}, sort_keys=True) for r in rows or [])


def check_vendor_services(services, vendor, rg):
    """Illumio's built-ins ship exactly as research/vendor_services.json has them (name, description, ports, values),
    once each and in the main import file; a catalog-assigned value sits on a catalog object, or on a built-in listed in
    risk_groups.json 'vendor_receives' that has no value of its own."""
    errors = []
    want = {v["name"]: v for v in vendor.get("services", [])}
    receives = rg.get("vendor_receives", {})
    catalog_tags = rg.get("ransomware_risk", {})
    seen = {}
    for s in services:
        n = s.get("name")
        if s.get("vendor_builtin"):
            if n not in want:
                errors.append(("vendor_services", n, "marked as a built-in but not in vendor_services.json")); continue
            if n in seen:
                errors.append(("vendor_services", n, "shipped twice")); continue
            seen[n] = s
            v = want[n]
            if s.get("ship") != "core" or s.get("optional"):
                errors.append(("vendor_services", n, "built-ins ship in the main import file"))
            if s.get("description") != v["description"]:
                errors.append(("vendor_services", n, "description differs from the built-in"))
            if canon_rows(s.get("service_ports")) != canon_rows(v["service_ports"]):
                errors.append(("vendor_services", n, "ports differ from the built-in"))
            got = (s.get("risk_details") or {}).get("ransomware")
            own = (v.get("risk_details") or {}).get("ransomware")
            if n in receives:
                if own is not None:
                    errors.append(("vendor_tag", n, "vendor_receives names a built-in that has its own value"))
                elif got != receives[n].get("ransomware"):
                    errors.append(("vendor_tag", n, "value differs from vendor_receives"))
            elif got != own:
                errors.append(("vendor_services", n, f"ransomware value {got} differs from the built-in {own}"))
        elif n in want:
            errors.append(("vendor_services", n, "a catalog object uses a built-in's name"))
        elif (s.get("risk_details") or {}).get("ransomware") and s.get("kind") == "port" and n not in catalog_tags:
            errors.append(("vendor_tag", n, "catalog object carries a value not listed in risk_groups.json ransomware_risk"))
    for n in sorted(set(want) - set(seen)):
        errors.append(("vendor_services", n, "built-in is not shipped"))
    for n in sorted(set(catalog_tags) & set(want)):
        errors.append(("vendor_tag", n, "ransomware_risk tags a built-in; use vendor_receives"))
    return errors


# Range objects: exact rows and ship.
GOLDEN_RANGES = {
    "ms-rpc-dynamic-high": ([{"proto": 6, "port": 49152, "to_port": 65535}], "core"),
    "ms-rpc-dynamic-legacy": ([{"proto": 6, "port": 1025, "to_port": 5000}], "module"),
}


# Ports deliberately left without an object (research/curation.json 'unnamed'): no product dominates them.
GOLDEN_UNNAMED = {(6, 50000), (6, 9100), (6, 8888)}  # TCP 8000 is the built-in S-SPLUNK-WEB (the vendor object wins)


def check_golden(services, owners=GOLDEN_OWNERS, ranges=GOLDEN_RANGES, unnamed=GOLDEN_UNNAMED):
    errors = []
    cover = {}
    for item in services:
        if item.get("kind") != "port" or item.get("ship") not in {"core", "module"}:
            continue
        for row in item.get("service_ports", []):
            if not isinstance(row.get("port"), int):
                cover.setdefault((row.get("proto"), None), []).append(item)
                continue
            if is_range_row(row):
                continue
            for q in range(row["port"], row.get("to_port", row["port"]) + 1):
                cover.setdefault((row["proto"], q), []).append(item)
    for key in sorted(unnamed):
        if cover.get(key):
            errors.append(("golden_unnamed", f"{key[0]}/{key[1]}", f"expected no object, got {[g.get('name') for g in cover[key]]}"))
    for key, expected in owners.items():
        got = cover.get(key, [])
        if len(got) != 1:
            errors.append(("golden_owner", f"{key[0]}/{key[1]}", f"expected one owner ({expected}), got {[g.get('name') for g in got]}"))
            continue
        item = got[0]
        if expected != item.get("name") and expected not in item.get("research_ids", []):
            errors.append(("golden_owner", f"{key[0]}/{key[1]}", f"owner {item.get('name')} does not carry {expected}"))
    for rid, (rows, ship) in ranges.items():
        hits = [s for s in services if rid in s.get("research_ids", [])]
        if len(hits) != 1:
            errors.append(("golden_range", rid, f"expected one object, got {len(hits)}"))
        elif hits[0].get("service_ports") != rows or hits[0].get("ship") != ship:
            errors.append(("golden_range", rid, f"got {hits[0].get('service_ports')} ship={hits[0].get('ship')}"))
    return errors


def contains_marker(value):
    if isinstance(value, str):
        return "<" in value or ">" in value
    if isinstance(value, dict):
        return any(contains_marker(k) or contains_marker(v) for k, v in value.items())
    if isinstance(value, list):
        return any(contains_marker(v) for v in value)
    return False


def self_test() -> int:
    base_service = {"id":"SVC-BASE", "name":"SVC-BASE", "module":"core-network", "ship":"core", "kind":"port",
                    "service_ports":[{"proto":6,"port":22}], "description":"SSH [ops-catalog v1]", "sources":[], "confidence":"high", "range_required":False}
    base_ip = {"id":"IPL-BASE", "name":"IPL-BASE", "module":"core-network", "ship":"core", "ip_ranges":[{"from_ip":"10.0.0.0/8"}], "fqdns":[], "description":"base [ops-catalog v1]"}
    base_template = [{"illumio_security_templates":[{"name":"OPS core-network","version":1,"os_family":"All","dependencies":[],"icon":"OC","compatible_pce_versions":[],"updated_at":"2026-11-29T00:00:00Z","services":[{"key":"SVC-1","name":"SVC-BASE","description":"x","service_ports":[{"proto":6,"port":22}]}],"rule_sets":[],"labels":[],"label_groups":[],"ip_lists":[]}]}]

    cases = []
    def add(code, mutation, label=None):
        s=json.loads(json.dumps([base_service])); ip=json.loads(json.dumps([base_ip])); t=json.loads(json.dumps(base_template))
        mutation(s,ip,t)
        cases.append((label or code, code, s,ip,t))
    add("name_format",lambda s,i,t:s[0].update(name="not valid"))
    add("name_length",lambda s,i,t:s[0].update(name="SVC-"+"A"*50))
    add("name_unique",lambda s,i,t:i[0].update(name="SVC-BASE"))
    add("description_length",lambda s,i,t:s[0].update(description="x"*256))
    add("description_marker",lambda s,i,t:s[0].update(description="missing marker"))
    add("kind_exactly_one",lambda s,i,t:s[0].pop("service_ports"))
    add("port_bounds",lambda s,i,t:s[0]["service_ports"][0].update(port=65536))
    add("to_port_order",lambda s,i,t:s[0]["service_ports"][0].update(to_port=22))
    add("proto_valid",lambda s,i,t:s[0]["service_ports"][0].update(proto=256))
    def bad_process(s,i,t):
        s[0].pop("service_ports");s[0]["kind"]="proc-win";s[0]["windows_services"]=[{"proto":6,"port":445,"process_name":"C:/Windows/svchost.exe"}]
    add("process_basename",bad_process)
    add("ip_fqdn_mixing",lambda s,i,t:i[0].update(fqdns=[{"fqdn":"example.org"}]))
    add("cidr_valid",lambda s,i,t:i[0].update(ip_ranges=[{"from_ip":"300.0.0.0/8"}]))
    add("exclusion_contained",lambda s,i,t:i[0].update(ip_ranges=[{"from_ip":"10.0.0.0/8"},{"from_ip":"192.168.0.0/16","exclusion":True}]))
    add("template_outer_shape",lambda s,i,t:t.append({}))
    add("template_shape",lambda s,i,t:t[0]["illumio_security_templates"][0].pop("labels"))
    add("template_entry_fields",lambda s,i,t:t[0]["illumio_security_templates"][0]["services"][0].pop("name"))
    add("template_key_string",lambda s,i,t:t[0]["illumio_security_templates"][0]["services"][0].update(key=123))
    add("template_service_payload",lambda s,i,t:t[0]["illumio_security_templates"][0]["services"][0].pop("service_ports"))
    def dup_key(s,i,t):
        t[0]["illumio_security_templates"][0]["ip_lists"]=[{"key":"SVC-1","name":"IPL-X","description":"x","ip_ranges":[]}]
    add("template_key_unique",dup_key)
    add("template_ip_payload",lambda s,i,t:t[0]["illumio_security_templates"][0].update(ip_lists=[{"key":"IP-1","name":"IPL-X","description":"x"}]))
    add("template_ip_fqdn",lambda s,i,t:t[0]["illumio_security_templates"][0].update(ip_lists=[{"key":"IP-1","name":"IPL-X","description":"x","ip_ranges":[{"from_ip":"10.0.0.0/8"}],"fqdns":[{"fqdn":"example.org"}]}]))
    add("template_ip_host_prefix",lambda s,i,t:t[0]["illumio_security_templates"][0].update(ip_lists=[{"key":"IP-1","name":"IPL-X","description":"x","ip_ranges":[{"from_ip":"::1/128"}]}]))
    add("template_egress",lambda s,i,t:t[0]["illumio_security_templates"][0]["services"][0].update(windows_egress_services=[{"process_name":"x.exe"}]))
    def bad_egress(s,i,t):
        s.append({"id":"PROC-WIN-OUT-X","name":"PROC-WIN-OUT-X","module":"proc-windows-outbound","ship":"module","kind":"proc-win-egress",
                  "windows_egress_services":[{"process_name":"x.exe","port":80}],"description":"x [ops-catalog v1]"})
    add("egress_process_only",bad_egress)
    add("template_dup_port",lambda s,i,t:t[0]["illumio_security_templates"][0]["services"][0].update(service_ports=[{"proto":6,"port":22},{"proto":6,"port":22}]))
    add("template_marker",lambda s,i,t:s[0].update(description="template <Instance> [ops-catalog v1]"))
    def overlapping(s,i,t):
        s.append({"id":"SVC-OTHER","name":"SVC-OTHER","module":"database-ext","ship":"module","kind":"port","service_ports":[{"proto":6,"port":22}],"description":"other [ops-catalog v1]"})
    add("port_ownership",overlapping)
    def duplicate_set(s,i,t):
        s.append({"id":"SVC-OTHER","name":"SVC-OTHER","module":"database-ext","ship":"module","kind":"port","service_ports":[{"proto":6,"port":22}],"description":"other [ops-catalog v1]"})
    add("duplicate_port_set",duplicate_set)
    def missing_core(s,i,t):
        s[0]["ship"]="module"
    add("core_modules",missing_core)
    def unflagged_range(s,i,t):
        s[0]["service_ports"].append({"proto":6,"port":1025,"to_port":5000})
    add("range_flag",unflagged_range)
    def needs_range(s,i,t):
        s.append({"id":"SVC-R","name":"SVC-R","module":"windows-ad","ship":"core","kind":"port","range_required":True,"service_ports":[{"proto":6,"port":49152,"to_port":65535}],"description":"r [ops-catalog v1]"})
        s[0]["description"]="SSH; also needs SVC-R [ops-catalog v1]"
    add("also_needs_range",needs_range)
    add("also_needs_exists",lambda s,i,t:s[0].update(description="SSH; also needs SVC-NOPE [ops-catalog v1]"))
    add("proc_target_exists",lambda s,i,t:s[0].update(description="SSH; process-qualified view of SVC-NOPE [ops-catalog v1]"))
    def range_overlap_ok(s,i,t):
        # A flagged range covering a discrete port is NOT an ownership violation; inject a real one too.
        s.append({"id":"SVC-R","name":"SVC-R","module":"windows-ad","ship":"core","kind":"port","range_required":True,"service_ports":[{"proto":6,"port":1,"to_port":1000}],"description":"r [ops-catalog v1]"})
        s.append({"id":"SVC-O","name":"SVC-O","module":"devops","ship":"module","kind":"port","service_ports":[{"proto":6,"port":22},{"proto":6,"port":23}],"description":"o [ops-catalog v1]"})
    add("port_ownership",range_overlap_ok,"port_ownership_beside_range")
    failed=[]
    for label, expected, s,ip,t in cases:
        found={code for code,_,_ in validate_data(s,ip,t)}
        if expected not in found:
            failed.append((label,expected,sorted(found)))
    # Negative control: a flagged range over a discrete port alone must not raise port_ownership.
    s=[dict(base_service), {"id":"SVC-R","name":"SVC-R","module":"windows-ad","ship":"core","kind":"port","range_required":True,"service_ports":[{"proto":6,"port":1,"to_port":1000}],"description":"r [ops-catalog v1]"}]
    if any(code=="port_ownership" for code,_,_ in validate_data(s,[base_ip],base_template)):
        failed.append(("range_exempt","no port_ownership",["port_ownership"]))
    # A built-in owns its ports like any object: a catalog object on the same port is an ownership violation.
    s=[dict(base_service), dict(base_service, id="S-V", name="S-V.X", vendor_builtin=True, description="vendor text",
                                service_ports=[{"proto":6,"port":22},{"proto":17,"port":22}])]
    found={code for code,_,_ in validate_data(s,[base_ip],base_template)}
    if "port_ownership" not in found: failed.append(("vendor_owns_ports","port_ownership",sorted(found)))
    if found & {"name_format","description_marker"}: failed.append(("vendor_verbatim_exempt","no name/marker error",sorted(found)))
    cases.append(None); cases.append(None)
    # Golden checker: wrong owner, two owners, broken range.
    gs=[dict(base_service, research_ids=["telnet"])]
    if not check_golden(gs, {(6,22):"ssh"}, {}): failed.append(("golden_wrong_owner","golden_owner",[]))
    gs=[dict(base_service, research_ids=["ssh"]), dict(base_service, name="SVC-B", research_ids=["x"])]
    if not check_golden(gs, {(6,22):"ssh"}, {}): failed.append(("golden_two_owners","golden_owner",[]))
    gs=[dict(base_service, research_ids=["rr"], range_required=True, service_ports=[{"proto":6,"port":1025,"to_port":1079},{"proto":6,"port":1081,"to_port":5000}])]
    if not check_golden(gs, {}, {"rr":([{"proto":6,"port":1025,"to_port":5000}],"core")}): failed.append(("golden_holed_range","golden_range",[]))
    if check_golden([dict(base_service, research_ids=["ssh"])], {(6,22):"ssh"}, {}): failed.append(("golden_clean","no error",["golden"]))
    # Coverage: an uncovered research port fails, an excluded one does not, a covered one does not.
    if not check_coverage([base_service], [("x", [{"proto":"tcp","port":23}])], {}): failed.append(("coverage_missing","coverage",[]))
    if check_coverage([base_service], [("x", [{"proto":"tcp","port":23}])], {"x":"why"}): failed.append(("coverage_excluded","no error",["coverage"]))
    if check_coverage([base_service], [("x", [{"proto":"tcp","port":22}])], {}): failed.append(("coverage_covered","no error",["coverage"]))
    # Curation: a port left unnamed on purpose is not a coverage gap, and must stay without an object.
    if check_coverage([base_service], [("x", [{"proto":"tcp","port":23}])], {}, {(6, 23)}): failed.append(("coverage_unnamed","no error",["coverage"]))
    if not check_golden([dict(base_service, research_ids=["ssh"])], {}, {}, {(6, 22)}): failed.append(("golden_unnamed","golden_unnamed",[]))
    cases += [None]*10
    # AD rule module: each injected defect must raise its code; the clean fixture must raise nothing.
    rs_svc = [dict(base_service), dict(base_service, name="PROC-WIN-OUT-X", kind="proc-win-egress", ship="module")]
    rs_base = {"labels":[{"key":"role","value":"TPL-AD-DC"}],
               "ip_lists":[{"name":"IPL-TPL-X","description":"x [ops-catalog v1]","ip_ranges":[{"from_ip":"192.0.2.0/24"}]}],
               "rule_sets":[{"name":"RS-X","description":"x [ops-catalog v1]","enabled":False,
                             "rules":[{"description":"r","consumers":[{"actors":"ams"},{"ip_list":"IPL-TPL-X"}],"providers":[{"label":"TPL-AD-DC"}],
                                       "ingress_services":["SVC-BASE"],"egress_services":["PROC-WIN-OUT-X"]}]}]}
    if validate_rules(rs_base, rs_svc, [base_ip]): failed.append(("rules_clean","no error",[c for c,_,_ in validate_rules(rs_base, rs_svc, [base_ip])]))
    rule_cases = [
        ("rules_label_tpl", lambda r: r["labels"].append({"key":"role","value":"AD-DC"})),
        ("rules_disabled", lambda r: r["rule_sets"][0].update(enabled=True)),
        ("rules_ref_exists", lambda r: r["rule_sets"][0]["rules"][0]["ingress_services"].append("SVC-NOPE")),
        ("rules_ref_exists", lambda r: r["rule_sets"][0]["rules"][0]["providers"].append({"label":"TPL-UNDECLARED"})),
        ("rules_egress_kind", lambda r: r["rule_sets"][0]["rules"][0]["egress_services"].append("SVC-BASE")),
        ("rules_egress_kind", lambda r: r["rule_sets"][0]["rules"][0]["ingress_services"].append("PROC-WIN-OUT-X")),
        ("rules_iplist_placeholder", lambda r: r["ip_lists"][0].update(ip_ranges=[{"from_ip":"10.0.0.0/8"}])),
        ("rules_name", lambda r: r["rule_sets"][0].update(description="no marker")),
    ]
    for code, mut in rule_cases:
        r = json.loads(json.dumps(rs_base)); mut(r)
        found = {c for c,_,_ in validate_rules(r, rs_svc, [base_ip])}
        if code not in found: failed.append(("rules:"+code, code, sorted(found)))
        cases.append(None)
    # A shipped rule may not depend on an object that sits in an optional import file.
    if "rules_ref_optional" not in {c for c,_,_ in validate_rules(rs_base, [dict(rs_svc[0], optional="ranges"), rs_svc[1]], [base_ip])}:
        failed.append(("rules:rules_ref_optional","rules_ref_optional",[]))
    cases.append(None)
    # Same for an IP list in the optional file.
    rs_ip = json.loads(json.dumps(rs_base)); rs_ip["rule_sets"][0]["rules"][0]["consumers"].append({"ip_list": "IPL-BASE"})
    if "rules_ref_optional" not in {c for c,_,_ in validate_rules(rs_ip, rs_svc, [dict(base_ip, optional="niche")])}:
        failed.append(("rules:rules_ref_optional_iplist","rules_ref_optional",[]))
    if {c for c,_,_ in validate_rules(rs_ip, rs_svc, [base_ip])}:
        failed.append(("rules:iplist_clean_fixture","clean",[]))
    cases.append(None)
    # Risk metadata and bundles: clean fixture passes, each injected defect raises its code.
    rk = {"ransomware": {"category": "admin", "severity": "medium", "os_platforms": ["linux"]}}
    g_base = [dict(base_service, risk_details=rk),
              dict(base_service, id="SVC-T", name="SVC-T", service_ports=[{"proto":6,"port":23}], ship="module", module="devops"),
              dict(base_service, id="S-GRP-X", name="S-GRP-X", kind="group", ship="module", module="risk-groups",
                   members=["SVC-BASE", "SVC-T"], service_ports=[{"proto":6,"port":22},{"proto":6,"port":23}])]
    g_base[2].pop("risk_details", None)
    if validate_risk(g_base): failed.append(("risk_clean","no error",[c for c,_,_ in validate_risk(g_base)]))
    def gcase(code, mut):
        g = json.loads(json.dumps(g_base)); mut(g)
        found = {c for c,_,_ in validate_risk(g)}
        if code not in found: failed.append(("risk:"+code, code, sorted(found)))
        cases.append(None)
    gcase("risk_values", lambda g: g[0]["risk_details"]["ransomware"].update(severity="urgent"))
    gcase("risk_values", lambda g: g[0]["risk_details"]["ransomware"].update(os_platforms=[]))
    gcase("risk_kind", lambda g: g[2].update(risk_details=rk))
    gcase("risk_range", lambda g: g[0]["service_ports"].append({"proto":17,"port":40000,"to_port":40010}))
    # A vendor-valued object may hold the vendor's own small range (S-NETBIOS udp 137-138): no risk_range.
    gv = json.loads(json.dumps(g_base)); gv[0]["service_ports"].append({"proto":17,"port":137,"to_port":138})
    gv[0]["vendor_builtin"] = True
    if any(c == "risk_range" for c,_,_ in validate_risk(gv)):
        failed.append(("risk_range_vendor_exempt","no risk_range",["risk_range"]))
    cases.append(None)
    crit = {"category":"admin","severity":"critical","os_platforms":["windows"]}
    low = {"category":"legacy","severity":"low","os_platforms":["linux"]}
    vdoc = {"services":[{"name":"S-RDP","description":"Remote Desktop Protocol","service_ports":[{"proto":6,"port":3389},{"proto":17,"port":3389}],
                         "risk_details":{"ransomware":crit}},
                        {"name":"S-IMAP","description":"IMAP","service_ports":[{"proto":6,"port":143}]}]}
    vrg = {"ransomware_risk":{"S-X":{"ransomware":low}}, "vendor_receives":{"S-IMAP":{"ransomware":low}}}
    vs = [{"name":"S-RDP","ship":"core","kind":"port","vendor_builtin":True,"description":"Remote Desktop Protocol",
           "service_ports":[{"proto":17,"port":3389},{"proto":6,"port":3389}],"risk_details":{"ransomware":crit}},
          {"name":"S-IMAP","ship":"core","kind":"port","vendor_builtin":True,"description":"IMAP",
           "service_ports":[{"proto":6,"port":143}],"risk_details":{"ransomware":low}},
          {"name":"S-X","ship":"core","kind":"port","service_ports":[{"proto":6,"port":9}],"risk_details":{"ransomware":low}}]
    if check_vendor_services(vs, vdoc, vrg): failed.append(("vendor_clean","no error",[m for _,_,m in check_vendor_services(vs, vdoc, vrg)]))
    def vcase(tag, code, mut):
        x = json.loads(json.dumps(vs)); mut(x)
        if not any(c == code for c,_,_ in check_vendor_services(x, vdoc, vrg)): failed.append(("vendor:"+tag, code, []))
        cases.append(None)
    vcase("missing_proto", "vendor_services", lambda x: x[0]["service_ports"].pop())
    vcase("description", "vendor_services", lambda x: x[0].update(description="Remote Desktop"))
    vcase("severity", "vendor_services", lambda x: x[0]["risk_details"]["ransomware"].update(severity="high"))
    vcase("not_shipped", "vendor_services", lambda x: x.pop(0))
    vcase("optional", "vendor_services", lambda x: x[0].update(optional="niche"))
    vcase("name_taken", "vendor_services", lambda x: x[2].update(name="S-RDP"))
    vcase("receiver_value", "vendor_tag", lambda x: x[1]["risk_details"]["ransomware"].update(severity="high"))
    vcase("unlisted_catalog_tag", "vendor_tag", lambda x: x[2].update(name="S-Y"))

    gcase("group_name", lambda g: g[2].update(name="SVC-X-BUNDLE"))
    gcase("group_member", lambda g: g[2]["members"].append("SVC-NOPE"))
    gcase("group_union", lambda g: g[2]["service_ports"].append({"proto":6,"port":24}))
    gcase("group_union", lambda g: g[2]["service_ports"].pop())
    gcase("group_union", lambda g: g[2]["service_ports"].append({"proto":6,"port":22}))
    gcase("group_forbidden", lambda g: (g[1].update(name="S-HTTP"), g[2].update(members=["SVC-BASE","S-HTTP"])))
    def wide(g):
        g[1]["service_ports"] = [{"proto":6,"port":1025,"to_port":5000}]; g[2]["service_ports"] = [{"proto":6,"port":22},{"proto":6,"port":1025,"to_port":5000}]
    gcase("group_range", wide)
    # Severity bundle: SVC-BASE is tagged medium and SVC-T is untagged, so neither name below may hold both.
    gcase("group_severity", lambda g: g[2].update(name="S-GRP-RANSOMWARE-MEDIUM"))
    gcase("group_severity", lambda g: (g[2].update(name="S-GRP-RANSOMWARE-HIGH", members=["SVC-BASE"]),
                                       g[2].update(service_ports=[{"proto":6,"port":22}])))
    # A direction-marked object (risk_bundle False) keeps its value but may not sit in a severity bundle.
    def medium_only(g):
        g[2].update(name="S-GRP-RANSOMWARE-MEDIUM", members=["SVC-BASE"], service_ports=[{"proto":6,"port":22}])
    gm = json.loads(json.dumps(g_base)); medium_only(gm)
    if any(c == "group_severity" for c,_,_ in validate_risk(gm)):
        failed.append(("group_severity_clean","no error",["group_severity"]))
    gcase("group_severity", lambda g: (medium_only(g), g[0].update(risk_bundle=False)))
    if failed:
        for item in failed: print(f"FAIL self-test {item[0]}: expected {item[1]}, got {item[2]}",file=sys.stderr)
        print(f"self-test failed: {len(failed)}/{len(cases)} injected defects escaped",file=sys.stderr)
        return 1
    print(f"self-test passed: {len(cases)} injected defects caught")
    return 0


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        return self_test()
    try:
        services = read(BUILD / "catalog_services.json")
        iplists = read(BUILD / "catalog_iplists.json")
        templates = read(BUILD / "templates" / "ops-catalog-segmentation-templates.json")
        rules = read(BUILD / "catalog_rules.json")
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR cannot read generated catalog: {exc}", file=sys.stderr)
        return 1
    errors = (validate_data(services, iplists, templates) + check_golden(services) + check_coverage(services, research_port_rows())
              + validate_rules(rules, services, iplists)
              + check_vendor_services(services, read(ROOT / "research" / "vendor_services.json"),
                                      read(ROOT / "research" / "risk_groups.json")))
    if errors:
        for code, where, message in errors:
            print(f"FAIL [{code}] {where}: {message}", file=sys.stderr)
        print(f"validation failed: {len(errors)} error(s)", file=sys.stderr)
        return 1
    print(f"validation passed: services={len(services)} iplists={len(iplists)} templates={len(templates[0]['illumio_security_templates'])} "
          f"rule_sets={len(rules['rule_sets'])} rules={sum(len(r['rules']) for r in rules['rule_sets'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
