#!/usr/bin/env python3
"""OPS service catalog -> PCE via REST (Python 3.8+, standard library only).

Default is a read-only plan. Nothing is written unless --apply is given.

  Connection: --config ops-catalog.ini (see ops-catalog.ini.example); anything missing is asked
  interactively (the API secret is typed without echo). With no --config everything is asked.

What --apply does, in order:
  1. Initial deployment only (no object on the PCE carries external_data_set=ops-catalog):
     delete built-in services/IP lists (external_data_set com.illumio.ilo_defaults) and
     vendor Segmentation Template objects (illumio_segmentation_templates, not ours).
     System objects (All Services, Any IP list) and anything referenced by policy are kept and reported.
     Every other existing object is kept.
  2. Create each catalog object whose name does not exist yet. Same-name objects that are not ours are
     reported and never touched. Ours with different content are reported; only with --update are services
     rewritten (PUT) to the catalog content, e.g. to add ransomware risk_details after a catalog upgrade.
     IP lists are never rewritten: customers edit them (placeholders, pce_csv.py ipl-import).
  3. AD rule module (catalog_rules.json): TPL- placeholder labels, then rulesets created DISABLED.
     An existing ruleset of ours is skipped whole (never appended to); a ruleset whose service, IP list
     or label is a same-name object that is not ours is skipped and reported.
Services, IP lists and rulesets land in Draft; nothing is provisioned. Labels are not versioned:
the TPL- labels exist as soon as they are created (harmless: no workload carries them).
"""
import argparse, base64, configparser, datetime, getpass, json, os, re, stat, ssl, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

MARK = "ops-catalog"
BUILTIN_SET = "com.illumio.ilo_defaults"
TEMPLATE_SET = "illumio_segmentation_templates"
SYSTEM = {"services": {"All Services"}, "ip_lists": {"Any (0.0.0.0/0 and ::/0)"}}
SHIP = {"core", "module", "manual"}
WRITES_PER_MIN = 400          # documented limit is 500 requests/min per API key
ROOT = Path(__file__).resolve().parent.parent


class PCE:
    def __init__(self, url, org, key, secret, insecure, ca_file=None):
        self.base = url.rstrip("/") + "/api/v2"
        self.org = f"/orgs/{org}"
        self.auth = "Basic " + base64.b64encode(f"{key}:{secret}".encode()).decode()
        self.ctx = ssl.create_default_context(cafile=ca_file)
        if insecure:
            self.ctx.check_hostname = False
            self.ctx.verify_mode = ssl.CERT_NONE
        self.last = 0.0
        self.calls = 0

    def req(self, method, path, body=None):
        url = self.base + (path if path.startswith("/orgs/") else self.org + path)
        for attempt in range(8):
            wait = self.last + 60.0 / WRITES_PER_MIN - time.time()
            if wait > 0:
                time.sleep(wait)
            self.last = time.time()
            self.calls += 1
            r = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                       headers={"Authorization": self.auth, "Accept": "application/json",
                                                "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(r, context=self.ctx, timeout=300) as resp:
                    raw, st, hdr = resp.read(), resp.status, resp.headers
            except urllib.error.HTTPError as e:
                raw, st, hdr = e.read(), e.code, e.headers
            except (urllib.error.URLError, OSError) as e:
                raise SystemExit(f"無法連線 PCE（{self.base}）：{getattr(e, 'reason', e)}")
            if st == 429:
                ra = hdr.get("Retry-After")
                time.sleep(int(ra) if ra and ra.isdigit() else 60)
                continue
            try:
                data = json.loads(raw) if raw else None
            except ValueError:
                data = raw.decode(errors="replace")[:500]
            return st, data, hdr
        return 429, "still rate-limited after 8 attempts", {}

    def get_all(self, path, optional=False):
        sep = "&" if "?" in path else "?"
        st, data, hdr = self.req("GET", f"{path}{sep}max_results=100000")
        if optional and st in (400, 404, 406):
            return None
        if st != 200 or not isinstance(data, list):
            raise SystemExit(f"GET {path} failed: {st} {clip(data)}")
        total = hdr.get("X-Total-Count")
        if total is not None and int(total) > len(data):
            raise SystemExit(f"GET {path} returned {len(data)} of {total}; refusing to plan on a truncated listing")
        return data


def clip(data, n=300):
    s = str(data)
    return s if len(s) <= n else s[:n] + f"…（已截斷，共 {len(s)} 字）"


def obj_id(href):
    m = re.search(r"/(services|ip_lists)/(\d+)$", href or "")
    return (m.group(1), m.group(2)) if m else None


def referenced_ids(pce):
    """(kind, id) of every service / IP list referenced by policy in draft or active."""
    refs, sources = {}, {}
    def walk(node, where):
        if isinstance(node, dict):
            h = node.get("href")
            k = obj_id(h) if isinstance(h, str) else None
            if k:
                refs.setdefault(k, set()).add(where)
            for v in node.values():
                walk(v, where)
        elif isinstance(node, list):
            for v in node:
                walk(v, where)
    for pv in ("draft", "active"):
        for coll in ("rule_sets", "deny_rules", "enforcement_boundaries", "virtual_services"):
            items = pce.get_all(f"/sec_policy/{pv}/{coll}", optional=coll != "rule_sets")
            sources[f"{pv}/{coll}"] = None if items is None else len(items)
            for it in items or []:
                walk(it, f"{pv} {coll[:-1]} '{it.get('name') or it.get('href')}'")
    return refs, sources


def norm_ports(rows, keys):
    return sorted(json.dumps({k: r[k] for k in keys if r.get(k) not in (None, "", False)}, sort_keys=True) for r in rows or [])


def risk(o):
    r = (o.get("risk_details") or {}).get("ransomware") or None
    return r and dict(r, os_platforms=sorted(r.get("os_platforms") or []))


def same_content(kind, want, got):
    if (got.get("description") or "") != want["description"]:
        return "description"
    if kind == "services":
        sp = ("proto", "port", "to_port", "icmp_type", "icmp_code")
        ws = sp + ("process_name", "service_name")
        if norm_ports(got.get("service_ports"), sp) != norm_ports(want.get("service_ports"), sp):
            return "service_ports"
        if norm_ports(got.get("windows_services"), ws) != norm_ports(want.get("windows_services"), ws):
            return "windows_services"
        if norm_ports(got.get("windows_egress_services"), ("process_name",)) != norm_ports(want.get("windows_egress_services"), ("process_name",)):
            return "windows_egress_services"
        # Compared only where the catalog sets it: PCE cannot clear the value (PUT ransomware:null -> 406, lab test, PCE 26.2.20).
        if want.get("risk_details") and risk(got) != risk(want):
            return "risk_details"
    else:
        if norm_ports(got.get("ip_ranges"), ("from_ip", "to_ip", "exclusion")) != norm_ports(want.get("ip_ranges"), ("from_ip", "to_ip", "exclusion")):
            return "ip_ranges"
        if sorted(f["fqdn"] for f in got.get("fqdns") or []) != sorted(f["fqdn"] for f in want.get("fqdns") or []):
            return "fqdns"
    return None


def catalog(build):
    out = {"services": [], "ip_lists": [], "labels": [], "rule_sets": []}
    for r in json.load(open(build / "catalog_services.json", encoding="utf-8")):
        if r["ship"] in SHIP:
            b = {"name": r["name"], "description": r["description"]}
            for f in ("windows_egress_services", "windows_services", "service_ports"):
                if f in r:
                    b[f] = r[f]
                    break
            if r.get("risk_details"):
                b["risk_details"] = r["risk_details"]
            out["services"].append(b)
    for r in json.load(open(build / "catalog_iplists.json", encoding="utf-8")):
        if r["ship"] in SHIP:
            b = {"name": r["name"], "description": r["description"], "ip_ranges": r.get("ip_ranges") or []}
            if r.get("fqdns"):
                b["fqdns"] = r["fqdns"]
            out["ip_lists"].append(b)
    rules = build / "catalog_rules.json"
    if rules.is_file():
        r = json.load(open(rules, encoding="utf-8"))
        out["ip_lists"] += [{"name": i["name"], "description": i["description"], "ip_ranges": i["ip_ranges"]} for i in r["ip_lists"]]
        out["labels"] = r["labels"]
        out["rule_sets"] = r["rule_sets"]
    return out


def plan(pce, cat, allow_delete, force_initial=False):
    existing = {k: pce.get_all(f"/sec_policy/draft/{k}") for k in ("services", "ip_lists")}
    initial = force_initial or not any(o.get("external_data_set") == MARK for k in existing for o in existing[k])
    refs, ref_sources = referenced_ids(pce)
    want_names = {k: {o["name"] for o in cat[k]} for k in ("services", "ip_lists")}
    p = {"initial": initial, "delete": [], "keep_referenced": [], "keep_system": [], "keep_other": 0,
         "create": [], "exists_same": [], "exists_differs": [], "update": [], "conflict": [], "ref_sources": ref_sources,
         "pending_delete_skipped": []}
    gone = set()
    for kind in ("services", "ip_lists"):
        for o in existing[kind]:
            ds = o.get("external_data_set")
            if o.get("update_type") == "delete":
                p["pending_delete_skipped"].append((kind, o["name"]))
                gone.add((kind, o["name"]))
                continue
            builtin = ds == BUILTIN_SET or (ds == TEMPLATE_SET and o["name"] not in want_names[kind])
            if o["name"] in SYSTEM[kind]:
                p["keep_system"].append((kind, o["name"]))
            elif builtin and initial and allow_delete:
                k = obj_id(o["href"])
                if k in refs:
                    p["keep_referenced"].append((kind, o["name"], sorted(refs[k])))
                else:
                    p["delete"].append((kind, o["name"], o["href"]))
                    gone.add((kind, o["name"]))
            else:
                p["keep_other"] += ds != MARK
    by_name = {}
    for kind in existing:
        for o in existing[kind]:
            if (kind, o["name"]) not in gone:
                by_name.setdefault((kind, o["name"]), []).append(o)
    for kind in ("services", "ip_lists"):
        for w in cat[kind]:
            found = by_name.get((kind, w["name"]))
            if not found:
                p["create"].append((kind, w))
                continue
            ours = [o for o in found if o.get("external_data_set") == MARK]
            if ours:
                diff = same_content(kind, w, ours[0])
                (p["exists_differs"] if diff else p["exists_same"]).append((kind, w["name"]) + ((diff,) if diff else ()))
                if diff and kind == "services":  # IP lists are meant to be edited by the customer: never rewritten
                    p["update"].append((kind, w, ours[0]["href"]))
            else:
                p["conflict"].append((kind, w["name"], found[0].get("external_data_set")))
    # Labels and rulesets never take part in initial-deployment detection or deletion.
    p["hrefs"] = {(k, o["name"]): o["href"] for k in existing for o in existing[k]
                  if o.get("external_data_set") == MARK and (k, o["name"]) not in gone}
    blocked_names = {(x[0], x[1]) for x in p["conflict"]}
    labels = pce.get_all("/labels")
    for lb in cat["labels"]:
        found = [o for o in labels if o.get("key") == lb["key"] and o.get("value") == lb["value"]]
        if not found:
            p["create"].append(("labels", lb))
        elif found[0].get("external_data_set") == MARK:
            p["exists_same"].append(("labels", lb["value"]))
            p["hrefs"][("labels", lb["value"])] = found[0]["href"]
        else:
            p["conflict"].append(("labels", lb["value"], found[0].get("external_data_set")))
            blocked_names.add(("labels", lb["value"]))
    if cat["rule_sets"]:
        rsets = {o["name"]: o for o in pce.get_all("/sec_policy/draft/rule_sets") if o.get("update_type") != "delete"}
        p["rule_blocked"] = []
        for rs in cat["rule_sets"]:
            o = rsets.get(rs["name"])
            if o and o.get("external_data_set") == MARK:
                p["exists_same"].append(("rule_sets", rs["name"]))
                continue
            if o:
                p["conflict"].append(("rule_sets", rs["name"], o.get("external_data_set")))
                continue
            bad = sorted({f"{k} {n}" for k, n in rule_refs(rs) if (k, n) in blocked_names})
            if bad:
                p["rule_blocked"].append(("rule_sets", rs["name"], bad))
            else:
                p["create"].append(("rule_sets", rs))
    return p


def rule_refs(rs):
    for ru in rs["rules"]:
        for a in ru["consumers"] + ru["providers"]:
            if "label" in a: yield ("labels", a["label"])
            if "ip_list" in a: yield ("ip_lists", a["ip_list"])
        for n in ru["ingress_services"] + ru.get("egress_services", []):
            yield ("services", n)


def ruleset_body(rs, hrefs):
    def actor(a):
        if a.get("actors") == "ams": return {"actors": "ams"}
        if "label" in a: return {"label": {"href": hrefs[("labels", a["label"])]}}
        return {"ip_list": {"href": hrefs[("ip_lists", a["ip_list"])]}}
    rules = [{"description": ru["description"], "enabled": True, "unscoped_consumers": False,
              "resolve_labels_as": {"providers": ["workloads"], "consumers": ["workloads"]},
              "consumers": [actor(a) for a in ru["consumers"]], "providers": [actor(a) for a in ru["providers"]],
              "ingress_services": [{"href": hrefs[("services", n)]} for n in ru["ingress_services"]],
              "egress_services": [{"href": hrefs[("services", n)]} for n in ru.get("egress_services", [])]}
             for ru in rs["rules"]]
    return {"name": rs["name"], "description": rs["description"], "enabled": False, "scopes": [[]],
            "external_data_set": MARK, "external_data_reference": rs["name"], "rules": rules}


def execute(pce, p, update=False):
    res = {"deleted": [], "delete_failed": [], "created": [], "create_failed": [], "updated": [], "update_failed": []}
    for kind, name, href in p["delete"]:
        st, data, _ = pce.req("DELETE", href)
        (res["deleted"] if st in (200, 204) else res["delete_failed"]).append((kind, name) + (() if st in (200, 204) else (st, clip(data))))
    order = {"services": 0, "ip_lists": 0, "labels": 1, "rule_sets": 2}
    for kind, w in sorted(p["create"], key=lambda x: order[x[0]]):
        name = w.get("name") or w["value"]
        if kind == "rule_sets":
            missing = sorted({f"{k} {n}" for k, n in rule_refs(w) if (k, n) not in p["hrefs"]})
            if missing:
                res["create_failed"].append((kind, name, "skipped", "dependencies not created: " + ", ".join(missing)))
                continue
            path, body = "/sec_policy/draft/rule_sets", ruleset_body(w, p["hrefs"])
        elif kind == "labels":
            path, body = "/labels", dict(w, external_data_set=MARK, external_data_reference=f"{w['key']}={w['value']}")
        else:
            path, body = f"/sec_policy/draft/{kind}", dict(w, external_data_set=MARK, external_data_reference=w["name"])
        st, data, _ = pce.req("POST", path, body)
        if st == 201:
            res["created"].append((kind, name))
            p["hrefs"][(kind, name)] = data["href"]
        else:
            res["create_failed"].append((kind, name, st, clip(data)))
    for kind, w, href in (p["update"] if update else []):
        st, data, _ = pce.req("PUT", href, {k: v for k, v in w.items() if k != "name"})
        (res["updated"] if st in (200, 204) else res["update_failed"]).append((kind, w["name"]) + (() if st in (200, 204) else (st, clip(data))))
    return res


def report(p, res, args, pce):
    n = lambda xs, k: sum(1 for x in xs if x[0] == k)
    L = [f"# OPS 服務目錄套用報告", "", f"- 時間：{datetime.datetime.now().isoformat(timespec='seconds')}",
         f"- PCE：{args.pce}（org {args.org}）", f"- 模式：{'寫入（--apply）' if args.apply else '試跑（未寫入任何東西）'}",
         f"- 初次部署：{'是（會刪內建與原廠範本物件）' if p['initial'] else '否（已有 ops-catalog 物件，只新增）'}"
         + ("" if args.allow_delete else "；已用 --no-delete 關閉刪除"),
         f"- 引用掃描來源：{', '.join(f'{k}={v}' for k, v in p['ref_sources'].items())}（None＝此 PCE 無此端點）", ""]
    L += ["## 數量", "", "| 項目 | Services | IP lists | 標籤 | Rulesets |", "|---|---:|---:|---:|---:|"]
    rows = [("刪除（內建／原廠範本）", p["delete"]), ("保留：被政策引用的內建", p["keep_referenced"]),
            ("新增", p["create"]), ("已存在且內容相同", p["exists_same"]), ("已存在但內容不同" + ("（--update：改成目錄內容）" if args.update else "（未加 --update，不改）"), p["exists_differs"]),
            ("名稱衝突（非本目錄物件，跳過）", p["conflict"])]
    rows.append(("相依物件衝突（ruleset 未建立）", p.get("rule_blocked", [])))
    K = ("services", "ip_lists", "labels", "rule_sets")
    L += ["| " + t + " | " + " | ".join(str(n(xs, k)) for k in K) + " |" for t, xs in rows]
    L += [f"| 保留：系統物件 | {n(p['keep_system'], 'services')} | {n(p['keep_system'], 'ip_lists')} | | |",
          f"| 保留：其他既有物件（非本目錄） | {p['keep_other']} 個（合計） | | | |", "",
          "標籤與 ruleset 不參與初次部署判斷，也不會被刪除；ruleset 一律以停用狀態建立。", ""]
    if res:
        L += ["## 執行結果", "", f"- 刪除成功 {len(res['deleted'])}、失敗 {len(res['delete_failed'])}",
              f"- 新增成功 {len(res['created'])}、失敗 {len(res['create_failed'])}",
              f"- 更新成功 {len(res['updated'])}、失敗 {len(res['update_failed'])}" + ("" if args.update else "（未加 --update）"),
              f"- API 呼叫 {pce.calls} 次", ""]
        for t, xs in (("刪除失敗", res["delete_failed"]), ("新增失敗", res["create_failed"]), ("更新失敗", res["update_failed"])):
            if xs:
                L += [f"### {t}", ""] + [f"- {x[0]} `{x[1]}`：{x[2]} {x[3]}" for x in xs] + [""]
    def section(title, xs, fmt):
        if xs:
            L.extend([f"## {title}", ""] + [fmt(x) for x in xs] + [""])
    section("保留：被政策引用的內建物件（改完規則後再人工刪除）", p["keep_referenced"], lambda x: f"- {x[0]} `{x[1]}`：{'；'.join(x[2])}")
    section("名稱衝突（PCE 已有同名、但不是本目錄建立的物件，未新增）", p["conflict"], lambda x: f"- {x[0]} `{x[1]}`（external_data_set={x[2]}）")
    section("Ruleset 未建立：引用的物件與非本目錄物件同名", p.get("rule_blocked", []), lambda x: f"- `{x[1]}`：{'、'.join(x[2])}")
    section("已存在但內容不同" + (("（已用 --update 改成目錄內容，結果見「執行結果」）" if res else "（--update 會改成目錄內容）") if args.update else "（未加 --update 不修改；確認後可加 --update 改成目錄內容）"),
            p["exists_differs"], lambda x: f"- {x[0]} `{x[1]}`：{x[2]} 不同")
    section("刪除清單", p["delete"], lambda x: f"- {x[0]} `{x[1]}`")
    section("已在 Draft 待刪除（略過）", p["pending_delete_skipped"], lambda x: f"- {x[0]} `{x[1]}`")
    L += ["## 下一步", "", "service、IP list、ruleset 的變更都在 Draft，請在 PCE UI（Policy > Drafts & Versions）檢查後再 Provision。"
          "標籤不分 Draft／Active，建立後立即存在；TPL- 標籤沒有任何主機使用，不影響現有政策。", ""]
    return "\n".join(L)


def ask(prompt, default=None, secret=False):
    if not sys.stdin.isatty():
        if default is not None:
            return default
        raise SystemExit(f"缺少設定「{prompt}」，且目前不是互動終端機；請用 --config 提供")
    shown = f"{prompt}" + (f" [{default}]" if default else "") + "："
    v = (getpass.getpass(shown) if secret else input(shown)).strip()
    return v or default


def connection(args):
    c = {}
    if args.config:
        path = Path(args.config)
        if not path.is_file():
            raise SystemExit(f"找不到設定檔 {path}")
        if os.name == "posix" and path.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO):
            print(f"警告：{path} 可被其他使用者讀取，建議 chmod 600 {path}", file=sys.stderr)
        cp = configparser.ConfigParser()
        cp.read(path, encoding="utf-8")
        if "pce" not in cp:
            raise SystemExit(f"{path} 缺少 [pce] 區段")
        c = {k: v.strip() for k, v in cp["pce"].items() if v.strip()}
    if args.pce: c["url"] = args.pce
    if args.org: c["org"] = args.org
    if not c.get("url"): c["url"] = ask("PCE 網址（例如 https://pce.example.com:8443）")
    if not c.get("org"): c["org"] = ask("Org ID", "1")
    if not c.get("api_key"): c["api_key"] = ask("API key（api_ 開頭的那串）")
    if not c.get("api_secret"): c["api_secret"] = ask("API secret（輸入時不顯示）", secret=True)
    insecure = args.insecure or str(c.get("insecure", "")).lower() in ("1", "true", "yes")
    if not c["url"] or not c["api_key"] or not c["api_secret"]:
        raise SystemExit("PCE 網址、API key、API secret 都必須提供")
    url = c["url"] if "://" in c["url"] else "https://" + c["url"]
    return url, c["org"], c["api_key"], c["api_secret"], insecure, args.ca_file or c.get("ca_file")


def main(argv=None, creds=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="INI file with a [pce] section: url, org, api_key, api_secret, ca_file, insecure")
    ap.add_argument("--pce", help="https://host:8443 (overrides the config file)")
    ap.add_argument("--org", help="org id (overrides the config file)")
    ap.add_argument("--build", default=str(ROOT / "build"), help="folder with catalog_services.json / catalog_iplists.json")
    ap.add_argument("--out", default=".", help="folder for the report")
    ap.add_argument("--apply", action="store_true", help="write to the PCE (default: plan only)")
    ap.add_argument("--yes", action="store_true", help="with --apply: do not ask for confirmation")
    ap.add_argument("--no-delete", dest="allow_delete", action="store_false", help="never delete, even on initial deployment")
    ap.add_argument("--update", action="store_true",
                    help="with --apply: rewrite catalog services (ours) whose content differs, e.g. to add ransomware risk values; IP lists are never rewritten")
    ap.add_argument("--force-initial", action="store_true",
                    help="treat as initial deployment even if ops-catalog objects exist (retry built-in deletes after a failed first run)")
    ap.add_argument("--ca-file", help="CA bundle that signed the PCE certificate")
    ap.add_argument("--insecure", action="store_true", help="skip TLS certificate verification (lab only)")
    args = ap.parse_args(argv)
    url, org, key, secret, insecure, ca_file = creds(args) if creds else connection(args)
    args.pce, args.org = url, org
    pce = PCE(url, org, key, secret, insecure, ca_file)
    p = plan(pce, catalog(Path(args.build)), args.allow_delete, args.force_initial)
    summary = (f"initial={p['initial']} delete={len(p['delete'])} keep_referenced={len(p['keep_referenced'])} create={len(p['create'])} "
               f"exists_same={len(p['exists_same'])} exists_differs={len(p['exists_differs'])} conflict={len(p['conflict'])} "
               f"rule_blocked={len(p.get('rule_blocked', []))}")
    if args.apply and not args.yes:
        print(summary)
        if not sys.stdin.isatty():
            raise SystemExit("--apply 需要確認：請在互動終端機執行，或加 --yes")
        if input(f"將刪除 {len(p['delete'])} 個、新增 {len(p['create'])} 個、更新 {len(p['update']) if args.update else 0} 個物件（service／IP list／ruleset 寫入 Draft；TPL- 標籤會立即建立）。輸入 yes 繼續：").strip() != "yes":
            raise SystemExit("已取消，未寫入任何東西")
    res = execute(pce, p, args.update) if args.apply else None
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    Path(args.out).mkdir(parents=True, exist_ok=True)
    out = Path(args.out) / f"ops-catalog-{'apply' if args.apply else 'plan'}-{stamp}.md"
    out.write_text(report(p, res, args, pce), encoding="utf-8")
    print(out)
    print(summary)
    if res:
        print(f"deleted={len(res['deleted'])} delete_failed={len(res['delete_failed'])} created={len(res['created'])} "
              f"create_failed={len(res['create_failed'])} updated={len(res['updated'])} update_failed={len(res['update_failed'])} calls={pce.calls}")
        return 1 if res["delete_failed"] or res["create_failed"] or res["update_failed"] else 0
    return 0

if __name__ == "__main__":
    sys.exit(main())
