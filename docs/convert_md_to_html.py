#!/usr/bin/env python3
"""将 CetAssistTool 的 Markdown 文档转换为符合 CLAUDE.md 规范的 HTML。"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import markdown
import re
import os

_CSS = """
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            background: #fafafa;
            color: #1e2a3e;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif;
            line-height: 1.7;
            font-size: 15px;
        }
        #doc-container {
            max-width: 1000px;
            margin: 0 auto;
            padding: 40px 24px 60px;
        }
        h1 {
            font-size: 2em;
            border-bottom: 2px solid #e2e8f0;
            padding-bottom: 12px;
            margin-bottom: 24px;
            color: #1e2a3e;
        }
        h2 {
            font-size: 1.5em;
            margin-top: 36px;
            margin-bottom: 16px;
            color: #2c3e50;
            border-bottom: 1px solid #edf2f7;
            padding-bottom: 8px;
        }
        h3 {
            font-size: 1.2em;
            margin-top: 28px;
            margin-bottom: 12px;
            color: #3b3f46;
        }
        h4 {
            font-size: 1.05em;
            margin-top: 20px;
            margin-bottom: 8px;
            color: #4a5568;
        }
        p { margin-bottom: 14px; }
        ul, ol { margin-bottom: 14px; padding-left: 28px; }
        li { margin-bottom: 6px; }
        a { color: #3182ce; text-decoration: none; }
        a:hover { text-decoration: underline; }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 18px;
            background: #fff;
            border: 1px solid #e2e8f0;
            border-radius: 6px;
            overflow: hidden;
        }
        th, td {
            padding: 10px 14px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }
        th {
            background: #f6f8fa;
            font-weight: 600;
            color: #2d3748;
        }
        tr:last-child td { border-bottom: none; }
        tr:nth-child(even) td { background: #fafbfc; }

        blockquote {
            border-left: 4px solid #3182ce;
            padding: 10px 18px;
            margin-bottom: 14px;
            background: #f0f4f8;
            color: #4a5568;
        }

        hr {
            border: none;
            border-top: 1px solid #e2e8f0;
            margin: 28px 0;
        }

        pre {
            position: relative;
            background: #1e1e1e;
            border-radius: 8px;
            padding: 18px;
            overflow-x: auto;
            margin-bottom: 18px;
        }
        pre code {
            color: #abb2bf;
            font-family: "Cascadia Code", "Fira Code", "Consolas", "Courier New", monospace;
            font-size: 13px;
            line-height: 1.55;
        }

        #doc-content code:not(pre code) {
            background: #f0f4f8 !important;
            color: #c7254e !important;
            font-family: "Cascadia Code", "Fira Code", "Consolas", "Courier New", monospace;
            font-size: 0.9em;
            padding: 2px 6px;
            border-radius: 4px;
        }

        .code-block-wrapper { position: relative; }
        .copy-code-btn {
            position: absolute;
            top: 8px;
            right: 10px;
            background: rgba(255,255,255,0.1);
            border: 1px solid rgba(255,255,255,0.2);
            color: #abb2bf;
            cursor: pointer;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 12px;
            font-family: inherit;
            opacity: 0.6;
            transition: opacity 0.2s;
        }
        .copy-code-btn:hover { opacity: 1; background: rgba(255,255,255,0.18); }

        .toolbar {
            display: flex;
            justify-content: flex-end;
            margin-bottom: 12px;
        }
        .copy-all-btn {
            background: #3182ce;
            color: #fff;
            border: none;
            padding: 8px 20px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            font-family: inherit;
            transition: background 0.2s;
        }
        .copy-all-btn:hover { background: #2b6cb0; }

        #toast {
            position: fixed;
            bottom: 40px;
            left: 50%;
            transform: translateX(-50%);
            background: #1e2a3e;
            color: #fff;
            padding: 10px 28px;
            border-radius: 8px;
            font-size: 14px;
            opacity: 0;
            transition: opacity 0.3s;
            pointer-events: none;
            z-index: 9999;
        }
        #toast.show { opacity: 1; }

        .footer {
            margin-top: 48px;
            padding-top: 18px;
            border-top: 1px solid #e2e8f0;
            color: #a0aec0;
            font-size: 13px;
            text-align: center;
        }

        .mermaid-text {
            background: #f6f8fa;
            border: 1px solid #e2e8f0;
            border-radius: 6px;
            padding: 16px 20px;
            font-family: "Cascadia Code", "Fira Code", "Consolas", "Courier New", monospace;
            font-size: 13px;
            white-space: pre;
            overflow-x: auto;
            margin-bottom: 18px;
            line-height: 1.5;
        }

        @media (max-width: 680px) {
            #doc-container { padding: 20px 14px 40px; }
            h1 { font-size: 1.5em; }
            pre { padding: 12px; }
        }
"""

_JS = """
    hljs.highlightAll();

    document.querySelectorAll('#doc-content pre').forEach(function(pre) {
        var wrapper = document.createElement('div');
        wrapper.className = 'code-block-wrapper';
        pre.parentNode.insertBefore(wrapper, pre);
        wrapper.appendChild(pre);

        var btn = document.createElement('button');
        btn.className = 'copy-code-btn';
        btn.innerHTML = '&#x1F4CB; \\u590d\\u5236';
        btn.onclick = function() {
            var code = pre.querySelector('code') || pre;
            navigator.clipboard.writeText(code.textContent).then(function() {
                showToast('&#x2705; \\u5df2\\u590d\\u5236\\u4ee3\\u7801\\u5757');
            });
        };
        wrapper.appendChild(btn);
    });

    function copyFullText() {
        var content = document.getElementById('doc-content');
        navigator.clipboard.writeText(content.innerText).then(function() {
            showToast('&#x2705; \\u5df2\\u590d\\u5236\\u5168\\u6587');
        });
    }

    function showToast(msg) {
        var t = document.getElementById('toast');
        t.innerHTML = msg;
        t.classList.add('show');
        setTimeout(function() { t.classList.remove('show'); }, 2000);
    }
"""


def build_html(title, body):
    """组装完整 HTML 文档（手动拼接，避免 format() 转义问题）。"""
    lines = []
    lines.append('<!DOCTYPE html>')
    lines.append('<html lang="zh-CN">')
    lines.append('<head>')
    lines.append('    <meta charset="UTF-8">')
    lines.append('    <meta name="viewport" content="width=device-width, initial-scale=1.0">')
    lines.append(f'    <title>{title}</title>')
    lines.append('    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-dark.min.css">')
    lines.append('    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>')
    lines.append('    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/cpp.min.js"></script>')
    lines.append('    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/xml.min.js"></script>')
    lines.append('    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/shell.min.js"></script>')
    lines.append('    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/powershell.min.js"></script>')
    lines.append('    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/makefile.min.js"></script>')
    lines.append('    <style>')
    lines.append(_CSS)
    lines.append('    </style>')
    lines.append('</head>')
    lines.append('<body>')
    lines.append('<div id="doc-container">')
    lines.append('    <div class="toolbar"><button class="copy-all-btn" onclick="copyFullText()">&#x1F4CB; 复制全文</button></div>')
    lines.append('    <div id="doc-content">')
    lines.append(body)
    lines.append('    </div>')
    lines.append('    <div class="footer">&#x1F4C4; 文档转换 &middot; 笔名 CetXiyuan</div>')
    lines.append('</div>')
    lines.append('<div id="toast"></div>')
    lines.append('<script>')
    lines.append(_JS)
    lines.append('</script>')
    lines.append('</body>')
    lines.append('</html>')
    return '\n'.join(lines)


MD_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_DIR = os.path.join(MD_DIR, 'html')

FILES = [
    'CetAssistTool_架构设计.md',
    'CetAssistTool_API参考.md',
    'CetAssistTool_构建与运行指南.md',
    'CetAssistTool_维护者指南.md',
]


def convert_md_to_html(md_path):
    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()

    title_match = re.search(r'^#\s+(.+)$', md_text, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else 'CetAssistTool 文档'

    extensions = ['extra', 'codehilite', 'toc', 'tables', 'fenced_code']
    body = markdown.markdown(md_text, extensions=extensions)

    return build_html(title, body)


def main():
    os.makedirs(HTML_DIR, exist_ok=True)

    for fname in FILES:
        md_path = os.path.join(MD_DIR, fname)
        html_path = os.path.join(HTML_DIR, fname.replace('.md', '.html'))

        if not os.path.exists(md_path):
            print(f'SKIP: {md_path} not found')
            continue

        html = convert_md_to_html(md_path)
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f'OK: {html_path}')


if __name__ == '__main__':
    main()
