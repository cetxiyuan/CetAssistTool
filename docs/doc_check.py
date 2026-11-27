#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CetAssistTool 一致性机器检查（「全量审核协议」的回归测试载体）。

用途：改完 **代码 / 文档 / 版本 / 打包** 任意一处必跑；输出 `✅ 通过` 才算收尾。
原则：每发现一个「机器可查」的问题 → 补进本脚本，同类问题**永久堵死**，不再靠人眼复核。

维度：
  A. md <-> html 配对
  B. convert_md_to_html.py 的 FILES == 实际 md 集合
  C. 版本号全链路（version.h ↔ .iss ↔ Output 安装包名）
  D. version.h 版本编码自洽（RELEASE_DATE 格式 + 注释示例一致性）
  E. .iss 内绝对路径存在（Source / MyAppIcon）
  F. CetAssistTool-Release/ 完整性（exe + 平台插件）
  G. .pro <-> CMakeLists.txt 源集合一致
  H. 信息性：游离文件
"""
import sys
import io
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 仓库根（docs/ 的上级）
DOCS = os.path.join(ROOT, 'docs')
HTML = os.path.join(DOCS, 'html')
SRC = os.path.join(ROOT, 'CetAssistTool')
SETUP = os.path.join(ROOT, 'CetAssistTool-Setup')
OUT = os.path.join(SETUP, 'Output')
REL = os.path.join(ROOT, 'CetAssistTool-Release')

problems = []   # (severity, message); severity ∈ {'🔴', '🟡'}
infos = []


def add(sev, msg):
    problems.append((sev, msg))


def info(msg):
    infos.append(msg)


def read(path, enc='utf-8'):
    with open(path, 'r', encoding=enc, errors='replace') as f:
        return f.read()


# ---- A. md <-> html 配对 ----
def check_pairing():
    mds = {f for f in os.listdir(DOCS) if f.endswith('.md')}
    htmls = {f for f in os.listdir(HTML) if f.endswith('.html')} if os.path.isdir(HTML) else set()
    for m in sorted(mds):
        want = m[:-3] + '.html'
        if want not in htmls:
            add('🔴', f'[A] docs/{m} 无对应 html（应生成 docs/html/{want}）')
    for h in sorted(htmls):
        want = h[:-5] + '.md'
        if want not in mds:
            add('🔴', f'[A] docs/html/{h} 无对应 md（孤立 html）')


# ---- B. convert_md_to_html.py 的 FILES == 实际 md 集合 ----
def check_files_list():
    src = read(os.path.join(DOCS, 'convert_md_to_html.py'))
    m = re.search(r'FILES\s*=\s*\[(.*?)\]', src, re.S)
    if not m:
        add('🟡', '[B] convert_md_to_html.py 未找到 FILES 列表')
        return
    listed = set(re.findall(r"['\"]([^'\"]+\.md)['\"]", m.group(1)))
    actual = {f for f in os.listdir(DOCS) if f.endswith('.md')}
    for x in sorted(actual - listed):
        add('🟡', f'[B] docs/{x} 未列入 convert_md_to_html.py 的 FILES（不会生成 html）')
    for x in sorted(listed - actual):
        add('🟡', f'[B] convert_md_to_html.py 列出的 {x} 不存在')


# ---- C. 版本号全链路 ----
def latest_output_version():
    """返回 (version_tuple, version_str, filename) 或 None。"""
    best = None
    if not os.path.isdir(OUT):
        return None
    for f in os.listdir(OUT):
        m = re.search(r'-V(\d+\.\d+\.\d+)\.exe$', f)
        if m:
            v = tuple(int(x) for x in m.group(1).split('.'))
            if best is None or v > best[0]:
                best = (v, m.group(1), f)
    return best


def check_version_chain():
    vh = read(os.path.join(SRC, 'version.h'))

    def gv(k):
        m = re.search(rf'#define\s+{k}\s+(\d+)', vh)
        return m.group(1) if m else None

    ver = f'{gv("VER_MAJOR")}.{gv("VER_MINOR")}.{gv("VER_MICRO")}'

    iss = read(os.path.join(SETUP, 'CetAssistTool.iss'), enc='gbk')
    m = re.search(r'#define\s+MyAppVersion\s+"([^"]+)"', iss)
    iss_ver = m.group(1) if m else None
    mt = re.search(r'#define\s+MyVersionTip\s+"([^"]+)"', iss)
    tip = mt.group(1) if mt else None

    if iss_ver != ver:
        add('🔴', f'[C] 版本不一致：version.h={ver} vs .iss MyAppVersion={iss_ver}')
    else:
        info(f'[C] version.h 与 .iss 版本一致：{ver}')

    lo = latest_output_version()
    if lo is None:
        add('🟡', '[C] CetAssistTool-Setup/Output/ 无任何安装包')
    else:
        if lo[1] != ver:
            add('🔴', f'[C] 版本不一致：version.h={ver} vs 最新安装包 {lo[2]}（V{lo[1]}）—— 是否漏打包？')
        else:
            info(f'[C] 最新安装包版本一致：{lo[2]}')
        if tip and f'-{tip}-' not in lo[2]:
            add('🟡', f'[C] .iss MyVersionTip="{tip}" 与安装包名 {lo[2]} 命名提示不符')


# ---- D. version.h 版本编码自洽 ----
# 经作者确认、有意保留的编码示例（不算不一致，2026-11-27）：
# version.h 注释中的 (…EB17) 是历史编码示范，与实际值 (…F622) 并存属有意设计。
ALLOWED_CODE_EXAMPLES = {'(CXYQK5152.CAST110.EB17)'}


def check_release_code():
    vh = read(os.path.join(SRC, 'version.h'))

    isrel = re.search(r'#define\s+IS_RELEASE_VERSION\s+\(\s*(\d)\s*\)', vh)
    if isrel and isrel.group(1) not in ('0', '1'):
        add('🔴', f'[D] IS_RELEASE_VERSION 取值非法：{isrel.group(1)}（应为 0 或 1）')

    rel = re.search(r'#define\s+RELEASE_DATE\s+"\(([^"]+)\)"', vh)
    if not rel:
        add('🟡', '[D] 未解析到 RELEASE_DATE 值')
        return
    val = rel.group(1)
    value_tok = '(' + val + ')'
    if not re.match(r'CXYQK5152\.CAST\d+\.[A-Z0-9]+$', val):
        add('🟡', f'[D] RELEASE_DATE 值格式不符 <CXYQK5152.CASTxxx.编码>：{value_tok}')

    # 注释中若出现"示例编码"，须与实际值一致（否则注释误导）
    # 例外：作者有意保留的示范编码（ALLOWED_CODE_EXAMPLES）不算不一致。
    examples = set(re.findall(r'\(CXYQK5152\.CAST\d+\.[A-Z0-9]+\)', vh))
    others = sorted(examples - {value_tok} - ALLOWED_CODE_EXAMPLES)
    if others:
        add('🟡', f'[D] version.h 注释中的编码示例 {others} 与实际值 {value_tok} 不一致'
                  f'（注释需同步或值需更正）')


# ---- E. .iss 绝对路径存在 ----
def check_iss_paths():
    iss = read(os.path.join(SETUP, 'CetAssistTool.iss'), enc='gbk')

    def resolve(p):
        p = p.replace('{#MyVersionTip}', 'Release').replace('{#MyAppName}', 'CetAssistTool')
        return p.replace('\\', '/')

    for m in re.finditer(r'MyAppIcon\s+"([^"]+)"', iss):
        p = resolve(m.group(1))
        if not os.path.exists(p):
            add('🔴', f'[E] .iss MyAppIcon 路径不存在：{p}')
        else:
            info(f'[E] MyAppIcon 存在：{p}')

    for m in re.finditer(r'Source:\s*"([^"]+)"', iss):
        raw = m.group(1)
        p = resolve(raw)
        base = p.split('*')[0].rstrip('/')
        if not os.path.exists(base):
            add('🔴', f'[E] .iss Source 路径不存在：{p}')
        else:
            info(f'[E] Source 存在：{base}')


# ---- F. Release 目录完整性 ----
def check_release():
    exe = os.path.join(REL, 'CetAssistTool.exe')
    if not os.path.exists(exe):
        add('🔴', f'[F] 缺少 {exe}')
    qwin = os.path.join(REL, 'platforms', 'qwindows.dll')
    if not os.path.exists(qwin):
        add('🔴', f'[F] 缺少 {qwin}（windeployqt 未部署平台插件）')


# ---- G. .pro <-> CMake 源集合 ----
def parse_pro(path):
    txt = read(path).replace('\\\n', ' ')
    d = {}
    for line in txt.splitlines():
        line = line.split('#')[0].strip()
        m = re.match(r'(SOURCES|HEADERS|FORMS|RC_FILE|RESOURCES)\s*\+=\s*(.+)', line)
        if m:
            d.setdefault(m.group(1), []).extend(m.group(2).split())
    return d


def check_build_parity():
    pro = parse_pro(os.path.join(SRC, 'CetAssistTool.pro'))
    files = []
    for k in ('SOURCES', 'HEADERS', 'FORMS', 'RC_FILE', 'RESOURCES'):
        files.extend(pro.get(k, []))

    for f in sorted(set(files)):
        if not os.path.exists(os.path.join(SRC, f)):
            add('🔴', f'[G] .pro 引用的 {f} 不存在于 {SRC}')

    cm = read(os.path.join(SRC, 'CMakeLists.txt'))
    glob_exts = set(re.findall(r'\*\.(\w+)', cm))
    for f in sorted(set(files)):
        ext = f.rsplit('.', 1)[-1]
        if ext in glob_exts:
            continue
        if re.search(rf'\b{re.escape(f)}\b', cm):
            continue
        add('🟡', f'[G] .pro 的 {f}（.{ext}）未被子 CMake GLOB 覆盖（CMake 可能漏编）')


# ---- H. 信息性：游离文件 ----
def check_stray():
    for f in sorted(os.listdir(SRC)):
        if f.endswith('.user'):
            info(f'[H] 游离文件（本地环境，通常不入库）：CetAssistTool/{f}')


def main():
    for fn in (check_pairing, check_files_list, check_version_chain,
               check_release_code, check_iss_paths, check_release,
               check_build_parity, check_stray):
        try:
            fn()
        except Exception as e:  # 检查函数自身出错也要暴露
            add('🟡', f'[!] {fn.__name__} 执行异常：{e}')

    print('=== CetAssistTool 一致性检查（doc_check.py）===')
    for sev, msg in problems:
        print(f'{sev} {msg}')
    for msg in infos:
        print(f'ℹ️  {msg}')

    n_fatal = sum(1 for s, _ in problems if s == '🔴')
    n_warn = sum(1 for s, _ in problems if s == '🟡')
    print('-' * 48)
    print(f'问题数：🔴 {n_fatal}   🟡 {n_warn}')

    if not problems:
        print('✅ 通过')
        return 0
    print('❌ 未通过')
    return 1


if __name__ == '__main__':
    sys.exit(main())
