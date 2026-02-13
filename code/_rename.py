"""Bulk rename MESP -> AUREXIS across all source files."""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
EXTS = ('.py', '.html', '.js', '.txt', '.md', '.json', '.bat', '.csv')
SKIP = ('_rename.py',)

count = 0
for dirpath, dirnames, filenames in os.walk(ROOT):
    # Skip .git
    dirnames[:] = [d for d in dirnames if d != '.git']
    for fname in filenames:
        if fname in SKIP:
            continue
        if not any(fname.endswith(ext) for ext in EXTS):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            if 'MESP' in content or 'mesp' in content:
                new_content = content.replace('MESP', 'AUREXIS').replace('mesp', 'aurexis')
                with open(fpath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                count += 1
                print(f'  Renamed: {os.path.relpath(fpath, ROOT)}')
        except Exception as e:
            print(f'  SKIP: {fname} ({e})')

# Also rename in parent directory docs
PARENT = os.path.dirname(ROOT)
for fname in os.listdir(PARENT):
    fpath = os.path.join(PARENT, fname)
    if not os.path.isfile(fpath):
        continue
    if not any(fname.endswith(ext) for ext in EXTS):
        continue
    try:
        with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        if 'MESP' in content or 'mesp' in content:
            new_content = content.replace('MESP', 'AUREXIS').replace('mesp', 'aurexis')
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            count += 1
            print(f'  Renamed: ../{fname}')
    except Exception as e:
        print(f'  SKIP: {fname} ({e})')

print(f'\nDone. {count} files updated.')
