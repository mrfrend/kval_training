from PyQt6.QtWidgets import QApplication, QWidget, QMessageBox
from PyQt6.QtCore import pyqtSignal
from py_ui.order_item import Ui_Form
from database.dao import db


class OrderItem(QWidget, Ui_Form):
    def __init__(self, order: dict) -> None:
        super().__init__()
        self.order = order
        self.setupUi(self)

        self.order_id.setText(f"Заказ № {self.order['id']}")
        self.user_id.setText(f"Пользователь № {self.order['user_id']}")
        self.date_label.setText(str(self.order["order_date"]))
        self.price.setText(str(self.order["total_amount"]))
        self.status.setText(self.order["status"])
