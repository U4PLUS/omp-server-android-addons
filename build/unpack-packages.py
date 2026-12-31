#!/usr/bin/env python3
"""从已下载的 packages Release 资产还原 components-bundle 目录，供重新打包。

用法:
  python3 build/unpack-packages.py <assets_dir> <bundle_dir>

资产目录需包含 catalog.json 以及 catalog 引用的各个 zip（文件名为 e["file"]）。
还原后的目录结构可被 package-plugins.py 读取:
  <bundle>/plugins/<id>/<binary> + *.inc
  <bundle>/pawnlibs/<id>/...
"""
import json
import os
import sys
import zipfile


def safe_extract(zf, prefix, dest):
    os.makedirs(dest, exist_ok=True)
    for info in zf.infolist():
        if info.is_dir():
            continue
        name = info.filename
        if not name.startswith(prefix):
            continue
        rel = name[len(prefix):].lstrip("/")
        if not rel or rel.startswith("..") or "/../" in "/" + rel:
            continue
        out = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with zf.open(info) as src, open(out, "wb") as dst:
            dst.write(src.read())


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    assets, bundle = sys.argv[1], sys.argv[2]
    reg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "packages.json")
    reg = json.load(open(reg_path, encoding="utf-8"))
    ok = 0
    for pkg in reg.get("packages", []):
        pid = pkg["id"]
        kind = pkg["kind"]
        fname = f"{pid}-{pkg['version']}.zip"
        zp = os.path.join(assets, fname)
        if not os.path.isfile(zp):
            print(f"  ! 缺少资产 {fname}（跳过 {pid}）")
            continue
        with zipfile.ZipFile(zp) as z:
            if kind == "library":
                safe_extract(z, "pawncc/include/", os.path.join(bundle, "pawnlibs", pid))
            else:
                outdir = os.path.join(bundle, "plugins", pid)
                os.makedirs(outdir, exist_ok=True)
                install_to = "components" if kind == "component" else "plugins"
                binary = pkg["binary"]
                with z.open(f"{install_to}/{binary}") as src, \
                        open(os.path.join(outdir, binary), "wb") as dst:
                    dst.write(src.read())
                incs = pkg.get("includes") or ([pkg["include"]] if pkg.get("include") else [])
                for inc in incs:
                    with z.open("pawncc/include/" + inc) as src, \
                            open(os.path.join(outdir, os.path.basename(inc)), "wb") as dst:
                        dst.write(src.read())
        ok += 1
        print(f"  还原 {pid} ({fname})")
    print(f"共还原 {ok} 个包 -> {bundle}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
