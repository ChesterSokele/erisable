import re, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NEW_BLOCK = (
    '  <!-- Favicon -->\n'
    '  <link rel="icon" href="favicon.ico" sizes="any">\n'
    '  <link rel="icon" type="image/png" sizes="32x32" href="images/favicon-32x32.png">\n'
    '  <link rel="icon" type="image/png" sizes="16x16" href="images/favicon-16x16.png">\n'
    '  <link rel="apple-touch-icon" sizes="180x180" href="images/apple-touch-icon.png">\n'
    '  <link rel="manifest" href="site.webmanifest">'
)

# Matches an existing single favicon <link> line, with or without a preceding "<!-- Favicon -->" comment
PATTERN = re.compile(
    r'(?:\s*<!--\s*Favicon\s*-->\s*\n)?\s*<link rel="icon"[^>]*>',
    re.IGNORECASE,
)

changed = []
for path in glob.glob(os.path.join(ROOT, "*.html")):
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    matches = list(PATTERN.finditer(content))
    if not matches:
        print("NO MATCH:", path)
        continue

    # Replace only the first favicon link block, in case of duplicates
    m = matches[0]
    new_content = content[: m.start()] + "\n" + NEW_BLOCK + content[m.end() :]
    if new_content != content:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        changed.append(os.path.basename(path))

print("Updated:", len(changed))
for c in changed:
    print(" -", c)
