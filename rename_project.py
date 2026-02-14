
import os

ROOT = r"C:\Users\Laptronics.co\.gemini\antigravity\scratch\MESP-System"
EXTS = ('.py', '.html', '.js', '.txt', '.md', '.json', '.bat', '.csv', '.css')
SKIP_DIRS = ('.git', '__pycache__', '.gemini')

def rename_content():
    count = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        # Skip hidden/blacklisted directories
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        
        for fname in filenames:
            if not any(fname.endswith(ext) for ext in EXTS):
                continue
                
            fpath = os.path.join(dirpath, fname)
            try:
                with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Check for any variation of MESP or AUREXIS
                if any(x in content.upper() for x in ['MESP', 'AUREXIS']):
                    new_content = content
                    # Case sensitive replacements for common variations
                    replacements = {
                        'MESP': 'HANGES',
                        'mesp': 'hanges',
                        'AUREXIS': 'HANGES',
                        'aurexis': 'hanges',
                        'Mesp': 'Hanges',
                        'Aurexis': 'Hanges'
                    }
                    for old, new in replacements.items():
                        new_content = new_content.replace(old, new)
                    
                    if new_content != content:
                        with open(fpath, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        count += 1
                        print(f"Updated: {os.path.relpath(fpath, ROOT)}")
            except Exception as e:
                print(f"Error processing {fpath}: {e}")
    
    print(f"\nRenaming complete. {count} files updated.")

if __name__ == "__main__":
    rename_content()
