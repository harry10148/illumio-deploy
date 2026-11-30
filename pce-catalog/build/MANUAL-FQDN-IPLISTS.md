# 需手動建立的 FQDN IP list

Segmentation Template 安裝時會丟掉 `fqdns` 欄位（PCE 回 406），所以這些 IP list 不在範本裡，需要時請在 PCE UI 手動建立。
只有出站（consumer 為受管主機、provider 為此 IP list）的規則用得到 FQDN；VEN 需能看到 DNS 回應才會解析。

共 3 個。

## IPL-FQDN-CONTAINER-REGISTRIES

- 說明欄：`Pull endpoints for Docker Hub, GHCR, Quay and Red Hat registries incl. blob/CDN redirect hosts. [ops-catalog v1]`
- FQDN（19 個）：
  - `registry-1.docker.io`
  - `auth.docker.io`
  - `index.docker.io`
  - `production.cloudfront.docker.com`
  - `production.cloudflare.docker.com`
  - `ghcr.io`
  - `pkg-containers.githubusercontent.com`
  - `quay.io`
  - `cdn.quay.io`
  - `cdn01.quay.io`
  - `cdn02.quay.io`
  - `cdn03.quay.io`
  - `cdn04.quay.io`
  - `cdn05.quay.io`
  - `cdn06.quay.io`
  - `registry.access.redhat.com`
  - `registry.redhat.io`
  - `registry.connect.redhat.com`
  - `sso.redhat.com`

## IPL-FQDN-UBUNTU-ARCHIVE

- 說明欄：`Canonical-operated Ubuntu archive hostnames. [ops-catalog v1]`
- FQDN（8 個）：
  - `archive.ubuntu.com`
  - `*.archive.ubuntu.com`
  - `security.ubuntu.com`
  - `ports.ubuntu.com`
  - `esm.ubuntu.com`
  - `contracts.canonical.com`
  - `changelogs.ubuntu.com`
  - `api.snapcraft.io`

## IPL-FQDN-WINDOWS-UPDATE

- 說明欄：`Microsoft-documented Windows Update / Microsoft Update / Delivery Optimization hostnames, expanded for single-label wildcards. [ops-catalog v1]`
- FQDN（15 個）：
  - `windowsupdate.microsoft.com`
  - `*.windowsupdate.microsoft.com`
  - `*.update.microsoft.com`
  - `*.windowsupdate.com`
  - `*.download.windowsupdate.com`
  - `download.microsoft.com`
  - `wustat.windows.com`
  - `ntservicepack.microsoft.com`
  - `go.microsoft.com`
  - `dl.delivery.mp.microsoft.com`
  - `*.dl.delivery.mp.microsoft.com`
  - `*.tlu.dl.delivery.mp.microsoft.com`
  - `*.delivery.mp.microsoft.com`
  - `*.do.dsp.mp.microsoft.com`
  - `*.prod.do.dsp.mp.microsoft.com`
