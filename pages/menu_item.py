from PyQt6.QtWidgets import QApplication, QWidget, QMessageBox
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QMouseEvent, QPixmap
from py_ui.menu_item import Ui_Form
from database.dao import db


class MenuItem(QWidget, Ui_Form):
    clicked = pyqtSignal(dict)

    def __init__(self, item: dict) -> None:
        super().__init__()
        self.item = item
        self.setupUi(self)
        
        if self.item['image']: # Проверяем, есть ли изображение
            image_path = f"Pizza/{self.item['image']}"
            pixmap = QPixmap(image_path).scaled(100, 100)
            self.image_label.setPixmap(pixmap)
        
        self.name.setText(self.item["name"])
        self.price.setText(str(self.item["price"]))

    def mousePressEvent(self, a0):
        self.clicked.emit(self.item)
        return super().mousePressEvent(a0)

    def hide_buttons(self):
        self.spinBox.hide()
        self.addButton.hide()

    def hide_add_button(self):
        self.addButton.hide()
