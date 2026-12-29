"""Only the map scale and secondary water effects run in Sandbox."""
from build_config import GAME, SRC, init, shutil


def export():
    folder = GAME / 'lua' / 'autorun'
    folder.mkdir(parents=True, exist_ok=True)
    for name in ('nau_scale.lua', 'nau_reservoirs.lua'):
        shutil.copy2(SRC / name, folder / name)


if __name__ == '__main__':
    init()
    export()
