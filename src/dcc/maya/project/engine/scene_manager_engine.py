# ---------------------------------------------------------------------------------------
#
#       TOS Pipeline - Scene Manager Engine
#
#       Author:     Mauricio Botero
#       Contact:    mauthorn@gmail.com
#
#       Description:
#       Load Scenes from the TOS root folder
#
# ---------------------------------------------------------------------------------------

# -------------------------------------
#
#       Import Modules
#
# -------------------------------------

from TOS_Pipeline.src.core.fs_utils import *
from TOS_Pipeline.src.dcc.maya.utils.qt_helpers import *
from TOS_Pipeline.src.dcc.maya.utils.maya_utils import mbr_util_open_file, mbr_util_save_new_scene, mbr_util_get_scene_paths
from TOS_Pipeline.src.dcc.maya.utils.qt_helpers import mbr_helper_message_box, mbr_helper_save_file_dialog

import maya.cmds as cmds
import importlib
import subprocess
import os
import shutil
from datetime import datetime
import json

# -------------------------------------------
#
#       Export Config
#
# -------------------------------------------

__all__ = [
    # 'mbr_egn_clean_initial_idx',
    # 'mbr_egn_fill_first_combo',
    # 'mbr_egn_combo_changed',
    'mbr_egn_fill_list_wdg',
    'mbr_egn_fill_list_wdg_filtered',
    'mbr_egn_load_scene',
    'mbr_egn_shot_creator_run',
    'mbr_egn_open_selected_scene_directory',
    'mbr_egn_move_selected_to_old_directory',
    'mbr_egn_create_scene_json',
    'mbr_egn_get_file_name_no_extension_for_metadata',
    'mbr_egn_get_scene_metadata_from_json',
    'mbr_egn_modify_json_notes',
    'mbr_egn_get_thumbnail_path_and_create_folder',
]

# -------------------------------------------
#
#       Low Level Functions:
#       Message to User
#
# -------------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_scene_not_saved_message(message):

    scene_not_saved_msg, save_actions = mbr_helper_message_box(
        'Scene not saved',
        message,
        type='question',
        options=True,
        roles=['Yes', 'No']
    )

    save_yes_action = save_actions[0]
    save_no_action = save_actions[1]

    scene_not_saved_msg.exec()
    scene_not_saved_clicked = scene_not_saved_msg.clickedButton()

    return save_yes_action, save_no_action, scene_not_saved_clicked

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_scene_saved_confirmation_message(message):

    confirmation_msg = mbr_helper_message_box(
        'Success',
        message,
        type='information'
    )
    confirmation_msg.exec()

# -------------------------------------------
#
#       Engine Functions:
#       Folder/File Browser
#
# -------------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_fill_list_wdg(path, list_wdg, content='folders', reverse=False):

    dir_list_all = mbr_util_list_directory_contents(path, content_type=content)
    dir_list_filtered = sorted((d for d in dir_list_all if not d.startswith(('_', '.'))), reverse=reverse)

    list_wdg.blockSignals(True)
    mbr_helper_fill_file_list(dir_list_filtered, list_wdg)
    list_wdg.blockSignals(False)

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_fill_list_wdg_filtered(path, list_wdg, text):

    text = text.lower()
    dir_list_all = mbr_util_list_directory_contents(path, content_type='folders')
    dir_list_filtered = sorted(
        d for d in dir_list_all
        if text in d.lower() and not d.startswith(('_', '.')))

    list_wdg.blockSignals(True)
    mbr_helper_fill_file_list(dir_list_filtered, list_wdg)
    list_wdg.blockSignals(False)

# -------------------------------------------
#
#       Engine Functions:
#       Metadata
#
# -------------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_last_saved_date(scene_path):

    last_modified_raw = datetime.fromtimestamp(os.path.getmtime(scene_path))
    last_modified_format = last_modified_raw.strftime('%Y-%m-%d %H:%M:%S')

    return last_modified_format

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_scene_frame_range():

    start_time = int(cmds.playbackOptions(q=True, minTime=True))
    end_time = int(cmds.playbackOptions(q=True, maxTime=True))
    scene_frame_range = f"{start_time} - {end_time}"

    return scene_frame_range

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_file_size(scene_path):

    file_size_raw = os.path.getsize(scene_path) / (1024 ** 2)
    file_size_round = round(file_size_raw, 2)
    file_size_mb = f"{str(file_size_round)} Mb"

    return file_size_mb

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_artist_name():

    artist_name = os.getlogin()

    return artist_name

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_create_scene_json(metadata_path):

    # Get Scene paths
    scene_full, scene_file, scene_path = mbr_util_get_scene_paths()

    # Get Metadata from scene
    last_saved_date = mbr_egn_get_last_saved_date(scene_full)
    frame_range = mbr_egn_get_scene_frame_range()
    file_size = mbr_egn_get_file_size(scene_full)
    artist_name = mbr_egn_get_artist_name()
    notes = 'N/A'

    # Build Metadata string
    data = {
        "Last Saved": last_saved_date,
        "Frame Range": frame_range,
        "File Size": file_size,
        "Artist": artist_name,
        "Notes": notes
    }

    # Create the .metadata folder if it doesn't exist
    os.makedirs(metadata_path, exist_ok=True)

    # Creates the json file
    scene_file_no_ext = os.path.splitext(scene_file)[0]
    json_path = f"{metadata_path}/metadata_{scene_file_no_ext}.json"

    with open(json_path, 'w') as file:
        json.dump(data, file, indent=4)

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_file_name_no_extension_for_metadata(scene_file, metadata_path, meta_type='', meta_ext = ''):

    scene_file_no_ext = os.path.splitext(scene_file)[0]
    path = f"{metadata_path}/{meta_type}_{scene_file_no_ext}.{meta_ext}"

    return path

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_scene_metadata_from_json(scene_file, metadata_path):

    # JSON Path
    json_path = mbr_egn_get_file_name_no_extension_for_metadata(scene_file, metadata_path, meta_type='metadata', meta_ext='json')

    # If there is a JSON file on the JSON path, return metadata variables, else return None
    if os.path.isfile(json_path):
        with open(json_path) as file:
            data = json.load(file)

        # Set Metadata Variables
        last_saved_date = data.get('Last Saved')
        frame_range = data.get('Frame Range')
        file_size = data.get('File Size')
        artist = data.get('Artist')
        notes = data.get('Notes')

        return last_saved_date, frame_range, file_size, artist, notes

    else:
        return None, None, None, None, None

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_modify_json_notes(scene_file, metadata_path, notes):

    # If notes is an empty string, don't overwrite the notes
    if notes is None:
        return

    # JSON Path
    json_path = mbr_egn_get_file_name_no_extension_for_metadata(scene_file, metadata_path, meta_type='metadata', meta_ext='json')

    # Load and modify existing JSON file
    with open(json_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    data['Notes'] = notes

    with open(json_path, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

# -------------------------------------------
#
#       Engine Functions:
#       Thumbnail
#
# -------------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_thumbnail_path_and_create_folder(scene_file, thumbnail_dir_path):

    # Thumbnail File String
    thumbnail_file_path = mbr_egn_get_file_name_no_extension_for_metadata(
        scene_file, thumbnail_dir_path, meta_type='thumbnail', meta_ext='jpg')

    # Create thumbnail folder
    os.makedirs(thumbnail_dir_path, exist_ok=True)

    return thumbnail_file_path

# -------------------------------------------
#
#       Engine Functions:
#       Extra and Load Buttons
#
# -------------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_load_scene(path):

    # Checks if the file is modified
    is_modified = cmds.file(q=True, modified=True)

    # Raises message box question if the scene is not saved
    if is_modified:

        # Raises message informing that scene is not saved and asks user if he/she wants to save
        save_yes_action, save_no_action, msg_clicked = mbr_egn_scene_not_saved_message(
            'Your scene has unsaved changes. Do you want to save your file before opening other scene?')

        # If user says yes, scene will be saved
        if msg_clicked == save_yes_action:

            # Gets scene name
            cur_scene_path = cmds.file(q=True, sceneName=True)

            # If current scene has a name already, save on the save path
            if cur_scene_path:

                # Saves the current file on the same path
                mbr_util_save_new_scene(cur_scene_path, replace=False)

                # Message box confirming that the scene is saved
                mbr_egn_scene_saved_confirmation_message('Scene saved successfully')

            # If untitled, user will choose where to save the file and then it will save
            else:

                # File Dialog asking user where does he/she wants the file to be saved
                new_saved_path = mbr_helper_save_file_dialog()

                # Saves the file on chosen path
                mbr_util_save_new_scene(new_saved_path, replace=False)

                # Message box confirming that the scene is saved
                mbr_egn_scene_saved_confirmation_message('Scene saved successfully')

        # Open Scene
        mbr_util_open_file(path)

    else:
        # Open Scene
        mbr_util_open_file(path)

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_shot_creator_run():

    import TOS_Pipeline.src.dcc.maya.project.ui.windows.shot_creator_window as sc
    importlib.reload(sc)
    sc.run()

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_open_selected_scene_directory(selected_scene):

    subprocess.Popen(f"explorer /select, \"{os.path.normpath(selected_scene)}\"")

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_move_selected_to_old_directory(user_list, shot_path):

    # _old path variable (cross OS)
    old_path = f"{shot_path}/_old"

    # If directory doesn't exist, create _old directory
    os.makedirs(old_path, exist_ok=True)

    # Move the items on the list to the _old folder
    for file in user_list:

        # Sets the source and destination variables
        src = f"{shot_path}/{file}"
        dst = f"{old_path}/{file}"

        # Checks if the file is already on the _old folder
        if os.path.exists(dst):
            os.remove(dst)
        shutil.move(src, dst)