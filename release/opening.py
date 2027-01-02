"""Show the measured comparison and direct access to the saved cases."""
from pathlib import Path

page = Path("website/dist/index.html")
html = page.read_text()
evidence = Path("FINDINGS.md").read_text()
assert all(value in evidence for value in ('10 of 12', '0.399', 'trmm-opt'))
start = html.index('          <p><a class="opening-jump"')
end = html.index('          <section class="saved"', start)
background = html[start:end]
old_action = '          <p><a class="opening-jump" href="#bench">Compare saved kernels</a></p>\n'
assert background.count(old_action) == 1
opening = '''          <p class="opening-result">Refitting our model with 10 labeled designs beat a constant offset on <strong>10 of 12 held-out kernels</strong>. The offset won on the other two. This test used a small tree model.</p>
          <p><a class="opening-jump" href="#bench">Compare saved kernels</a></p>
          <details>
            <summary>See the setup, error difference and uncertainty</summary>
'''
opening += background.replace(old_action, "", 1) + "          </details>\n"
html = html[:start] + opening + html[end:]
target = 'id="bench"'
assert html.count(target) == 1
target_at = html.index(target)
tag = html[html.rfind("<", 0, target_at):html.index(">", target_at)]
if 'tabindex="-1"' not in tag:
    html = html.replace(target, target + ' tabindex="-1"', 1)
page.write_text(html)
