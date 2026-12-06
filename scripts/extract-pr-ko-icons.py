# Pixel Remaster knocked-out and kneeling battle poses, and the menu item-type icons, for the Final Fantasy I, II and III
# editors. KO pose = "Down_00", kneeling (low HP) pose = "Dying_00", both 32x32 cells in the same character bundles
# extract-pr-sprites.py reads (bc_ff<n>_pNNN, bc_ff3_p022_c00 ... c03). Each pose is cut with one box shared by every
# character of all three games, so they line up: KO 30x17, kneeling 26x23, bottom edge = the cell's floor line.
# Item icons are the 12x12 sprites UI_Common_Icon01..42 of the ContentIconAtlas in ui_icons_assets_all (the same bundle in
# all three games). The master table "icon" maps id N to the inline tag (<IC_SRD> ...) the item names carry, and id N is
# sprite UI_Common_IconNN. The icons are greyscale; the game tints them. Status icons (UI_Condition_Icon01..13, 10x10) are
# saved too, under their own numbers. Colours are kept exact; every pixel's alpha is checked to be 0 or 255.
# Needs UnityPy and Pillow. Reads the games' files, writes only to the output folder.
# Usage: python extract-pr-ko-icons.py "<steamapps/common folder holding the three FINAL FANTASY ... PR folders>" pr-art-out
import glob
import os
import re
import sys
import UnityPy

KO_BOX = (1, 15, 31, 32)     # left, top, right, bottom inside the cell: union of every Down_00's bounding box
WEAK_BOX = (4, 9, 30, 32)    # same for Dying_00
GAMES = {
    'ff1': ('FINAL FANTASY PR/FINAL FANTASY_Data', {
        'p001': 'warrior', 'p002': 'thief', 'p003': 'monk', 'p004': 'red-mage', 'p005': 'white-mage', 'p006': 'black-mage',
        'p007': 'knight', 'p008': 'ninja', 'p009': 'master', 'p010': 'red-wizard', 'p011': 'white-wizard', 'p012': 'black-wizard'}),
    'ff2': ('FINAL FANTASY II PR/FINAL FANTASY II_Data', {
        'p001': 'firion', 'p002': 'maria', 'p003': 'guy', 'p004': 'minwu', 'p005': 'josef', 'p006': 'leila', 'p007': 'gordon',
        'p008': 'ricard', 'p009': 'leon', 'p010': 'scott'}),
    'ff3': ('FINAL FANTASY III PR/FINAL FANTASY III_Data', {
        'p001': 'warrior', 'p002': 'thief', 'p003': 'monk', 'p004': 'red-mage', 'p005': 'white-mage', 'p006': 'black-mage',
        'p007': 'knight', 'p008': 'ninja', 'p009': 'black-belt', 'p010': 'sage', 'p011': 'devout', 'p012': 'magus',
        'p013': 'ranger', 'p014': 'scholar', 'p015': 'geomancer', 'p016': 'dragoon', 'p017': 'viking', 'p018': 'bard',
        'p019': 'dark-knight', 'p020': 'evoker', 'p021': 'summoner',
        'p022_c00': 'onion-knight-0', 'p022_c01': 'onion-knight-1', 'p022_c02': 'onion-knight-2', 'p022_c03': 'onion-knight-3'}),
}
POSES = {'Down_00': ('ko', KO_BOX), 'Dying_00': ('weak', WEAK_BOX)}
# icon id (= UI_Common_IconNN) -> (file name, tag in the master "icon" table)
ICONS = {
    1: ('sword', 'IC_SRD'), 2: ('dark-sword', 'IC_DSRD'), 3: ('ninja-sword', 'IC_NSRD'), 4: ('katana', 'IC_KTN'),
    5: ('knife', 'IC_NIF'), 6: ('spear', 'IC_SPR'), 7: ('nunchaku', 'IC_NCK'), 8: ('axe', 'IC_AX'), 9: ('hammer', 'IC_HMR'),
    10: ('staff', 'IC_WND'), 11: ('rod', 'IC_ROD'), 12: ('bow', 'IC_BOW'), 13: ('arrow', 'IC_ARW'), 14: ('boomerang', 'IC_TRW'),
    15: ('shuriken', 'IC_SRK'), 16: ('harp', 'IC_HRP'), 17: ('bell', 'IC_BEL'), 18: ('claw', 'IC_CLW'), 19: ('whip', 'IC_WHP'),
    20: ('flail', 'IC_FLL'), 21: ('brush', 'IC_BRS'), 22: ('card', 'IC_GMB'), 23: ('scroll', 'IC_SCR'), 24: ('tool', 'IC_MCN'),
    25: ('book', 'IC_ABOK'), 26: ('clothes', 'IC_CLTH'), 27: ('armor', 'IC_ARMOR'), 28: ('armlet', 'IC_RING'),
    29: ('shield', 'IC_SHIELD'), 30: ('helmet', 'IC_HEAD'), 31: ('gloves', 'IC_GLOV'), 32: ('white-magic', 'IC_WMGC'),
    33: ('black-magic', 'IC_BMGC'), 34: ('summon-magic', 'IC_SMGC'), 35: ('time-magic', 'IC_TMGC'), 36: ('magic-other', 'IC_IMGC'),
    37: ('potion', 'IC_DRAG'), 38: ('tent', 'IC_TENTO'), 39: ('bag', 'IC_BAG'), 40: ('key-item', 'IC_IOBJ'),
    41: ('white-tome', 'IC_WBOK'), 42: ('black-tome', 'IC_BBOK'),
}


def two_level_alpha(im, what):
    assert set(im.getchannel('A').tobytes()) <= {0, 255}, what  # no half-transparent pixels


def bundles(common, folder, pattern):
    return sorted(glob.glob(f'{common}/{folder}/StreamingAssets/aa/StandaloneWindows64/{pattern}'))


common, out = sys.argv[1:3]

# Battle poses
for game, (folder, files) in GAMES.items():
    for kind, _ in POSES.values():
        os.makedirs(f'{out}/{kind}/{game}', exist_ok=True)
    done = 0
    for bundle in bundles(common, folder, f'bc_{game}_p*_assets_all_*.bundle'):
        found = re.match(rf'bc_{game}_(p\d+(?:_c\d+)?)_assets_all', os.path.basename(bundle))  # skips the _m / _t variants
        key = found and found.group(1)
        if key not in files:
            continue
        for o in UnityPy.load(bundle).objects:
            if o.type.name == 'Texture2D' and o.peek_name() in POSES:
                tex = o.read()
                kind, box = POSES[tex.m_Name]
                cell = tex.image.convert('RGBA')
                assert cell.size == (32, 32), (game, key)
                left, top, right, bottom = cell.getbbox()
                assert left >= box[0] and top >= box[1] and right <= box[2] and bottom <= box[3], (game, key, tex.m_Name, cell.getbbox())
                two_level_alpha(cell, (game, key, tex.m_Name))
                cell.crop(box).save(f'{out}/{kind}/{game}/{files[key]}.png', optimize=True)
                done += 1
    assert done == 2 * len(files), (game, done)
    print(game, done // 2, 'KO +', done // 2, 'kneeling')

# Icons: the bundle and the "icon" table are identical in all three games; read FF1's and check the others match.
seen = {}
for game, (folder, _) in GAMES.items():
    sprites = {}
    for o in UnityPy.load(bundles(common, folder, 'ui_icons_assets_all_*.bundle')[0]).objects:
        if o.type.name == 'Sprite':
            s = o.read()
            if s.m_Name.startswith(('UI_Common_Icon', 'UI_Condition_Icon')):
                sprites[s.m_Name] = s.image.convert('RGBA')
    table = None
    for o in UnityPy.load(bundles(common, folder, 'master_assets_all_*.bundle')[0]).objects:
        if o.type.name == 'TextAsset' and o.peek_name() == 'icon':
            script = o.read().m_Script
            table = script if isinstance(script, str) else script.decode()
    tags = dict(line.split(',') for line in table.strip().splitlines()[1:])
    for n, (_, tag) in ICONS.items():
        assert tags[str(n)] == f'<{tag}>', (game, n, tags[str(n)])
    key = {k: (v.size, v.tobytes()) for k, v in sprites.items()}
    if seen:
        assert key == seen, f'{game} icons differ from ff1'
        continue
    seen = key
    os.makedirs(f'{out}/icons/status', exist_ok=True)
    for n, (name, _) in ICONS.items():
        im = sprites[f'UI_Common_Icon{n:02d}']
        assert im.size == (12, 12), n
        two_level_alpha(im, n)
        im.save(f'{out}/icons/{name}.png', optimize=True)
    for n in range(1, 14):
        im = sprites[f'UI_Condition_Icon{n:02d}']
        two_level_alpha(im, n)
        im.save(f'{out}/icons/status/condition-{n:02d}.png', optimize=True)
    print(len(ICONS), 'item icons + 13 status icons')
print('icons identical in all three games')
