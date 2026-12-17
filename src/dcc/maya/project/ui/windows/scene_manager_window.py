# ---------------------------------------------------------------------------------------
#
#       TOS Pipeline - Scene Manager UI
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

from TOS_Pipeline.src.dcc.maya.utils.qt_compat import wdg, core, gui
from TOS_Pipeline.src.dcc.maya.utils.qt_utils import mbr_util_get_maya_window
from TOS_Pipeline.src.dcc.maya.utils.qt_classes import MBR_TOS_Base_Window
from TOS_Pipeline.src.dcc.maya.utils.qt_helpers import *
from TOS_Pipeline.src.dcc.maya.utils.maya_utils import *

from TOS_Pipeline.src.core.fs_utils import *
from TOS_Pipeline.src.core.naming import *

from TOS_Pipeline.src.dcc.maya.project.engine.scene_manager_engine import *
from TOS_Pipeline.src.dcc.maya.project.engine.vc_version_engine import mbr_egn_version_up_scene
from TOS_Pipeline.src.dcc.maya.project.engine.vc_subversion_engine import mbr_egn_subversion_up_scene

import maya.cmds as cmds

# -------------------------------------
#
#       Global Variables
#
# -------------------------------------

MAIN_WINDOW = None
__VERSION__ = '5.0'

# -------------------------------------
#
#       Main Class
#
# -------------------------------------

class tos_scene_manager_window(MBR_TOS_Base_Window):

    def __init__(self, parent=None):
        super(tos_scene_manager_window, self).__init__(parent,
                                                       title=f"TOS Scene Manager {__VERSION__}",
                                                       width=930,
                                                       height=1080)

        # -------------------------------------
        #
        #       Menu Bar
        #
        # -------------------------------------

        menubar = self.menuBar()

        settings_menu = menubar.addMenu('Settings')

        settings_action_modify_paths = gui.QAction('Modify Paths', self)
        settings_menu.addAction(settings_action_modify_paths)

        # -------------------------------------
        #
        #       Widget Variables
        #
        # -------------------------------------

        self.wks_grp = None
        self.wks_le = None
        self.set_project_btn = None

        self.sequence_label = None
        self.sequence_filter_label = None
        self.sequence_filter_le = None
        self.sequence_list = None

        self.shot_number_label = None
        self.shot_number_filter_label = None
        self.shot_number_filter_le = None
        self.shot_number_list = None

        self.department_label = None
        self.department_layout_radio_btn = None
        self.department_anim_radio_btn = None
        self.department_lighting_radio_btn = None
        self.department_btn_grp = None
        self.department_list = None

        self.thumbnail_label = None
        self.generate_thumbnail_btn = None

        self.metadata_main_grp = None
        self.metadata_last_saved_label = None
        self.metadata_frame_range_label = None
        self.metadata_file_size_label = None
        self.metadata_artist_label = None

        self.metadata_notes_grp = None
        self.metadata_notes_label = None

        self.generate_metadata_btn = None

        self.version_up_btn = None
        self.subversion_up_btn = None
        self.move_selected_to_old_btn = None
        self.open_directory_btn = None
        self.shot_creator_btn = None
        self.load_btn = None

        self.menu_sequences_path_le = None
        self.menu_shots_path_le = None
        self.menu_department_1_path_le = None
        self.menu_department_2_path_le = None
        self.menu_department_1_path_le = None

        self.menu_department_1_short_name_le = None
        self.menu_department_2_short_name_le = None
        self.menu_department_3_short_name_le = None

        # -------------------------------------
        #
        #       Initialization Variables
        #
        # -------------------------------------

        # Init Sequences List
        self.project_path = mbr_util_get_tos_path()

        if self.project_path:
            self.sequences_path = f"{self.project_path}Sequences"
        else:
            self.sequences_path = None

        # Current workspace variable
        if self.sequences_path:
            self.cur_wks = cmds.workspace(q=True, rd=True)
        else:
            self.cur_wks = 'Project is not set'

        # Signals Variables
        self.sequence_text = None
        self.sequence_list_path = None

        self.shot_number_text = None
        self.shot_number_list_path = None

        self.department_text = None
        self.department_list_path = None

        self.selected_items = None

        self.btn_small_list = None

        # -------------------------------------
        #
        #       Style Adjustments
        #
        # -------------------------------------

        self.sequence_text_style = ("QListWidget {font-size: 14px; font-weight: bold; outline: 0;}"
                                    "QListWidget::item:selected {background-color: #1c0029}")
        self.shot_number_text_style = ("QListWidget {font-size: 14px; font-weight: bold; outline: 0;}"
                                       "QListWidget::item:selected {background-color: #1c0029}")
        self.department_text_style = ("QListWidget {font-size: 14px; font-weight: bold; font-style: italic; outline: 0;}"
                                      "QListWidget::item:selected {background-color: #1c0029}")

        self.btn_small_adj = ['font-size: 13px', 'font-size: 16px']
        self.btn_adj = ['font-size: 30px', 'font-size: 45px']

        # -------------------------------------
        #
        #       Initialization
        #
        # -------------------------------------

        self.build_ui()
        self.setFocus()

    # -------------------------------------
    #
    #       Create Widgets
    #
    # -------------------------------------

    def create_widgets(self):

        # -------------------------------------
        #
        #       Set Project Widgets
        #
        # -------------------------------------

        self.wks_le = wdg.QLineEdit()
        self.wks_le.setText(self.cur_wks)
        self.wks_le.setStyleSheet(self.wks_read_style)
        self.wks_le.setFixedHeight(self.wks_height)
        self.wks_le.setEnabled(False)

        self.set_project_btn = wdg.QPushButton('Set')
        self.set_project_btn.setFixedWidth(35)
        self.set_project_btn.setFixedHeight(self.wks_height)

        # -------------------------------------
        #
        #       Sequence Widgets
        #
        # -------------------------------------

        self.sequence_label = wdg.QLabel('Sequence')

        self.sequence_filter_label = wdg.QLabel('Filter')

        self.sequence_filter_le = wdg.QLineEdit()
        self.sequence_filter_le.setFixedWidth(120)

        self.sequence_list = wdg.QListWidget()
        self.sequence_list.setFixedWidth(150)
        self.sequence_list.setFixedHeight(500)
        self.sequence_list.setStyleSheet(self.sequence_text_style)

        # -------------------------------------
        #
        #       Shot Number Widgets
        #
        # -------------------------------------

        self.shot_number_label = wdg.QLabel('Shot Number')

        self.shot_number_filter_label = wdg.QLabel('Filter')

        self.shot_number_filter_le = wdg.QLineEdit()
        self.shot_number_filter_le.setFixedWidth(120)

        self.shot_number_list = wdg.QListWidget()
        self.shot_number_list.setFixedWidth(150)
        self.shot_number_list.setFixedHeight(500)
        self.shot_number_list.setStyleSheet(self.shot_number_text_style)

        # -------------------------------------
        #
        #       Shot Number Widgets
        #
        # -------------------------------------

        self.department_label = wdg.QLabel('Department')

        self.department_layout_radio_btn = wdg.QRadioButton('Layout')
        self.department_layout_radio_btn.setChecked(True)

        self.department_anim_radio_btn = wdg.QRadioButton('Animation')

        self.department_lighting_radio_btn = wdg.QRadioButton('Lighting')

        self.department_btn_grp = wdg.QButtonGroup(self)
        self.department_btn_grp.addButton(self.department_layout_radio_btn)
        self.department_btn_grp.addButton(self.department_anim_radio_btn)
        self.department_btn_grp.addButton(self.department_lighting_radio_btn)

        self.department_list = wdg.QListWidget()
        self.department_list.setFixedHeight(500)
        self.department_list.setStyleSheet(self.department_text_style)
        self.department_list.setSelectionMode(wdg.QAbstractItemView.SelectionMode.ExtendedSelection)

        # -------------------------------------
        #
        #       Thumbnail Widget
        #
        # -------------------------------------

        self.thumbnail_label = wdg.QLabel('Thumbnail')
        self.thumbnail_label.setFixedSize(313, 313)
        self.thumbnail_label.setStyleSheet("background-color: #2b2b2b;")
        self.thumbnail_label.setScaledContents(False)

        thumbnail_icon_maya = gui.QPixmap(':/help.png')
        thumbnail_pix_scaled = thumbnail_icon_maya.scaled(
            25, 25, core.Qt.KeepAspectRatio, core.Qt.SmoothTransformation)
        self.thumbnail_label.setPixmap(thumbnail_pix_scaled)
        self.thumbnail_label.setAlignment(core.Qt.AlignCenter)

        self.generate_thumbnail_btn = wdg.QPushButton('Generate Thumbnail')
        self.generate_thumbnail_btn.setStyleSheet(
            self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
        self.generate_thumbnail_btn.setEnabled(False)

        # -------------------------------------
        #
        #       Metadata Widgets
        #
        # -------------------------------------

        self.metadata_last_saved_label = wdg.QLabel('')
        self.metadata_frame_range_label = wdg.QLabel('')
        self.metadata_file_size_label = wdg.QLabel('')
        self.metadata_artist_label = wdg.QLabel('')

        self.metadata_notes_label = wdg.QLabel('N/A')
        self.metadata_notes_label.setWordWrap(True)

        self.generate_metadata_btn = wdg.QPushButton('Generate Metadata')
        self.generate_metadata_btn.setStyleSheet(
            self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
        self.generate_metadata_btn.setEnabled(False)

        # -------------------------------------
        #
        #       Extra and Load Buttons
        #
        # -------------------------------------

        self.version_up_btn = wdg.QPushButton('Version Up')
        self.version_up_btn.setStyleSheet(
            self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
        self.version_up_btn.setEnabled(False)
        self.version_up_btn.setFixedHeight(40)
        self.version_up_btn.setFixedWidth(130)

        self.subversion_up_btn = wdg.QPushButton('Subversion Up')
        self.subversion_up_btn.setStyleSheet(
            self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
        self.subversion_up_btn.setEnabled(False)
        self.subversion_up_btn.setFixedHeight(40)
        self.subversion_up_btn.setFixedWidth(130)

        self.open_directory_btn = wdg.QPushButton('Open Scene Directory')
        self.open_directory_btn.setStyleSheet(
            self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
        self.open_directory_btn.setEnabled(False)
        self.open_directory_btn.setFixedHeight(40)
        self.open_directory_btn.setFixedWidth(270)

        self.move_selected_to_old_btn = wdg.QPushButton('Move Selected to _old Folder')
        self.move_selected_to_old_btn.setStyleSheet(
            self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
        self.move_selected_to_old_btn.setEnabled(False)
        self.move_selected_to_old_btn.setFixedHeight(40)
        self.move_selected_to_old_btn.setFixedWidth(270)

        self.shot_creator_btn = wdg.QPushButton('Open Shot Creator')
        self.shot_creator_btn.setStyleSheet(
            self.btn_small_enabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
        self.shot_creator_btn.setFixedHeight(35)
        self.shot_creator_btn.setFixedWidth(270)

        self.load_btn = wdg.QPushButton('LOAD\nSCENE')
        self.load_btn.setStyleSheet(self.btn_disabled_style.replace(self.btn_adj[0], self.btn_adj[1]))
        self.load_btn.setEnabled(False)
        self.load_btn.setFixedHeight(165)
        self.load_btn.setFixedWidth(270)

        # Buttons Lists
        self.btn_small_list = [
            self.generate_thumbnail_btn,
            self.generate_metadata_btn,
            self.version_up_btn,
            self.subversion_up_btn,
            self.open_directory_btn,
            self.move_selected_to_old_btn,
        ]

    # -------------------------------------
    #
    #       Create Layout
    #
    # -------------------------------------

    def create_layout(self):

        # ---------------------------------------------------------
        #
        #       Central Widget
        #
        # ---------------------------------------------------------

        central_wdg = wdg.QWidget()
        self.setCentralWidget(central_wdg)

        # -----------------------------------------------
        #
        #       Main Layout
        #
        # -----------------------------------------------

        main_lyt = wdg.QVBoxLayout(central_wdg)

        sub_main_top_lyt = wdg.QHBoxLayout()
        sub_main_top_lyt.setContentsMargins(10,10,10,0)

        sub_main_mid_lyt = wdg.QHBoxLayout()
        sub_main_mid_lyt.setContentsMargins(10,10,10,0)

        sub_main_bottom_lyt = wdg.QHBoxLayout()
        sub_main_bottom_lyt.setContentsMargins(10,10,10,0)

        # -----------------------------------------------
        #
        #       Workspace Layout Sections
        #
        # -----------------------------------------------

        self.wks_grp, wks_lyt = self.group_widget(
            title='Workspace',
            layout=wdg.QHBoxLayout,
            margins=(10,15,10,15),
            alignment=core.Qt.AlignLeft
        )

        # -----------------------------------------------
        #
        #       Sub Main Mid Layout Sections
        #
        # -----------------------------------------------

        sequence_lyt = wdg.QVBoxLayout()
        sequence_lyt.setContentsMargins(0,0,0,0)

        shot_number_lyt = wdg.QVBoxLayout()
        shot_number_lyt.setContentsMargins(4,0,0,0)

        department_lyt = wdg.QVBoxLayout()
        department_lyt.setContentsMargins(4,0,0,0)

        # -------------------------------------
        #
        #       Sequence Layout Sections
        #
        # -------------------------------------

        sequence_label_lyt = wdg.QHBoxLayout()

        sequence_filter_lyt = wdg.QHBoxLayout()

        sequence_list_lyt = wdg.QVBoxLayout()

        # -------------------------------------
        #
        #       Shot Number Layout Sections
        #
        # -------------------------------------

        shot_number_label_lyt = wdg.QHBoxLayout()

        shot_number_filter_lyt = wdg.QHBoxLayout()

        shot_number_list_lyt = wdg.QVBoxLayout()

        # -------------------------------------
        #
        #       Department Layout Sections
        #
        # -------------------------------------

        department_label_lyt = wdg.QHBoxLayout()

        department_radio_btn_lyt = wdg.QHBoxLayout()
        department_radio_btn_lyt.setAlignment(core.Qt.AlignLeft)

        department_list_lyt = wdg.QVBoxLayout()

        # -----------------------------------------------
        #
        #       Sub Main Bottom Layout Sections
        #
        # -----------------------------------------------

        thumbnail_lyt = wdg.QVBoxLayout()

        metadata_lyt = wdg.QVBoxLayout()

        extra_and_load_lyt = wdg.QVBoxLayout()
        extra_and_load_lyt.setAlignment(core.Qt.AlignTop)

        # -------------------------------------
        #
        #       Metadata Layout Sections
        #
        # -------------------------------------

        # Metadata Main Group
        self.metadata_main_grp, metadata_main_lyt = self.group_widget(
            title='Metadata',
            layout=wdg.QFormLayout,
            margins=(10,10,0,0),
            height=120
        )
        metadata_main_lyt.setLabelAlignment(core.Qt.AlignRight)


        metadata_last_saved_lyt = wdg.QHBoxLayout()
        metadata_frame_range_lyt = wdg.QHBoxLayout()
        metadata_file_size_lyt = wdg.QHBoxLayout()
        metadata_artist_lyt = wdg.QHBoxLayout()

        metadata_main_lyt.addRow('Last Saved     ', metadata_last_saved_lyt)
        metadata_main_lyt.addRow('Frame Range     ', metadata_frame_range_lyt)
        metadata_main_lyt.addRow('File Size     ', metadata_file_size_lyt)
        metadata_main_lyt.addRow('Artist     ', metadata_artist_lyt)

        # Metadata Notes Group
        self.metadata_notes_grp, metadata_notes_lyt = self.group_widget(
            title='Notes',
            layout=wdg.QHBoxLayout,
            alignment=core.Qt.AlignTop,
            margins=(10,10,10,10)
        )

        # -------------------------------------
        #
        #       Extra and Load Layout Sections
        #
        # -------------------------------------

        versioning_lyt = wdg.QHBoxLayout()

        open_directory_lyt = wdg.QHBoxLayout()

        move_selection_to_old_lyt = wdg.QHBoxLayout()

        shot_creator_lyt = wdg.QHBoxLayout()

        load_btn_lyt = wdg.QHBoxLayout()

        # ---------------------------------------------------------
        #
        #       Layout Arrangement
        #
        # ---------------------------------------------------------

        # Main Layout
        main_lyt.addLayout(sub_main_top_lyt)
        main_lyt.addLayout(sub_main_mid_lyt)
        main_lyt.addLayout(sub_main_bottom_lyt)
        main_lyt.addStretch(1)

        # Sub Main Top Layout
        sub_main_top_lyt.addWidget(self.wks_grp)

        # Sub Main Mid Layout
        sub_main_mid_lyt.addLayout(sequence_lyt, 0)
        sub_main_mid_lyt.addLayout(shot_number_lyt, 0)
        sub_main_mid_lyt.addLayout(department_lyt, 1)

        # Sub Main Bottom Layout
        sub_main_bottom_lyt.addLayout(thumbnail_lyt)
        sub_main_bottom_lyt.addLayout(metadata_lyt)
        sub_main_bottom_lyt.addLayout(extra_and_load_lyt)

        # Sequence Layout
        sequence_lyt.addLayout(sequence_label_lyt)
        sequence_lyt.addLayout(sequence_filter_lyt)
        sequence_lyt.addLayout(sequence_list_lyt)
        sequence_lyt.addStretch(1)

        # Shot Number Layout
        shot_number_lyt.addLayout(shot_number_label_lyt)
        shot_number_lyt.addLayout(shot_number_filter_lyt)
        shot_number_lyt.addLayout(shot_number_list_lyt)
        shot_number_lyt.addStretch(1)

        # Department Layout
        department_lyt.addLayout(department_label_lyt)
        department_lyt.addLayout(department_radio_btn_lyt)
        department_lyt.addLayout(department_list_lyt)
        department_lyt.addStretch(1)

        # Metadata Layout
        metadata_lyt.addWidget(self.metadata_main_grp)
        metadata_lyt.addWidget(self.metadata_notes_grp)
        metadata_lyt.addWidget(self.generate_metadata_btn)

        # Extra and Load Layout
        extra_and_load_lyt.addLayout(versioning_lyt)
        extra_and_load_lyt.addLayout(open_directory_lyt)
        extra_and_load_lyt.addLayout(move_selection_to_old_lyt)
        extra_and_load_lyt.addLayout(load_btn_lyt)
        extra_and_load_lyt.addLayout(shot_creator_lyt)

        # ---------------------------------------------------------
        #
        #       Widget Arrangement
        #
        # ---------------------------------------------------------

        # Workspace Layout
        wks_lyt.addWidget(self.wks_le)
        wks_lyt.addWidget(self.set_project_btn)

        # Sequence Layout
        sequence_label_lyt.addWidget(self.sequence_label)
        sequence_filter_lyt.addWidget(self.sequence_filter_label)
        sequence_filter_lyt.addWidget(self.sequence_filter_le)
        sequence_filter_lyt.addStretch()
        sequence_list_lyt.addWidget(self.sequence_list)

        # Shot Number Layout
        shot_number_label_lyt.addWidget(self.shot_number_label)
        shot_number_filter_lyt.addWidget(self.shot_number_filter_label)
        shot_number_filter_lyt.addWidget(self.shot_number_filter_le)
        shot_number_filter_lyt.addStretch()
        shot_number_list_lyt.addWidget(self.shot_number_list)

        # Department Layout
        department_label_lyt.addWidget(self.department_label)
        department_radio_btn_lyt.addWidget(self.department_layout_radio_btn)
        department_radio_btn_lyt.addWidget(self.department_anim_radio_btn)
        department_radio_btn_lyt.addWidget(self.department_lighting_radio_btn)
        department_list_lyt.addWidget(self.department_list)

        # Thumbnail Layout
        thumbnail_lyt.addWidget(self.thumbnail_label)
        thumbnail_lyt.addWidget(self.generate_thumbnail_btn)

        # Metadata Layout
        metadata_last_saved_lyt.addWidget(self.metadata_last_saved_label)
        metadata_frame_range_lyt.addWidget(self.metadata_frame_range_label)
        metadata_file_size_lyt.addWidget(self.metadata_file_size_label)
        metadata_artist_lyt.addWidget(self.metadata_artist_label)
        metadata_notes_lyt.addWidget(self.metadata_notes_label)

        # Extra and Load Layout
        versioning_lyt.addWidget(self.version_up_btn)
        versioning_lyt.addWidget(self.subversion_up_btn)
        open_directory_lyt.addWidget(self.open_directory_btn)
        move_selection_to_old_lyt.addWidget(self.move_selected_to_old_btn)
        shot_creator_lyt.addWidget(self.shot_creator_btn)
        load_btn_lyt.addWidget(self.load_btn)

    # -------------------------------------
    #
    #       Create Connections
    #
    # -------------------------------------

    def create_connections(self):

        self.set_project_btn.pressed.connect(self.set_project_btn_pressed)

        self.sequence_filter_le.textChanged.connect(self.sequence_filter_le_changed)
        self.shot_number_filter_le.textChanged.connect(self.shot_number_filter_le_changed)

        self.sequence_list.currentRowChanged.connect(self.sequence_list_changed)
        self.shot_number_list.currentRowChanged.connect(self.shot_number_list_changed)
        self.department_list.itemSelectionChanged.connect(self.department_list_changed)

        self.department_btn_grp.buttonClicked.connect(lambda btn: self.shot_number_list_changed())

        self.generate_thumbnail_btn.clicked.connect(self.generate_thumbnail_btn_clicked)
        self.generate_metadata_btn.clicked.connect(self.generate_metadata_btn_clicked)

        self.version_up_btn.clicked.connect(self.version_up_btn_clicked)
        self.subversion_up_btn.clicked.connect(self.subversion_up_btn_clicked)
        self.open_directory_btn.clicked.connect(self.open_directory_btn_clicked)
        self.move_selected_to_old_btn.clicked.connect(self.move_selected_to_old_btn_clicked)
        self.shot_creator_btn.clicked.connect(mbr_egn_shot_creator_run)
        self.load_btn.clicked.connect(self.load_btn_clicked)

    # -------------------------------------
    #
    #       Set Defaults
    #
    # -------------------------------------

    def set_defaults(self):

        # Get the TOS root. The expected result is P:/The Other Side/
        tos_root = mbr_util_get_tos_root() + '/Production/'

        if tos_root == cmds.workspace(q=True, rootDirectory=True) and 'Shared' not in tos_root:

            # Checks if the sequences path is valid or not
            if self.sequences_path:

                # Disables 'Set' button
                self.set_project_btn.setEnabled(False)

                # Fills first list widget
                mbr_egn_fill_list_wdg(self.sequences_path, self.sequence_list)

        else:
            # Enables 'Set' button
            self.set_project_btn.setEnabled(True)

    # -------------------------------------
    #
    #       Widget Signals
    #
    # -------------------------------------

    def set_project_btn_pressed(self):

        tos_root = mbr_util_get_tos_root() + '/Production/'

        if tos_root and 'Shared' not in tos_root:

            # Set Project to valid TOS root path
            cmds.workspace(tos_root, openWorkspace=True)

            # Sets the read button text to current workspace
            self.wks_le.setText(tos_root)

            # Sets Sequences Path
            self.sequences_path = f"{tos_root}Sequences"

            # Disables Set Project Button
            self.set_project_btn.setEnabled(False)

            # Fills up first list widget
            mbr_egn_fill_list_wdg(self.sequences_path, self.sequence_list)

        else:
            return

    def sequence_filter_le_changed(self, text):

        self.sequence_list.clear()

        if text:
            mbr_egn_fill_list_wdg_filtered(self.sequences_path, self.sequence_list, text)
        else:
            mbr_egn_fill_list_wdg(self.sequences_path, self.sequence_list)

    def shot_number_filter_le_changed(self, text):

        self.sequence_text = self.sequence_list.currentItem().text()
        self.sequence_list_path = f"{self.sequences_path}/{self.sequence_text}"
        self.shot_number_list.clear()

        if text:
            mbr_egn_fill_list_wdg_filtered(self.sequence_list_path, self.shot_number_list, text)
        else:
            mbr_egn_fill_list_wdg(self.sequence_list_path, self.shot_number_list)

    def sequence_list_changed(self):

        # Signal variables
        self.sequence_text = self.sequence_list.currentItem().text()
        self.sequence_list_path = f"{self.sequences_path}/{self.sequence_text}"

        # Default state
        self.department_list.clear()
        mbr_egn_fill_list_wdg(self.sequence_list_path, self.shot_number_list)

        # Disable all small buttons
        for btn in self.btn_small_list:
            btn.setStyleSheet(self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
            btn.setEnabled(False)

        # Disable load button
        self.load_btn.setStyleSheet(
            self.btn_disabled_style.replace(self.btn_adj[0], self.btn_adj[1]))
        self.load_btn.setEnabled(False)

        # Set Metadata
        self.mbr_method_set_metadata()

        # Set thumbnail to default
        self.mbr_method_default_thumbnail()

    def shot_number_list_changed(self):

        # Signal variables
        cur_department = self.department_btn_grp.checkedButton().text()
        self.shot_number_text = self.shot_number_list.currentItem().text()

        # Default state
        if cur_department == 'Layout':

            self.shot_number_list_path = f"{self.sequence_list_path}/{self.shot_number_text}/layout"
            mbr_egn_fill_list_wdg(self.shot_number_list_path, self.department_list, content='files', reverse=True)

        elif cur_department == 'Animation':

            self.shot_number_list_path = f"{self.sequence_list_path}/{self.shot_number_text}/anim"
            mbr_egn_fill_list_wdg(self.shot_number_list_path, self.department_list, content='files', reverse=True)

        elif cur_department == 'Lighting':

            self.shot_number_list_path = f"{self.sequence_list_path}/{self.shot_number_text}/shading"
            mbr_egn_fill_list_wdg(self.shot_number_list_path, self.department_list, content='files', reverse=True)

        # Disable all small buttons
        for btn in self.btn_small_list:
            btn.setStyleSheet(self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
            btn.setEnabled(False)

        # Disable load button
        self.load_btn.setStyleSheet(
            self.btn_disabled_style.replace(self.btn_adj[0], self.btn_adj[1]))
        self.load_btn.setEnabled(False)

        # Set Metadata
        self.mbr_method_set_metadata()

        # Set thumbnail to default
        self.mbr_method_default_thumbnail()

    def department_list_changed(self):

        # Signal variables
        self.selected_items = [item.text() for item in self.department_list.selectedItems()]
        scene_file = self.department_list.currentItem().text()
        scene_path = self.shot_number_list_path
        metadata_path = f"{scene_path}/.metadata"

        # Default state
        if len(self.selected_items) > 1:

            # Disable all small buttons
            for btn in self.btn_small_list:
                btn.setStyleSheet(self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
                btn.setEnabled(False)

            # Enable move selected to old button
            self.move_selected_to_old_btn.setStyleSheet(
                self.btn_small_enabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
            self.move_selected_to_old_btn.setEnabled(True)

            # Disable Load button
            self.load_btn.setStyleSheet(
                self.btn_disabled_style.replace(self.btn_adj[0], self.btn_adj[1]))
            self.load_btn.setEnabled(False)

        elif len(self.selected_items) == 1:

            # Enable all small buttons
            for btn in self.btn_small_list:
                btn.setStyleSheet(self.btn_small_enabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
                btn.setEnabled(True)

            # Disable move selected to old button
            self.move_selected_to_old_btn.setStyleSheet(
                self.btn_small_disabled_style.replace(self.btn_small_adj[0], self.btn_small_adj[1]))
            self.move_selected_to_old_btn.setEnabled(False)

            # Enable load button
            self.load_btn.setStyleSheet(
                self.btn_enabled_style.replace(self.btn_adj[0], self.btn_adj[1]))
            self.load_btn.setEnabled(True)

            # Get Metadata Variables from JSON file
            last_saved_date, frame_range, file_size, artist, notes = (
                mbr_egn_get_scene_metadata_from_json(scene_file, metadata_path))

            # Sets the text in the metadata group
            self.mbr_method_set_metadata(
                last_saved_date=last_saved_date,
                frame_range=frame_range,
                file_size=file_size,
                artist=artist,
                notes=notes
            )

            # Thumbnail Path
            cur_file = self.department_list.currentItem().text()
            thumbnail_dir_path = f"{scene_path}/.thumbnail"

            # Thumbnail File String
            thumbnail_file_path = mbr_egn_get_file_name_no_extension_for_metadata(
                cur_file, thumbnail_dir_path, meta_type='thumbnail', meta_ext='jpg')

            if os.path.isfile(thumbnail_file_path):
                self.mbr_method_widget_thumbnail(thumbnail_file_path)

            else:
                # Set thumbnail to default
                self.mbr_method_default_thumbnail()

    def generate_thumbnail_btn_clicked(self):

        cur_file = self.department_list.currentItem().text()
        scene_fill, scene_file, scene_path = mbr_util_get_scene_paths()

        # Set thumbnail in thumbnail label
        self.mbr_method_set_thumbnail(cur_file, scene_file, scene_path)

    def generate_metadata_btn_clicked(self):

        # Scene variables
        cur_scene, _, _ = mbr_util_get_scene_paths()
        cur_file = self.department_list.currentItem().text()
        scene_path = f"{self.shot_number_list_path}/{cur_file}"

        # Create and edit JSON file
        last_saved_date, frame_range, file_size, artist, notes = self.mbr_method_create_and_edit_json(scene_path)

        # Sets the text in the metadata group
        self.mbr_method_set_metadata(
            last_saved_date=last_saved_date,
            frame_range=frame_range,
            file_size=file_size,
            artist=artist,
            notes=notes
        )

        # If there is an opened scene, open the original scene. If untitled, create a new untitled scene.
        if cur_scene:
            mbr_util_save_new_scene(cur_scene, replace=True)
        else:
            cmds.file(new=True, force=True)

    def version_up_btn_clicked(self):

        # Open scene file
        cur_file = self.department_list.currentItem().text()
        scene_path = f"{self.shot_number_list_path}/{cur_file}"
        mbr_egn_load_scene(scene_path)

        # Version up scene
        mbr_egn_version_up_scene()

        # Update Department List
        shot_path = self.shot_number_list_path
        mbr_egn_fill_list_wdg(shot_path, self.department_list, content='files', reverse=True)

    def subversion_up_btn_clicked(self):

        # Open scene file
        cur_file = self.department_list.currentItem().text()
        scene_path = f"{self.shot_number_list_path}/{cur_file}"
        mbr_egn_load_scene(scene_path)

        # Subversion up scene
        mbr_egn_subversion_up_scene()

        # Update Department List
        shot_path = self.shot_number_list_path
        mbr_egn_fill_list_wdg(shot_path, self.department_list, content='files', reverse=True)

    def open_directory_btn_clicked(self):

        selected_scene_item = self.department_list.currentItem()

        if selected_scene_item:
            selected_scene_name = selected_scene_item.text()
            selected_scene_path = f"{self.shot_number_list_path}/{selected_scene_name}"
            mbr_egn_open_selected_scene_directory(selected_scene_path)

    def move_selected_to_old_btn_clicked(self):

        shot_path = self.shot_number_list_path

        mbr_egn_move_selected_to_old_directory(self.selected_items, shot_path)
        mbr_egn_fill_list_wdg(shot_path, self.department_list, content='files', reverse=True)

    def load_btn_clicked(self):

        # Open scene file
        cur_file = self.department_list.currentItem().text()
        scene_path = f"{self.shot_number_list_path}/{cur_file}"
        mbr_egn_load_scene(scene_path)

    # -------------------------------------
    #
    #       Methods:
    #       Low Level
    #
    # -------------------------------------

    def mbr_method_set_metadata(self, last_saved_date=None, frame_range=None, file_size=None, artist=None, notes=None):

        # Sets the text in the metadata group
        self.metadata_last_saved_label.setText(last_saved_date or 'N/A')
        self.metadata_frame_range_label.setText(frame_range or 'N/A')
        self.metadata_file_size_label.setText(file_size or 'N/A')
        self.metadata_artist_label.setText(artist or 'N/A')
        self.metadata_notes_label.setText(notes or 'N/A')

    def mbr_method_default_thumbnail(self):

        # Set thumbnail style and options
        self.thumbnail_label.setStyleSheet("background-color: #2b2b2b;")
        self.thumbnail_label.setScaledContents(False)

        # Thumbnail icon variable
        thumbnail_icon_maya = gui.QPixmap(':/help.png')

        # Set QPixmap while keeping aspect ratio
        thumbnail_pix_scaled = thumbnail_icon_maya.scaled(
            25, 25, core.Qt.KeepAspectRatio, core.Qt.SmoothTransformation)
        self.thumbnail_label.setPixmap(thumbnail_pix_scaled)
        self.thumbnail_label.setAlignment(core.Qt.AlignCenter)

    def mbr_method_widget_thumbnail(self, thumbnail_file_path):

        # Sets the thumbnail image to the widget
        thumbnail_pixmap = gui.QPixmap(thumbnail_file_path)

        self.thumbnail_label.setPixmap(
            thumbnail_pixmap.scaled(
                self.thumbnail_label.size(), core.Qt.KeepAspectRatio, core.Qt.SmoothTransformation)
        )

    # -------------------------------------
    #
    #       Methods:
    #       High Level
    #
    # -------------------------------------

    def mbr_method_set_thumbnail(self, cur_file, scene_file, scene_path):

        # Guard check if the current opened scene is different from the scene manager selection
        if cur_file != scene_file or not scene_file:
            scene_error = mbr_helper_message_box(
                'Invalid Scene',
                'ERROR: Current opened scene and scene manager selection need to match.',
                type='critical'
            )
            scene_error.exec()
            return

        # If selected scene in manager and opened scene are the same, is safe to create the thumbnail
        else:
            # Thumbnail Path
            thumbnail_dir_path = f"{scene_path}/.thumbnail"

            # Get thumbnail path and create thumbnail folder
            thumbnail_file_path = mbr_egn_get_thumbnail_path_and_create_folder(scene_file, thumbnail_dir_path)

            # Hide NURBS curves
            mbr_util_hide_nurbs_curves_on_camera()

            # Playblast thumbnail on current frame
            mbr_util_playblast_thumbnail_on_cur_frame(thumbnail_file_path)

            # Sets the thumbnail image to the widget
            self.mbr_method_widget_thumbnail(thumbnail_file_path)

    def mbr_method_create_and_edit_json(self, scene_path):

        # Open scene file
        mbr_egn_load_scene(scene_path)

        # Scene and path variables based on new opened scene
        scene_full, scene_file, scene_path = mbr_util_get_scene_paths()
        metadata_path = f"{scene_path}/.metadata"

        # Create scene JSON
        mbr_egn_create_scene_json(metadata_path)

        # Modal window prompt for notes
        notes = self.prompt_notes('Add Note', self.metadata_notes_label.text()
                                    if self.metadata_notes_label.text() != 'N/A' else '')

        # Modify JSON notes
        mbr_egn_modify_json_notes(scene_file, metadata_path, notes)

        # Get Metadata Variables from JSON file
        last_saved_date, frame_range, file_size, artist, notes = (
            mbr_egn_get_scene_metadata_from_json(scene_file, metadata_path))

        return last_saved_date, frame_range, file_size, artist, notes

# -------------------------------------
#
#       Run Function
#
# -------------------------------------

def run():

    global MAIN_WINDOW
    if not MAIN_WINDOW or not cmds.window(q=True, exists=True):
        MAIN_WINDOW = tos_scene_manager_window(parent=mbr_util_get_maya_window())
    MAIN_WINDOW.show()