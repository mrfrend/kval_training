from PyQt6.QtWidgets import QApplication, QWidget, QMessageBox
from py_ui.main_window import Ui_Form
from database.dao import db
from pages.menu_item import MenuItem


class MainWindow(QWidget, Ui_Form):
    def __init__(self, user: dict | None = None) -> None:
        super().__init__()
        self.user = user
        self.setupUi(self)

        if self.user is None or self.user["role_id"] != 1:
            self.admin_widget.hide()

        self.load_menu()

    def load_menu(self):
        menu = db.select("menu_items")
        for item in menu:
            menu_item = MenuItem(item)
            if self.user is None:
                menu_item.hide_buttons()
            self.menu_layout.addWidget(menu_item)


if __name__ == "__main__":
    app = QApplication([])
    wid = MainWindow()
    wid.show()
    app.exec()
