from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog
from py_ui.menu_dialog import Ui_Dialog
from database.dao import db


class MenuDialog(QDialog, Ui_Dialog):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
    
