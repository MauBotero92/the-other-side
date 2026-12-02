# -------------------------------------
#
#       Import Modules
#
# -------------------------------------

from TOS_Pipeline.src.core.fs_utils import *
from TOS_Pipeline.src.dcc.maya.utils.maya_utils import mbr_util_get_scene_paths, mbr_util_save_new_scene
from TOS_Pipeline.src.dcc.maya.utils.qt_helpers import mbr_helper_message_box

import os
import maya.cmds as cmds

# -------------------------------------------
#
#       Export Config
#
# -------------------------------------------

__all__ = [
    'mbr_egn_publish_scene'
]

# -------------------------------------------
#
#       Low Level Functions
#
# -------------------------------------------



# -------------------------------------------
#
#       Engine Functions
#
# -------------------------------------------

'''
PURPOSE:        Publish the current file
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_publish_scene():

    # Get the scene path and file names and isolate version digits
    scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()

    scene_shot_folder = scene_path_name.rsplit('/', 1)[0]
    shot_number = os.path.basename(scene_shot_folder)
    shot_number_upper_case = shot_number.upper()

    published_shot_name = f"{scene_shot_folder}/{shot_number_upper_case}.ma"
    files_in_current_shot_folder = mbr_util_list_directory_contents(scene_shot_folder, content_type='files')

    last_sep_index = published_shot_name.rfind('/')
    published_shot_name_sliced = published_shot_name[last_sep_index + 1:]

    # Checks on the option 'Ignore Hidden in Outliner' in the Display menu (Outliner)
    for panel in cmds.getPanel(type='outlinerPanel') or []:
        editor = cmds.outlinerPanel(panel, q=True, outlinerEditor=True)
        cmds.outlinerEditor(editor, e=True, ignoreHiddenAttribute=True)

    # Creates a list of the top level nodes and the extra nodes that are different from the default nulls
    null_list = ['CAM', 'CHAR', 'CRE', 'PROPS', 'SET', 'MISC', 'LIGHTS', 'VEH', 'VFX']
    default_cams = {'persp', 'top', 'front', 'side'}
    top_nodes = [node for node in cmds.ls(assemblies=True) if node not in default_cams]
    extra_nodes = [node for node in top_nodes if node not in null_list]

    # Creates a list for the unloaded references
    ref_nodes = [ref for ref in cmds.ls(type='reference') if
                 not ref.endswith(('sharedReferenceNode', '_UNKNOWN_REF_NODE_'))]

    for ref in ref_nodes:
        try:
            cmds.referenceQuery(ref, filename=True)
        except RuntimeError:
            cmds.lockNode(ref, lock=False)
            cmds.delete(ref)

    ref_nodes = [ref for ref in cmds.ls(type='reference') if
                 not ref.endswith(('sharedReferenceNode', '_UNKNOWN_REF_NODE_'))]

    ref_unloaded = [ref for ref in ref_nodes if not cmds.referenceQuery(ref, isLoaded=True)]

    # Creates a list with the animation layers in the scene
    anim_layers = cmds.ls(type='animLayer')

    # Creates a list with all the constraints in the scene that are not referenced
    constraints = [cons for cons in cmds.ls(type='constraint') if not cmds.referenceQuery(cons, isNodeReferenced=True)]

    # Check Guard if the outliner only have the nulls of the nulls_list as the top level nodes
    if extra_nodes:
        error_msg = mbr_helper_message_box('ERROR: Outliner is not clean.',
                                           'Please check that all the nodes are within the shot tree organization nulls.',
                                           type='critical')
        error_msg.exec()

    # Check Guard if there are unloaded reference nodes in the scene
    elif ref_unloaded:
        error_msg = mbr_helper_message_box('ERROR: There are unloaded reference nodes in the scene.',
                                           'Please remove the reference nodes through the Outliner or the Reference Editor.',
                                           type='critical')
        error_msg.exec()

    # Check Guard if the current file is a Maya Binary
    elif scene_file_name.endswith('.mb'):
        error_msg = mbr_helper_message_box('ERROR: The file must be a Maya ASCII (.ma) and not a Maya Binary (.mb).',
                                           'Please save the current file as a new version as a Maya ASCII (.ma)',
                                           type='critical')
        error_msg.exec()

    # Check Guard if there are any animation layer other than the Base Animation
    elif len(anim_layers) > 1:
        error_msg = mbr_helper_message_box('ERROR: There are animation layers that are not baked into the Base Animation layer.',
                                           'Please merge any animation layer to the Base Animation layer.',
                                           type='critical')
        error_msg.exec()

    # Check Guard if there are any constraints in the scene
    elif constraints:
        error_msg = mbr_helper_message_box('ERROR: There are unbaked non-referenced constraints in the scene.',
                                           'Please bake all the constraints that were used through layout/animation.')
        error_msg.exec()

    else:
        # Save file copy
        if published_shot_name_sliced in files_in_current_shot_folder:
            publish_response = cmds.confirmDialog(
                m='WARNING: There is already a published shot, do you want to overwrite it?', b=['Yes', 'No', 'Exit'])

            if publish_response == 'Yes':
                # Publish shot
                cmds.file(rename=f"{scene_shot_folder}/{shot_number_upper_case}.ma")
                cmds.file(save=True)

                # Return to session
                cmds.file(rename=f"{scene_path_name}/{scene_file_name}")
                cmds.file(save=True)

                cmds.confirmDialog(m='Shot published successfully!')

            else:
                cmds.confirmDialog(m='Operation Cancelled')
                return

        else:
            # Publish shot
            cmds.file(rename=f"{scene_shot_folder}/{shot_number_upper_case}.ma")
            cmds.file(save=True)

            # Return to session
            cmds.file(rename=f"{scene_path_name}/{scene_file_name}")
            cmds.file(save=True)

            cmds.confirmDialog(m='Shot published successfully!')