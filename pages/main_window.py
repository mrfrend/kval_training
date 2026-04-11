from PyQt6.QtWidgets import QApplication, QWidget, QMessageBox, QDialog
from py_ui.main_window import Ui_Form
from database.dao import db
from pages.menu_item import MenuItem
from pages.menu_dialog import MenuDialog
from pages.order_item import OrderItem
from pathlib import Path
import shutil


class MainWindow(QWidget, Ui_Form):
    def __init__(self, user: dict | None = None) -> None:
        super().__init__()
        self.user = user
        self.selected = None
        self.setupUi(self)

        if self.user is None or self.user["role_id"] != 1:
            self.admin_widget.hide()

        if self.user is None or self.user["role_id"] == 2:
            self.tabWidget.setTabVisible(2, False)
            self.tabWidget.setTabVisible(3, False)

        if self.user is None:
            self.tabWidget.setTabVisible(1, False)

        self.load_menu()
        self.load_order_statuses()
        self.load_orders()

        self.addButton.clicked.connect(self.add_menu_item)
        self.updateButton.clicked.connect(self.update_menu_item)
        self.deleteButton.clicked.connect(self.delete_menu_item)
        self.statusOrderCombobox.currentIndexChanged.connect(self.load_orders)

    def add_menu_item(self):
        menu_dialog = MenuDialog()
        if menu_dialog.exec() == QDialog.DialogCode.Accepted:
            name, description, price, image_path, category = menu_dialog.get_data()
            image_name = Path(image_path).name
            shutil.copy2(image_path, f"Pizza/{image_name}")
            db.insert_menu(name, description, price, image_name, category)
            self.load_menu()
            QMessageBox.information(self, "Успех", "Добавлено новое блюдо")

    def update_menu_item(self):
        item = self.selected
        if item is None:
            QMessageBox.critical(self, "Ошибка", "Выберите блюдо для редактирования!")
            return

        menu_dialog = MenuDialog(item)
        if menu_dialog.exec() == QDialog.DialogCode.Accepted:
            name, description, price, image_path, category = menu_dialog.get_data()
            image_name = Path(image_path).name
            # Осталось ли имя файла тем же  и не тот же ли этот файл
            if item["image"] != image_name:
                shutil.copy2(image_path, f"Pizza/{image_name}")
            db.update_menu(item["id"], name, description, price, image_name, category)
            self.load_menu()
            QMessageBox.information(self, "Успех", "Отредактировано блюдо")

    def delete_menu_item(self):
        item = self.selected
        if item is None:
            QMessageBox.critical(self, "Ошибка", "Выберите блюдо для удаления!")
        else:
            db.delete("menu_items", item["id"])
            QMessageBox.information(self, "Успех", "Блюдо удалено")
            self.selected = None
            self.load_menu()

    def load_order_statuses(self):
        self.statusOrderCombobox.addItem("Все", None)
        self.statusOrderCombobox.addItem(
            "Ожидает приготовления", "Ожидает приготовления"
        )
        self.statusOrderCombobox.addItem("Готово", "Готово")
        self.statusOrderCombobox.addItem("Доставляется", "Доставляется")

    def load_orders(self):
        while self.orders_layout.count():  # Очистка layout
            widget = self.orders_layout.takeAt(0).widget()
            if widget is not None:
                widget.deleteLater()

        status = self.statusOrderCombobox.currentData()  # Получение данных фильтров

        orders = db.get_orders(status)  # Заполнение
        for order in orders:
            order_item = OrderItem(order)
            self.orders_layout.addWidget(order_item)

    def load_menu(self):
        while self.menu_layout.count():
            widget = self.menu_layout.takeAt(0).widget()
            if widget is not None:
                widget.deleteLater()

        menu = db.select("menu_items")
        for item in menu:
            menu_item = MenuItem(item)
            menu_item.clicked.connect(self.on_menu_item_clicked)
            if self.user is None:
                menu_item.hide_buttons()
            self.menu_layout.addWidget(menu_item)

    def on_menu_item_clicked(self, item: dict):
        self.selected = item


if __name__ == "__main__":
    app = QApplication([])
    wid = MainWindow()
    wid.show()
    app.exec()
