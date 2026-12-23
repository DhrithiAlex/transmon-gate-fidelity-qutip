"""Bundle the same verified browser model as a single offline HTML file."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
demo=ROOT/"demo";s=(demo/"index.html").read_text()
s=s.replace('<link rel="stylesheet" href="style.css">','<style>\n'+(demo/"style.css").read_text()+'\n</style>')
scripts='<script>\n'+(demo/"model.js").read_text()+'\n</script>\n<script>\n'+(demo/"app.js").read_text()+'\n</script>'
s=s.replace('<script defer src="model.js"></script><script defer src="app.js"></script>','')
s=s.replace('</body>',scripts+'\n</body>')
s=s.replace('<!doctype html>','<!doctype html>\n<!--\n'+(ROOT/"LICENSE").read_text()+'\n-->')
out=Path(sys.argv[1]) if len(sys.argv)>1 else demo/"standalone.html"
out.write_text(s)
