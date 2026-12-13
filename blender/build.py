"""// MAGI"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from studio import finish, palette
from room import build_room
from alcove import furnish_alcove
from craft import furnish_shelf
from armor import armor_display
from study import desk
from instruments import instruments
from treasure import floor_furnishings

palette()
frame, shelf = build_room()
furnish_alcove(frame)
furnish_shelf(shelf)
armor_display(frame)
desk(frame)
instruments(frame)
floor_furnishings(frame)
finish()

"""// /MAGI"""
