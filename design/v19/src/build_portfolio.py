"""Build the portfolio and poster PDFs, filling the confirmatory pages when real results exist.

    python design/v19/src/build_portfolio.py            # development-only pages if no results yet
    python design/v19/src/make_results_figures.py --scores SCORES.csv && python design/v19/src/build_portfolio.py

Real figures are design/v19/figures/fig_conf_*.svg plus results_numbers.json. Demo figures (figures/demo/) are
never used. The built HTML goes to build/ and the sources stay untouched.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
BUILD = os.path.join(HERE, "..", "build")
os.makedirs(BUILD, exist_ok=True)
nums_path = os.path.join(FIG, "results_numbers.json")
have = os.path.exists(nums_path)
nums = json.load(open(nums_path)) if have else None
if have and nums.get("demo"):
    sys.exit("REFUSED: results_numbers.json is a demo file.")


def sub(html, tag, new):
    pat = re.compile(rf"<!--{tag}_START-->.*?<!--{tag}_END-->", re.S)
    if not pat.search(html):
        sys.exit(f"marker {tag} missing in source")
    return pat.sub(lambda m: new, html)


def pct(k):
    e, lo, hi = nums[k]
    return f"{e:.1%} (95% interval {lo:.1%} to {hi:.1%})"


def fig_html(name, caption):
    """A figure with its caption, or nothing when the figure file was not produced."""
    if not os.path.exists(os.path.join(FIG, name + ".svg")):
        return ""
    return (f'<figure><img src="../figures/{name}.svg" alt="{caption}" style="width:100%">'
            f'<figcaption>{caption}</figcaption></figure>')


def img(name, alt):
    return f'<img src="../figures/{name}.svg" alt="{alt}" style="width:100%">'


src = {n: open(os.path.join(HERE, n)).read() for n in ("portfolio.html", "poster.html")}
if have:
    primary = nums["primary_arm_b_minus_idw_miss_usg_smoke"]
    page = f"""<section class="page">
  <div class="head"><span>Results: confirmatory test, 2021–2025</span><span>8</span></div>
  <h2>{nums['verdict_sentence']}</h2>
  <p class="small">AI minus IDW, missed high days on smoke-supported site-days: {primary[0]*100:+.1f} points
  (95% interval {primary[1]*100:+.1f} to {primary[2]*100:+.1f}). Scorer file: {nums['source']}.</p>
  {fig_html('fig_conf_3_miss_false_alarm', '<b>Figure 3.</b> Miss rate and false-alarm rate with 95% intervals from the scorer.')}
  <div class="cols" style="margin-top:14pt">
    {fig_html('fig_conf_4_calibration', '<b>Figure 4.</b> Mean error by EPA air-quality category of the measured value.')}
    {fig_html('fig_conf_5_masked', '<b>Figure 5.</b> Masked against unmasked conditions.')}
  </div>
</section>"""
    src["portfolio.html"] = sub(src["portfolio.html"], "CONF_PAGE", page)
    poster = (f'<figure style="margin:0">{img("fig_conf_3_miss_false_alarm_poster", "Confirmatory result")}</figure>'
              f'<p class="small">{nums["verdict_sentence"]} AI minus IDW: {primary[0]*100:+.1f} points '
              f'(95% interval {primary[1]*100:+.1f} to {primary[2]*100:+.1f}).</p>')
    src["poster.html"] = sub(src["poster.html"], "CONF_POSTER", poster)
    print("confirmatory results filled from", nums["source"])
else:
    print("no results_numbers.json: confirmatory pages stay as reserved frames")
for n, h in src.items():
    h = h.replace('href="base.css"', f'href="{os.path.relpath(os.path.join(HERE, "base.css"), BUILD)}"')
    open(os.path.join(BUILD, "_" + n), "w").write(h)
print("now run: python design/v19/src/render.py --built")
