"""Create an offline one-file HTML distribution from the checked source."""
from pathlib import Path
import argparse
ROOT=Path(__file__).resolve().parents[1]
def build(path):
    demo=ROOT/"demo"
    html=(demo/"index.html").read_text()
    html=html.replace('<link rel="stylesheet" href="style.css">','<style>\n'+(demo/"style.css").read_text()+'\n</style>')
    for js in ("model.js","app.js"):
        source=(demo/js).read_text()
        assert "</script" not in source.lower()
        html=html.replace('<script defer src="'+js+'"></script>','<script defer>\n'+source+'\n</script>')
    # Inline defer is ignored for classic scripts; run both at end of body.
    import re
    scripts=re.findall(r'<script defer>.*?</script>',html,flags=re.S)
    assert len(scripts)==2
    for s in scripts:html=html.replace(s,"",1)
    html=html.replace("</body>","\n".join(s.replace("<script defer>","<script>") for s in scripts)+"\n</body>")
    notice=(ROOT/"LICENSE").read_text().replace("--", "—")
    html=html.replace("<!doctype html>","<!doctype html>\n<!--\n"+notice+"\n-->")
    Path(path).write_text(html,encoding="utf-8")
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("output");build(parser.parse_args().output)
