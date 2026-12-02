"""Lee tablas HTML del banco de series (WFServlet) como lista de filas de celdas, respetando colspan."""
import re, html


def filas(path):
    t = open(path, encoding="latin1").read()
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S | re.I):
        celdas = []
        for attrs, x in re.findall(r"<t[dh]([^>]*)>(.*?)</t[dh]>", r, re.S | re.I):
            v = html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ").strip()
            m = re.search(r'colspan="?(\d+)', attrs, re.I)
            celdas += [v] * (int(m.group(1)) if m else 1)
        if any(celdas):
            out.append(celdas)
    return out
