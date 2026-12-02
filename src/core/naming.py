# -------------------------------------
#
#       Import Modules
#
# -------------------------------------

import re

# -------------------------------------
#
#       Export Config
#
# -------------------------------------

__all__ = [
    'mbr_util_natural_key',
    'mbr_util_get_naming_variables',
]

# -------------------------------------
#
#       Functions
#
# -------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_util_natural_key(text):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', text)]

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_util_get_naming_variables(dept='layout'):

    # Naming Conventions
    layout_conventions = 'T400_000_Layout_v001_00'
    anim_blocking_conventions = 'T400_000_Blocking_v001_00'
    anim_spline_conventions = 'T400_000_Spline_v001_00'
    anim_final_conventions = 'T400_000_Final'

    # Conventions Length
    layout_length = len(layout_conventions)
    anim_blocking_length = len(anim_blocking_conventions)
    anim_spline_length = len(anim_spline_conventions)
    anim_final_length = len(anim_final_conventions)

    if dept == 'layout':
        return layout_conventions, layout_length

    elif dept == 'anim_blocking':
        return anim_blocking_conventions, anim_blocking_length

    elif dept == 'anim_spline':
        return anim_spline_conventions, anim_spline_length

    elif dept == 'anim_final':
        return anim_final_conventions, anim_final_length

    else:
        return None