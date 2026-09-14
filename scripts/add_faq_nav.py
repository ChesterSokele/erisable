import re, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

changed = []
skipped = []
for path in glob.glob(os.path.join(ROOT, "*.html")):
    name = os.path.basename(path)
    if name in ("faq.html", "google-verification.html"):
        continue
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    if 'href="faq.html"' in content:
        skipped.append((name, "already has faq link"))
        continue

    lines = content.split("\n")
    out = []
    inserted = False
    for line in lines:
        if not inserted and re.search(r'<li>\s*<a href="contact\.html"', line):
            indent = re.match(r"^(\s*)", line).group(1)
            out.append(f'{indent}<li><a href="faq.html">FAQ</a></li>')
            inserted = True
        out.append(line)

    if inserted:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(out))
        changed.append(name)
    else:
        skipped.append((name, "no contact.html nav <li> found"))

print("Changed:", len(changed))
for c in changed:
    print(" -", c)
print("Skipped:", len(skipped))
for s in skipped:
    print(" -", s)
