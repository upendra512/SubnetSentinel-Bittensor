"""Generate a static, timestamped read-only evidence dashboard, never a live monitor."""
import argparse
import html
import json
from pathlib import Path


def render(report):
    requested=report["requested"]
    if not isinstance(requested,list) or not 1<=len(requested)<=3 or len(set(requested))!=len(requested):
        raise ValueError("invalid requested subnets")
    if report.get("source")!="live":
        raise ValueError("only live-origin observations may be used in this evidence view")
    observations={r["netuid"]:r for r in report["observations"]}
    failures={r["netuid"]:r for r in report["failures"]}
    if set(observations)&set(failures) or set(observations)|set(failures)!=set(requested):
        raise ValueError("missing or contradictory subnet evidence")
    if bool(report["complete"])!= (not failures):
        raise ValueError("inconsistent completion flag")
    def esc(x): return html.escape(str(x),quote=True)
    cards=[]
    for n in requested:
        if n in observations:
            r=observations[n]
            if r["source"]!="live" or type(r["neuron_count"]) is not int or r["neuron_count"]<=0:
                raise ValueError("invalid observation")
            cards.append(f'<article><p class="label">SUBNET {esc(n)}</p><h2>{esc(r["neuron_count"]):s}</h2><p>Reported neurons</p><p class="meta">{esc(r["read_elapsed_ms"])} ms read · SDK {esc(r["sdk_version"])}</p><p class="meta">{esc(r["observed_at"])}</p></article>')
        else:
            cards.append(f'<article><p class="label">SUBNET {esc(n)}</p><h2>Unavailable</h2><p>{esc(failures[n]["error_type"])}</p></article>')
    url=report.get("workflow_run","")
    link=f'<a href="{esc(url)}">Verify GitHub Actions evidence</a>' if url.startswith("https://github.com/upendra512/SubnetSentinel-Bittensor/actions/runs/") else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SubnetSentinel · Evidence</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#0b1220;color:#e9f3ff;font:16px system-ui;min-height:100vh}}main{{max-width:1100px;margin:auto;padding:64px 24px}}h1{{font-size:clamp(30px,5vw,58px);margin:0 0 16px}}.label{{font-size:12px;font-weight:700;letter-spacing:.1em;color:#52e4c1}}.meta{{font-size:13px;color:#a8bbcf;overflow-wrap:anywhere}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px;margin:32px 0}}article{{background:#16233a;border:1px solid #314764;border-radius:18px;padding:24px}}h2{{font-size:42px;margin:10px 0}}a{{color:#52e4c1}}.notice{{color:#b7c9db;max-width:780px;line-height:1.6}}</style></head><body><main>
    <p class="label">SUBNETSENTINEL / FINNEY</p><h1>Network evidence</h1><p class="notice">Historical read-only SDK capture · {len(observations)} of {len(requested)} observations successful. Not a real-time monitor. Neuron counts do not establish miner health.</p><div class="grid">{"".join(cards)}</div>{link}</main></body></html>"""


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(render(json.loads(a.report.read_text())),encoding="utf-8")
