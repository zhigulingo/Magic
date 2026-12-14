"""Import original ChatGPT sprites from zhigulingo/design-assets into scene-ready sprites.

GitHub is the single source of graphics: point this at a checkout of design-assets
(branch chatgpt/office-scene) and it writes downsampled sprites, sized for the scene at its
final resolution (5 px per scene pixel), to tools/art/sprites/, plus sprites.json with the
source commit and blob SHA of every file.

    python3 tools/art/import_assets.py /path/to/design-assets [commit]

Object sprites (projects/office-scene/objects/<id>.png or <id>.vN.png, keyed by the stable IDs of
the object catalog) are fitted into their slot from tools/art/sprites/slots.json, keeping the aspect ratio, and written to
tools/art/sprites/objects/<id>.png; office_v2.py then hides the old scene pixels of every
object that has one and anchors the sprite bottom-centre in its box.
"""
import json
import pathlib
import subprocess
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'tools' / 'art' / 'sprites'
S = 5  # final pixels per scene pixel

# id: (source path, crop box or None for the alpha bounds, width in scene px, vertical squash)
SPRITES = {
    'jacket_on_pouf': ('projects/office-scene/sprites/jacket-on-pouf.png', None, 23, 1.0),
    'mustard_pouf': ('projects/sude-interior/source/mustard_cube_pouf.png', None, 17, 1.0),        # the pouf alone: the jacket is on Sude
    'kilim_rug': ('projects/sude-interior/source/kilim_rug.png', None, 33, .48),            # lying on the floor, seen at a low angle
    'tokyo_torii': ('projects/sude-interior/source/tokyo_torii_souvenir.png', None, 9.5, 1.0),
    'redbull_trophy': ('projects/sude-interior/source/red_bull_basement_trophy.png', None, 7.5, 1.0),
    'study_books': ('projects/sude-interior/source/study_books_shelf.png', (210, 346, 720, 812), 10.5, 1.0),   # the four books only
    'girco_notebook': ('projects/sude-interior/source/girco_notebook.png', None, 5.5, 1.0),
    'challenger_card': ('projects/sude-interior/source/challenger_card.png', None, 8.5, 1.0),
    # native pixel art: copied 1:1 and scaled in the scene with nearest-neighbour (width None)
    'backpack_closed': ('projects/office-scene/backpack/backpack_closed.png', None, None, 1.0),
    'ipad_rear': ('projects/office-scene/ipad/ipad_rear.png', None, 24, 1.0),               # Sude's iPad + Magic Keyboard, back to the viewer
}


OBJECTS_DIR = 'projects/office-scene/objects'


def git_bytes(repo, commit, path):
    return subprocess.check_output(['git', '-C', str(repo), 'show', f'{commit}:{path}'])


def objects(repo, commit):
    """Every <id>.png (or its newest <id>.vN.png) delivered to the objects folder, fitted into its slot at 5 px per scene px."""
    names = subprocess.check_output(['git', '-C', str(repo), 'ls-tree', '--name-only', commit, f'{OBJECTS_DIR}/'],
                                    text=True).split()
    slots = json.loads((OUT / 'slots.json').read_text())['slots']
    latest = {}
    for path in sorted(n for n in names if n.endswith('.png')):
        stem = pathlib.PurePosixPath(path).stem
        oid, _, ver = stem.partition('.v')
        rank = int(ver) if ver.isdigit() else 1
        if oid in latest and latest[oid][0] >= rank:
            continue
        latest[oid] = (rank, path)
    out = OUT / 'objects'
    out.mkdir(parents=True, exist_ok=True)
    meta = {}
    for oid, (_, path) in sorted(latest.items()):
        if oid not in slots:
            print(f'skip {path}: no slot for this ID')
            continue
        slot = slots[oid]
        if 'file' in slot:                                          # a specific delivered version is pinned
            path = f'{OBJECTS_DIR}/{slot["file"]}'
        x0, y0, x1, y1 = slot['box_scene']
        tmp = out / f'.{oid}.src.png'
        tmp.write_bytes(git_bytes(repo, commit, path))
        im = Image.open(tmp).convert('RGBA')
        tmp.unlink()
        box = im.split()[3].point(lambda v: 255 if v > 32 else 0).getbbox()
        im = im.crop(box)
        k = min((x1 - x0) * S / im.width, (y1 - y0) * S / im.height)
        w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
        sp = im.resize((w, h), Image.LANCZOS)
        sp.putalpha(sp.split()[3].point(lambda v: 0 if v < 96 else 255))
        sp.save(out / f'{oid}.png')
        meta[oid] = {'source': path, 'blob_sha': blob_sha(repo, commit, path), 'crop': list(box),
                     'size': [w, h], 'box_scene': [x0, y0, x1, y1]}
        if 'anchor' in slot:
            meta[oid]['anchor'] = slot['anchor']
        print(f'object {oid}: {path} -> {w}x{h} in box {x0},{y0},{x1},{y1}')
    return meta


# Pre-rendered art packs from ChatGPT (sprites already at their final size in the scene). A pack sprite
# replaces the fitted import only if it has exactly the same size, i.e. the slot has not changed since.
PACKS = ['projects/office-scene/office_v4']
PACK_NAMES = {'jacket': 'mustard_pouf', 'kilim': 'kilim_rug', 'torii': 'tokyo_torii', 'redbull': 'redbull_trophy',
              'books': 'study_books', 'girconote': 'girco_notebook', 'card': 'challenger_card',
              'backpack': 'backpack_closed', 'ipad-sude': 'ipad_rear'}


# Pixel renders ChatGPT made for one exact spot, copied byte for byte (they must have exactly this size):
# the pin at its 50x50 touch area, and Sude's exam-day outfit at the chibi's native 44x64.
RENDERS = [('projects/office-scene/exam_review/pin.png', 'objects/pin.png', (50, 50)),
           ('projects/office-scene/characters/sude-exam.png', 'sude-exam.png', (44, 64))]


def renders(repo, commit, meta):
    import hashlib, io
    for path, target, size in RENDERS:
        data = git_bytes(repo, commit, path)
        with Image.open(io.BytesIO(data)) as im:
            if im.size != size or im.mode != 'RGBA':
                raise SystemExit(f'{path}: expected {size} RGBA, got {im.size} {im.mode}')
        (OUT / target).write_bytes(data)
        record = {'source': path, 'blob_sha': blob_sha(repo, commit, path), 'sha256': hashlib.sha256(data).hexdigest(),
                  'size': list(size), 'render': True}
        if target == 'objects/pin.png':
            meta['objects']['pin']['render'] = record
        else:
            meta['sprites'][pathlib.Path(target).stem] = record
        print(f'render {target}: {path}')


def packs(repo, commit, meta):
    for pack in PACKS:
        try:
            manifest = json.loads(git_bytes(repo, commit, f'{pack}/manifest.json'))
        except subprocess.CalledProcessError:
            continue
        for f in manifest['files']:
            if not f.get('path'):
                continue
            oid = f['id']
            sid = PACK_NAMES.get(oid)
            target = OUT / f'{sid}.png' if sid else OUT / 'objects' / f'{oid}.png'
            entry = meta['sprites'].get(sid) if sid else meta['objects'].get(oid)
            if entry is None or not target.exists():
                print(f'pack {pack}: skip {oid}, no such sprite here')
                continue
            path = f'{pack}/{f["path"]}'
            tmp = target.with_suffix('.pack.png')
            tmp.write_bytes(git_bytes(repo, commit, path))
            sp = Image.open(tmp)
            if sp.size != Image.open(target).size:
                print(f'pack {pack}: skip {oid}, {sp.size} does not match the slot {Image.open(target).size}')
                tmp.unlink()
                continue
            tmp.replace(target)
            entry['render'] = {'source': path, 'blob_sha': blob_sha(repo, commit, path), 'sha256': f.get('sha256')}
            print(f'pack {pack}: {oid} -> {target.name}')


def blob_sha(repo, commit, path):
    return subprocess.check_output(['git', '-C', str(repo), 'rev-parse', f'{commit}:{path}'], text=True).strip()


def main():
    repo = pathlib.Path(sys.argv[1])
    commit = sys.argv[2] if len(sys.argv) > 2 else subprocess.check_output(
        ['git', '-C', str(repo), 'rev-parse', 'origin/chatgpt/office-scene'], text=True).strip()
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {'source_repo': 'zhigulingo/design-assets', 'source_branch': 'chatgpt/office-scene', 'source_commit': commit, 'sprites': {}}
    for sid, (path, box, w_scene, squash) in SPRITES.items():
        raw = git_bytes(repo, commit, path)
        tmp = OUT / f'.{sid}.src.png'
        tmp.write_bytes(raw)
        im = Image.open(tmp).convert('RGBA')
        tmp.unlink()
        if box is None:
            box = im.split()[3].point(lambda v: 255 if v > 32 else 0).getbbox()
        im = im.crop(box)
        if w_scene is None:                                         # native pixel art: keep every pixel as delivered
            im.save(OUT / f'{sid}.png')
            meta['sprites'][sid] = {'source': path, 'blob_sha': blob_sha(repo, commit, path), 'crop': list(box),
                                    'size': list(im.size), 'native': True}
            print(f'{sid}: {path} -> {im.size[0]}x{im.size[1]} (native)')
            continue
        w = round(w_scene * S)
        h = max(1, round(im.height * w / im.width * squash))
        sp = im.resize((w, h), Image.LANCZOS)
        a = sp.split()[3].point(lambda v: 0 if v < 96 else 255)     # crisp silhouette, no halo
        sp.putalpha(a)
        sp.save(OUT / f'{sid}.png')
        meta['sprites'][sid] = {'source': path, 'blob_sha': blob_sha(repo, commit, path), 'crop': list(box),
                                'size': [w, h], 'scene_width': w_scene}
        print(f'{sid}: {path} -> {w}x{h}')
    meta['objects'] = objects(repo, commit)
    packs(repo, commit, meta)
    renders(repo, commit, meta)
    (OUT / 'sprites.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
