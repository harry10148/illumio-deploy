#!/usr/bin/env python3
"""PCE CSV tools (Python 3.8+, standard library only). Column formats follow illumio-community/workloader.

  ipl-export     --out FILE   all IP lists (Draft) -> CSV
  ipl-import     --csv FILE   create / update IP lists from CSV (writes Draft; never deletes)
  umwl-export    --out FILE   unmanaged workloads -> CSV (one column per label type)
  umwl-import    --csv FILE   create / update unmanaged workloads from CSV (TAKES EFFECT IMMEDIATELY)
  compat-export  --out FILE   compatibility report of every Idle workload

Imports are a read-only plan unless --apply is given; every run writes a Markdown report.
CSV files are written as UTF-8 with BOM (Excel opens Chinese correctly) and read as UTF-8 with or
without BOM. In Excel save as "CSV UTF-8 (逗號分隔)".
Connection: same --config ops-catalog.ini as apply.py, or asked interactively.
"""
import argparse, csv, datetime, io, ipaddress, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply  # noqa: E402  (PCE client, connection settings, clip)

ANY_IPL = "Any (0.0.0.0/0 and ::/0)"
IPL_HEADERS = ["name", "description", "include", "exclude", "fqdns", "external_data_set", "external_data_ref", "href"]
IPL_READONLY = {"external_data_set", "external_data_ref"}
UMWL_FIXED = ["href", "name", "hostname", "description", "interfaces", "external_data_set", "external_data_reference"]
UMWL_READONLY = {"external_data_set", "external_data_reference"}
DEFAULT_IFACE = "umwl"
FULLWIDTH = str.maketrans({"；": ";", "，": ",", "　": " ", "：": ":", "－": "-", "／": "/", "＃": "#"})


# ---------------------------------------------------------------- CSV I/O
def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def read_csv(path):
    """-> (header, [(line_no, {header: cell})]); stops with a clear message on a non-UTF-8 file."""
    try:
        text = Path(path).read_bytes().decode("utf-8-sig")
    except FileNotFoundError:
        raise SystemExit(f"找不到 CSV：{path}")
    except UnicodeDecodeError:
        raise SystemExit(f"{path} 不是 UTF-8 編碼。請在 Excel 用「另存新檔 → CSV UTF-8（逗號分隔）(*.csv)」存檔後再匯入。")
    reader = csv.reader(io.StringIO(text, newline=""))
    try:
        header = [h.strip() for h in next(reader)]
    except StopIteration:
        raise SystemExit(f"{path} 是空檔案")
    rows, end = [], reader.line_num
    for cells in reader:
        line, end = end + 1, reader.line_num  # first physical line of the record (cells may span lines)
        if not any(c.strip() for c in cells):
            continue
        cells += [""] * (len(header) - len(cells))
        rows.append((line, {h: cells[i] for i, h in enumerate(header) if h}))
    return header, rows


def cell(row, key):
    return (row.get(key) or "").strip().strip("　")


def split_list(value):
    """Cells hold several values separated by ; (or newline / comma); full-width punctuation is accepted."""
    return [v.strip() for v in re.split(r"[;\n,]+", (value or "").translate(FULLWIDTH)) if v.strip()]


# ---------------------------------------------------------------- IP helpers
def canon_ip(text):
    """Comparable form: PCE stores a host prefix (::1/128) as the bare address (lab test, PCE 26.2.20)."""
    try:
        net = ipaddress.ip_network(text, strict=False)
    except ValueError:
        return text
    if "/" not in text or net.prefixlen == net.max_prefixlen:
        return str(ipaddress.ip_address(text.split("/")[0]))
    return str(ipaddress.ip_network(text, strict=False)) if text.split("/")[0] == str(net.network_address) else text


def parse_range(entry, exclusion):
    """'10.0.0.0/8', '10.1.1.1-10.1.1.9', optional '#description' (workloader syntax) -> (range dict, error)."""
    entry = entry.translate(FULLWIDTH)
    core, _, desc = entry.partition("#")
    core = core.replace(" ", "")
    r = {"exclusion": exclusion}
    if "-" in core:
        a, _, b = core.partition("-")
        try:
            ia, ib = ipaddress.ip_address(a), ipaddress.ip_address(b)
        except ValueError:
            return None, f"不是有效的 IP 範圍：{entry}"
        if ia.version != ib.version or ia > ib:
            return None, f"IP 範圍頭尾版本不同或順序顛倒：{entry}"
        r.update(from_ip=a, to_ip=b)
    else:
        try:
            ipaddress.ip_network(core, strict=False)
        except ValueError:
            return None, f"不是有效的 IP 或網段：{entry}"
        r["from_ip"] = core
    if desc.strip():
        r["description"] = desc.strip()
    return r, None


def range_key(r):
    return (canon_ip(r["from_ip"]), canon_ip(r["to_ip"]) if r.get("to_ip") else "", bool(r.get("exclusion")), (r.get("description") or "").strip())


def range_text(r):
    s = r["from_ip"] + (f"-{r['to_ip']}" if r.get("to_ip") else "")
    return s + (f"#{r['description']}" if r.get("description") else "")


def ipl_cells(o):
    inc = [range_text(r) for r in o.get("ip_ranges") or [] if not r.get("exclusion")]
    exc = [range_text(r) for r in o.get("ip_ranges") or [] if r.get("exclusion")]
    return inc, exc, [f["fqdn"] for f in o.get("fqdns") or []]


# ---------------------------------------------------------------- reports
def write_report(args, kind, lines):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    Path(args.report_dir).mkdir(parents=True, exist_ok=True)
    out = Path(args.report_dir) / f"{kind}-{'apply' if args.apply else 'plan'}-{stamp}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def head(args, title, csv_path):
    return [f"# {title}", "", f"- 時間：{datetime.datetime.now().isoformat(timespec='seconds')}",
            f"- PCE：{args.pce}（org {args.org}）", f"- CSV：{csv_path}",
            f"- 模式：{'寫入（--apply）' if args.apply else '試跑（未寫入任何東西）'}", ""]


def confirm(args, text):
    if not args.apply or args.yes:
        return
    if not sys.stdin.isatty():
        raise SystemExit("--apply 需要確認：請在互動終端機執行，或加 --yes")
    if input(text + " 輸入 yes 繼續：").strip() != "yes":
        raise SystemExit("已取消，未寫入任何東西")


# ---------------------------------------------------------------- IP lists
def ipl_export(pce, args):
    rows = []
    for o in sorted(pce.get_all("/sec_policy/draft/ip_lists"), key=lambda o: o["name"].casefold()):
        if o.get("update_type") == "delete":
            continue
        inc, exc, fq = ipl_cells(o)
        rows.append([o["name"], o.get("description") or "", ";".join(inc), ";".join(exc), ";".join(fq),
                     o.get("external_data_set") or "", o.get("external_data_reference") or "", o["href"]])
    write_csv(args.out, IPL_HEADERS, rows)
    print(f"{args.out}\nexported ip_lists={len(rows)}（Draft 版本，含尚未 Provision 的變更）")
    return 0


def ipl_import(pce, args):
    header, rows = read_csv(args.csv)
    unknown = [h for h in header if h and h not in IPL_HEADERS]
    if unknown or "name" not in header:
        raise SystemExit(f"欄位不符：未知欄位 {unknown}；必須有 name。可用欄位：{', '.join(IPL_HEADERS)}")
    existing = [o for o in pce.get_all("/sec_policy/draft/ip_lists")]
    by_href = {o["href"]: o for o in existing}
    by_name = {o["name"]: o for o in existing}
    plan = {"create": [], "update": [], "same": [], "skip": [], "error": [], "warn": []}
    seen = {}
    for line, row in rows:
        name, href = cell(row, "name"), cell(row, "href")
        err = lambda msg: plan["error"].append((line, name or "（無名稱）", msg))
        if not name:
            err("name 不可空白"); continue
        if name.casefold() in seen:
            err(f"名稱與第 {seen[name.casefold()]} 行重複"); continue
        seen[name.casefold()] = line
        if name == ANY_IPL:
            plan["skip"].append((line, name, "系統內建 IP list，不修改")); continue
        ranges, bad = [], []
        for col, exc in (("include", False), ("exclude", True)):
            for e in split_list(row.get(col)):
                r, msg = parse_range(e, exc)
                (bad.append(msg) if msg else ranges.append(r))
        fqdns = split_list(row.get("fqdns"))
        bad += [f"不是有效的 FQDN：{f}" for f in fqdns if not re.fullmatch(r"[A-Za-z0-9*]([A-Za-z0-9*.-]*[A-Za-z0-9])?", f)]
        if bad:
            err("；".join(bad)); continue
        if href:
            cur = by_href.get(href)
        else:
            cur = by_name.get(name)
        if cur:  # a column absent from the CSV keeps the PCE value; a present but empty cell clears it
            old = cur.get("ip_ranges") or []
            if "include" not in header: ranges += [dict(r) for r in old if not r.get("exclusion")]
            if "exclude" not in header: ranges += [dict(r) for r in old if r.get("exclusion")]
            if "fqdns" not in header: fqdns = [f["fqdn"] for f in cur.get("fqdns") or []]
        if not any(not r["exclusion"] for r in ranges) and not fqdns:
            err("include 與 fqdns 至少要有一個（PCE 不接受空的 IP list）"); continue
        incs = [ipaddress.ip_network(r["from_ip"], strict=False) for r in ranges if not r["exclusion"] and not r.get("to_ip")]
        for r in ranges:
            if r["exclusion"] and not r.get("to_ip"):
                n = ipaddress.ip_network(r["from_ip"], strict=False)
                if not any(n.version == p.version and n.subnet_of(p) for p in incs):
                    plan["warn"].append((line, name, f"排除範圍 {r['from_ip']} 不在任何包含範圍內（PCE 會接受，但沒有作用）"))
        desc = cell(row, "description") if "description" in header or not cur else (cur.get("description") or "")
        body = {"name": name, "description": desc, "ip_ranges": [dict({k: r[k] for k in ("from_ip", "to_ip", "description") if r.get(k) not in (None, "")}, exclusion=bool(r.get("exclusion"))) for r in ranges],
                "fqdns": [{"fqdn": f} for f in fqdns]}
        if href:
            cur = by_href.get(href)
            if not cur:
                err(f"href {href} 在 PCE 上找不到（換 PCE 匯入時請清空 href 欄）"); continue
            other = by_name.get(name)
            if other and other["href"] != href:
                err(f"改名後的名稱「{name}」已被另一個 IP list 使用"); continue
        else:
            cur = by_name.get(name)
            if not cur:
                folded = [o["name"] for o in existing if o["name"].casefold() == name.casefold()]
                if folded:
                    err(f"PCE 已有只差大小寫的 IP list「{folded[0]}」"); continue
        if cur and cur.get("update_type") == "delete":
            err("PCE 上這個 IP list 已在 Draft 待刪除"); continue
        if cur and cur["name"] == ANY_IPL:
            plan["skip"].append((line, name, "系統內建 IP list，不修改")); continue
        if not cur:
            plan["create"].append((line, name, body)); continue
        diffs = []
        if cur["name"] != name: diffs.append(f"名稱 {cur['name']} → {name}")
        if (cur.get("description") or "") != body["description"]: diffs.append("說明")
        if sorted(map(range_key, cur.get("ip_ranges") or [])) != sorted(map(range_key, ranges)): diffs.append("IP 範圍")
        if sorted(f["fqdn"].lower() for f in cur.get("fqdns") or []) != sorted(f.lower() for f in fqdns): diffs.append("FQDN")
        if diffs:
            plan["update"].append((line, name, body, cur["href"], diffs, cur.get("external_data_set")))
        else:
            plan["same"].append((line, name))
    summary = " ".join(f"{k}={len(v)}" for k, v in plan.items())
    confirm(args, f"將新增 {len(plan['create'])} 個、更新 {len(plan['update'])} 個 IP list（寫入 Draft，要 Provision 才生效）。")
    res = {"ok": [], "fail": []}
    if args.apply:
        for line, name, body in plan["create"]:
            st, data, _ = pce.req("POST", "/sec_policy/draft/ip_lists", body)
            (res["ok"] if st == 201 else res["fail"]).append((line, name, "新增") + (() if st == 201 else (st, apply.clip(data))))
        for line, name, body, href, _, _ in plan["update"]:
            st, data, _ = pce.req("PUT", href, body)
            (res["ok"] if st in (200, 204) else res["fail"]).append((line, name, "更新") + (() if st in (200, 204) else (st, apply.clip(data))))
    L = head(args, "IP list CSV 匯入報告", args.csv)
    L += ["## 數量", "", "| 項目 | 數量 |", "|---|---:|", f"| 新增 | {len(plan['create'])} |", f"| 更新 | {len(plan['update'])} |",
          f"| 內容相同（不動） | {len(plan['same'])} |", f"| 略過 | {len(plan['skip'])} |", f"| 錯誤（該列不匯入） | {len(plan['error'])} |",
          f"| 警告 | {len(plan['warn'])} |", "",
          "CSV 沒有列出的 IP list 一律保留，不會刪除。CSV 沒有的欄位（例如沒有 exclude 欄）保留 PCE 上的值；欄位在但格子空白，表示清空。"
          "`external_data_set`、`external_data_ref` 是唯讀欄位，匯入時忽略。", ""]
    if args.apply:
        L += ["## 執行結果", "", f"- 成功 {len(res['ok'])}、失敗 {len(res['fail'])}", f"- API 呼叫 {pce.calls} 次", ""]
        L += [f"- 第 {x[0]} 行 `{x[1]}` {x[2]} 失敗：{x[3]} {x[4]}" for x in res["fail"]] + ([""] if res["fail"] else [])
    sec = lambda t, xs, f: L.extend([f"## {t}", ""] + [f(x) for x in xs] + [""]) if xs else None
    sec("錯誤（這些列沒有匯入）", plan["error"], lambda x: f"- 第 {x[0]} 行 `{x[1]}`：{x[2]}")
    sec("警告", plan["warn"], lambda x: f"- 第 {x[0]} 行 `{x[1]}`：{x[2]}")
    sec("新增", plan["create"], lambda x: f"- 第 {x[0]} 行 `{x[1]}`")
    sec("更新", plan["update"], lambda x: f"- 第 {x[0]} 行 `{x[1]}`：{'、'.join(x[4])}"
        + ("（這是 OPS 服務目錄建立的 IP list；之後 apply.py 會把它列為「內容不同」，但不會改回）" if x[5] == apply.MARK else ""))
    sec("略過", plan["skip"], lambda x: f"- 第 {x[0]} 行 `{x[1]}`：{x[2]}")
    L += ["## 下一步", "", "IP list 的變更寫在 Draft，請在 PCE UI（Policy > Drafts & Versions）檢查後再 Provision。"]
    out = write_report(args, "ipl-import", L)
    print(out); print(summary)
    return 1 if plan["error"] or res["fail"] else 0


# ---------------------------------------------------------------- unmanaged workloads
def label_dims(pce):
    return [d["key"] for d in pce.get_all("/label_dimensions")]


def iface_text(i):
    return f"{i.get('name') or DEFAULT_IFACE}:{i['address']}" + (f"/{i['cidr_block']}" if i.get("cidr_block") not in (None, "") else "")


def parse_iface(entry):
    entry = entry.translate(FULLWIDTH).replace(" ", "")
    name, addr = DEFAULT_IFACE, entry
    try:
        ipaddress.ip_interface(entry)
    except ValueError:
        if ":" not in entry:
            return None, f"不是有效的 IP：{entry}"
        name, addr = entry.split(":", 1)
    ip, _, prefix = addr.partition("/")
    try:
        ipaddress.ip_interface(addr)
    except ValueError:
        return None, f"不是有效的 IP：{entry}"
    i = {"name": name, "address": ip}
    if prefix:
        i["cidr_block"] = int(prefix)
    return i, None


def iface_key(i):
    return (i.get("name") or "", str(ipaddress.ip_address(i["address"])), int(i["cidr_block"]) if i.get("cidr_block") not in (None, "") else None)


def umwl_export(pce, args):
    dims = label_dims(pce)
    rows = []
    for w in sorted((w for w in pce.get_all("/workloads") if not w.get("managed")), key=lambda w: ((w.get("hostname") or w.get("name") or "").casefold())):
        lab = {l["key"]: l["value"] for l in w.get("labels") or []}
        rows.append([w["href"], w.get("name") or "", w.get("hostname") or "", w.get("description") or "",
                     ";".join(iface_text(i) for i in w.get("interfaces") or [] if i.get("address"))]
                    + [lab.get(k, "") for k in dims] + [w.get("external_data_set") or "", w.get("external_data_reference") or ""])
    write_csv(args.out, UMWL_FIXED[:5] + dims + UMWL_FIXED[5:], rows)
    print(f"{args.out}\nexported unmanaged_workloads={len(rows)} label_types={len(dims)}")
    return 0


def umwl_import(pce, args):
    header, rows = read_csv(args.csv)
    dims = label_dims(pce)
    dim_of = {}
    for h in header:
        if not h or h in UMWL_FIXED:
            continue
        exact = [d for d in dims if d == h] or [d for d in dims if d.casefold() == h.casefold()]
        if len(exact) != 1:
            raise SystemExit(f"欄位「{h}」不是 PCE 上的標籤類別（現有：{', '.join(dims)}），也不是固定欄位（{', '.join(UMWL_FIXED)}）。"
                             "本工具不會新增標籤類別。")
        dim_of[h] = exact[0]
    if not {"href", "hostname", "name"} & set(header):
        raise SystemExit("CSV 至少要有 href、hostname、name 其中一欄，用來比對主機")
    rv = (args.remove_value or "").strip()
    wl = pce.get_all("/workloads")
    labels = pce.get_all("/labels")
    lab_by_kv = {(l["key"], l["value"]): l for l in labels}
    lab_fold = {(l["key"], l["value"].casefold()): l for l in labels}
    new_labels = {}
    plan = {"create": [], "update": [], "same": [], "error": []}
    seen = {}
    for line, row in rows:
        href, host, name = cell(row, "href"), cell(row, "hostname"), cell(row, "name")
        who = host or name or href or "（空白）"
        err = lambda msg: plan["error"].append((line, who, msg))
        if href and "href" in header:
            m, how = [w for w in wl if w["href"] == href], "href"
        elif host:
            m, how = [w for w in wl if (w.get("hostname") or "").casefold() == host.casefold()], "hostname"
        elif name:
            m, how = [w for w in wl if (w.get("name") or "").casefold() == name.casefold()], "name"
        else:
            err("href、hostname、name 都是空的，無法比對"); continue
        key = (how, (href if how == "href" else (host if how == "hostname" else name)).casefold())
        if key in seen:
            err(f"和第 {seen[key]} 行是同一台主機"); continue
        seen[key] = line
        if len(m) > 1:
            err(f"PCE 上有 {len(m)} 台主機的 {how} 相同，無法判斷要改哪一台"); continue
        cur = m[0] if m else None
        if how == "href" and not cur:
            err(f"href {href} 在 PCE 上找不到（換 PCE 匯入時請清空 href 欄）"); continue
        if cur and cur.get("managed"):
            err("這是受管主機（有 VEN），本工具不修改"); continue
        bad, ifaces = [], []
        for e in split_list(row.get("interfaces")):
            i, msg = parse_iface(e)
            (bad.append(msg) if msg else ifaces.append(i))
        want_labels, remove_keys = {}, []
        for h, k in dim_of.items():
            v = cell(row, h)
            if not v:
                continue
            if rv and v == rv:
                remove_keys.append(k); continue
            if (k, v) not in lab_by_kv:
                near = lab_fold.get((k, v.casefold()))
                if near:
                    bad.append(f"標籤 {k}={v} 與既有的 {k}={near['value']} 只差大小寫"); continue
                new_labels[(k, v)] = new_labels.get((k, v), line)
            want_labels[k] = v
        if bad:
            err("；".join(bad)); continue
        desc = cell(row, "description")
        if not cur:
            if not ifaces:
                err("新增 unmanaged workload 需要至少一個介面 IP（interfaces 欄）"); continue
            body = {"name": name or host, "hostname": host, "interfaces": ifaces}
            if desc and desc != rv:
                body["description"] = desc
            plan["create"].append((line, who, body, want_labels)); continue
        diffs, body = [], {}
        curlab = {l["key"]: l for l in cur.get("labels") or []}
        if name and name != rv and name != (cur.get("name") or ""): body["name"] = name; diffs.append("name")
        if host and how != "hostname" and host != (cur.get("hostname") or ""): body["hostname"] = host; diffs.append("hostname")
        if desc and (("" if desc == rv else desc) != (cur.get("description") or "")):
            body["description"] = "" if desc == rv else desc; diffs.append("說明")
        if ifaces and sorted(map(iface_key, ifaces)) != sorted(iface_key(i) for i in cur.get("interfaces") or [] if i.get("address")):
            body["interfaces"] = ifaces; diffs.append("介面")
        lab_change = {k: v for k, v in want_labels.items() if (curlab.get(k) or {}).get("value") != v}
        lab_remove = [k for k in remove_keys if k in curlab]
        if lab_change or lab_remove:
            diffs += [f"{k}={v}" for k, v in lab_change.items()] + [f"移除 {k}" for k in lab_remove]
        (plan["update"] if diffs else plan["same"]).append((line, who, body, lab_change, lab_remove, cur, diffs) if diffs else (line, who))
    summary = " ".join(f"{k}={len(v)}" for k, v in plan.items()) + f" new_labels={len(new_labels)}"
    confirm(args, f"將建立 {len(new_labels)} 個標籤、新增 {len(plan['create'])} 台、更新 {len(plan['update'])} 台 unmanaged workload。"
                  "【注意】標籤與 workload 沒有 Draft，寫入後立即生效，引用這些標籤或 All Workloads 的規則會馬上重算。")
    res = {"ok": [], "fail": []}
    if args.apply:
        for (k, v), line in sorted(new_labels.items(), key=lambda x: x[1]):
            st, data, _ = pce.req("POST", "/labels", {"key": k, "value": v})
            if st == 201:
                lab_by_kv[(k, v)] = data; res["ok"].append((line, f"{k}={v}", "建立標籤"))
            else:
                res["fail"].append((line, f"{k}={v}", "建立標籤", st, apply.clip(data)))
        def hrefs(keep, change, remove):
            out = {k: l["href"] for k, l in keep.items() if k not in remove}
            for k, v in change.items():
                if (k, v) not in lab_by_kv:
                    return None
                out[k] = lab_by_kv[(k, v)]["href"]
            return [{"href": h} for h in out.values()]
        for line, who, body, want in plan["create"]:
            lh = hrefs({}, want, [])
            if lh is None:
                res["fail"].append((line, who, "新增", "skipped", "需要的標籤沒建立成功")); continue
            st, data, _ = pce.req("POST", "/workloads", dict(body, labels=lh))
            (res["ok"] if st == 201 else res["fail"]).append((line, who, "新增") + (() if st == 201 else (st, apply.clip(data))))
        for line, who, body, change, remove, cur, _ in plan["update"]:
            b = dict(body)
            if change or remove:
                lh = hrefs({l["key"]: l for l in cur.get("labels") or []}, change, remove)
                if lh is None:
                    res["fail"].append((line, who, "更新", "skipped", "需要的標籤沒建立成功")); continue
                b["labels"] = lh
            st, data, _ = pce.req("PUT", cur["href"], b)
            (res["ok"] if st in (200, 204) else res["fail"]).append((line, who, "更新") + (() if st in (200, 204) else (st, apply.clip(data))))
    L = head(args, "Unmanaged workload CSV 匯入報告", args.csv)
    L += ["> **標籤與 workload 沒有 Draft**：寫入後立即生效，引用這些標籤或 All Workloads 的規則會馬上重算並推到 VEN。", "",
          "## 數量", "", "| 項目 | 數量 |", "|---|---:|", f"| 新建標籤 | {len(new_labels)} |", f"| 新增主機 | {len(plan['create'])} |",
          f"| 更新主機 | {len(plan['update'])} |", f"| 內容相同（不動） | {len(plan['same'])} |", f"| 錯誤（該列不匯入） | {len(plan['error'])} |", "",
          "比對順序：href → hostname → name（不分大小寫）。空白的欄位表示不變" + (f"；填 `{rv}` 表示移除。" if rv else "；要移除標籤請加 `--remove-value`。"),
          "受管主機（有 VEN）一律不修改。CSV 沒列的主機保留不動。", ""]
    if args.apply:
        L += ["## 執行結果", "", f"- 成功 {len(res['ok'])}、失敗 {len(res['fail'])}", f"- API 呼叫 {pce.calls} 次", ""]
        L += [f"- 第 {x[0]} 行 `{x[1]}` {x[2]} 失敗：{x[3]} {x[4]}" for x in res["fail"]] + ([""] if res["fail"] else [])
    sec = lambda t, xs, f: L.extend([f"## {t}", ""] + [f(x) for x in xs] + [""]) if xs else None
    sec("錯誤（這些列沒有匯入）", plan["error"], lambda x: f"- 第 {x[0]} 行 `{x[1]}`：{x[2]}")
    sec("新建標籤（立即生效）", sorted(new_labels.items(), key=lambda x: x[1]), lambda x: f"- {x[0][0]}={x[0][1]}（第 {x[1]} 行起用到）")
    sec("新增主機", plan["create"], lambda x: f"- 第 {x[0]} 行 `{x[1]}`：{', '.join(iface_text(i) for i in x[2]['interfaces'])}"
        + (f"；{', '.join(f'{k}={v}' for k, v in x[3].items())}" if x[3] else ""))
    sec("更新主機", plan["update"], lambda x: f"- 第 {x[0]} 行 `{x[1]}`：{'、'.join(x[6])}")
    out = write_report(args, "umwl-import", L)
    print(out); print(summary)
    return 1 if plan["error"] or res["fail"] else 0


# ---------------------------------------------------------------- compatibility
def compat_export(pce, args):
    dims = label_dims(pce)
    idle = [w for w in pce.get_all("/workloads") if w.get("managed") and w.get("enforcement_mode") == "idle"]
    vers = {v["href"]: v.get("version") or "" for v in pce.get_all("/vens")}
    rows, tests, counts = [], [], {}
    for w in sorted(idle, key=lambda w: (w.get("hostname") or w.get("name") or "").casefold()):
        vh = (w.get("ven") or {}).get("href")
        st, rep, _ = pce.req("GET", vh + "/compatibility_report") if vh else (0, None, None)
        rep = rep if st == 200 and isinstance(rep, dict) else {}
        status = rep.get("qualify_status") or "無報告"
        cols, issues = {}, []
        for t in (rep.get("results") or {}).get("qualify_tests") or []:
            for k, v in t.items():
                if k == "status":
                    continue
                if k not in tests:
                    tests.append(k)
                val = ";".join(map(str, v)) if isinstance(v, list) else str(v).lower() if isinstance(v, bool) else str(v)
                cols[k] = (t["status"] if "status" in t else val)
                if t.get("status") not in (None, "green"):
                    issues.append(f"{k}={val}（{t['status']}）")
        lab = {l["key"]: l["value"] for l in w.get("labels") or []}
        counts[status] = counts.get(status, 0) + 1
        rows.append((w, status, rep.get("last_updated_at") or "", lab, cols, issues, vers.get(vh, "")))
    header = ["hostname", "name", "href", "online", "qualify_status", "last_updated_at", "issues"] + dims + ["os_id", "os_detail", "ven_version"] + tests
    out = [[w.get("hostname") or "", w.get("name") or "", w["href"], str(bool(w.get("online"))).lower(), status, upd, "; ".join(issues)]
           + [lab.get(k, "") for k in dims] + [w.get("os_id") or "", w.get("os_detail") or "", ver] + [cols.get(t, "") for t in tests]
           for w, status, upd, lab, cols, issues, ver in rows]
    write_csv(args.out, header, out)
    print(f"{args.out}\nidle_workloads={len(rows)} " + " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print("只列 Idle 主機：相容性報告是 VEN 在 Idle 時產生的，其他模式的報告是舊資料。")
    return 0


def main(argv=None, creds=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["ipl-export", "ipl-import", "umwl-export", "umwl-import", "compat-export"])
    ap.add_argument("--csv", help="input CSV (imports)")
    ap.add_argument("--out", help="output CSV (exports)")
    ap.add_argument("--report-dir", default=".", help="folder for import reports")
    ap.add_argument("--apply", action="store_true", help="imports: write to the PCE (default: plan only)")
    ap.add_argument("--yes", action="store_true", help="with --apply: do not ask for confirmation")
    ap.add_argument("--remove-value", help="umwl-import: a cell with this value removes the label / clears the description")
    ap.add_argument("--config"); ap.add_argument("--pce"); ap.add_argument("--org")
    ap.add_argument("--ca-file"); ap.add_argument("--insecure", action="store_true")
    args = ap.parse_args(argv)
    if args.command.endswith("export"):
        args.out = args.out or f"{args.command.split('-')[0]}-{datetime.datetime.now():%Y%m%d-%H%M%S}.csv"
    elif not args.csv:
        ap.error("imports need --csv FILE")
    url, org, key, secret, insecure, ca_file = creds(args) if creds else apply.connection(args)
    args.pce, args.org = url, org
    pce = apply.PCE(url, org, key, secret, insecure, ca_file)
    return {"ipl-export": ipl_export, "ipl-import": ipl_import, "umwl-export": umwl_export,
            "umwl-import": umwl_import, "compat-export": compat_export}[args.command](pce, args)


if __name__ == "__main__":
    sys.exit(main())
