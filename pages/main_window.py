import datetime
import shutil
from pathlib import Path

from PyQt6.QtWidgets import QApplication, QDialog, QLabel, QMessageBox, QWidget

from database.dao import db
from pages.menu_dialog import MenuDialog
from pages.menu_item import MenuItem
from pages.order_item import OrderItem
from py_ui.main_window import Ui_Form


class MainWindow(QWidget, Ui_Form):
    def __init__(self, user: dict | None = None) -> None:
        super().__init__()
        self.user = user
        self.cart: list[
            list
        ] = []  # [[item_data, amount], ...] - здесь информация о товарах в корзине: item_data - данные о товаре, amount - количество. Изначально пусто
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

        if self.user is not None:
            self.load_cart()
            self.set_total_amount_cart()
            self.load_user_orders()

        self.addButton.clicked.connect(self.add_menu_item)
        self.updateButton.clicked.connect(self.update_menu_item)
        self.deleteButton.clicked.connect(
            self.delete_menu_item
        )  # Update, delete, insert коннекторы

        self.statusOrderCombobox.currentIndexChanged.connect(
            self.load_orders
        )  # коннектор для фильтрации заказов по статусу

        self.apply_orderButton.clicked.connect(
            self.apply_order
        )  # коннектор для применения заказа

    def add_menu_item(self):
        menu_dialog = MenuDialog()
        if menu_dialog.exec() == QDialog.DialogCode.Accepted:
            name, description, price, image_path, category = (
                menu_dialog.get_data()
            )  # В нашем случае, блюдо может быть без картинки,
            # поэтому пользователь может не указывать путь
            if image_path:  # Если пользователь выбрал изображение, копируем его в папку
                image_name = Path(image_path).name  # Это мы сохраняем в БД
                new_image_path = f"Pizza/{image_name}"
                if not Path(new_image_path).samefile(image_path):
                    # Проверяем, не является ли новый путь тем же файлом, что и исходный.
                    # Важно для избежания ошибок при копировании с использованием shutil.copy2
                    shutil.copy2(
                        image_path, new_image_path
                    )  # Только тогда мы можем спокойно копировать
            else:  # Если пользователь не выбрал изображение, image_name остается None
                image_name = None
            db.insert_menu(
                name, description, price, image_name, category
            )  # Вставляем блюдо в базу данных (None преобразуется в NULL)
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
            if image_path:
                image_name = Path(image_path).name
                new_image_path = f"Pizza/{image_name}"
                if item["image"] != image_name and not Path(new_image_path).samefile(
                    image_path
                ):
                    shutil.copy2(image_path, new_image_path)
            else:
                image_name = None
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
        while self.menu_layout.count():  # Очистка
            widget = self.menu_layout.takeAt(0).widget()
            if widget is not None:
                widget.deleteLater()

        menu = db.select("menu_items")  # Получение
        for item in menu:
            menu_item = MenuItem(item)
            menu_item.clicked.connect(
                self.on_menu_item_clicked
            )  # Для получения последнего нажатого товара (для редактирования и удаления)
            menu_item.addButton.clicked.connect(
                lambda checked=False, m_item=menu_item: self.on_add_to_cart(
                    m_item
                )  # m_item = menu_item = наш текущий виджет, который мы получили в текущей итерации цикла.
                # Важно, что базовый сигнал clicked передает checked - нажата ли кнопка или нет. Обычно важно для radiobutton или же checkbox, но суть в том, что это передается даже так. Поэтому его нужно указать первым, чтобы затем создать свой параметр m_item - наша карточка
            )  # При нажатии на кнопку добавить у карточки, вызываем функцию для добавления в корзину
            if self.user is None:
                menu_item.hide_buttons()
            self.menu_layout.addWidget(menu_item)

    def on_add_to_cart(self, menu_item: MenuItem):
        item_data = menu_item.item
        amount = menu_item.spinBox.value()  # Мы передаем в функцию сам виджет для того, чтобы получить правильное количество товара. Оно будет рассчитано только в момент вызова этой функции!

        # Проверяем, нет ли такого товара уже в корзине. Если есть, то тогда нам нужно добавить новое количество к уже существующему
        found_in_cart = False
        for item in self.cart:
            if item[0] == item_data:
                item[1] = item[1] + amount
                found_in_cart = True
                break

        if not found_in_cart:  # Если же товара еще не было в корзине, то добавляем его
            self.cart.append([item_data, amount])

        self.load_cart()  # Вызываем другую функцию, которая отвечает за отображание в корзине
        self.set_total_amount_cart()  # Обновляем общую сумму в корзине

    def load_cart(self):  # Переиспользуем в дальнейшем для отрисовки корзины
        print(self.cart)
        while self.user_order_layout.count():  # Очистка
            widget = self.user_order_layout.takeAt(0).widget()
            if widget is not None:
                widget.deleteLater()

        if len(self.cart) == 0:  # Если корзина пуста (длина массива = 0)
            self.user_order_layout.addWidget(QLabel("В корзине пусто."))
            return  # заканчиваем функцию, дальше тогда не идет

        for item_data, amount in self.cart:  # Добавления в layout корзины
            menu_item = MenuItem(item_data)
            menu_item.spinBox.setValue(amount)
            self.user_order_layout.addWidget(menu_item)
            menu_item.hide_add_button()  # Скрываем кнопку добавления

            menu_item.spinBox.valueChanged.connect(
                lambda value, item_data=menu_item.item: (
                    self.on_cart_item_amount_changed(value, item_data)
                )
            )

    def on_cart_item_amount_changed(self, value, item_data):
        # TODO: Обновить количество в корзине
        for item in self.cart:  # Обновляем количество товара в корзине
            if item[0] == item_data:
                item[1] = value  # Наше новое значение
                break

        self.set_total_amount_cart()  # Обновим итоговую стоимость в интерфейсе

    def get_total_amount_cart(self):  # Получение итоговой стоимости корзины
        total = 0
        for item_data, amount in self.cart:
            price = item_data["price"]
            total += price * amount

        return total

    def set_total_amount_cart(self):
        total = self.get_total_amount_cart()
        self.total_order_label.setText(f"Итоговая цена: {total:.2f} рублей")

    def on_menu_item_clicked(self, item: dict):
        self.selected = item

    def apply_order(self):
        if len(self.cart) == 0:
            QMessageBox.warning(self, "Ошибка", "Корзина пуста")
            return

        total_amount = (
            self.get_total_amount_cart()
        )  # Подготовка данных для вставки в бд
        order_date = datetime.date.today()
        user_id = self.user["id"]
        order_items = [(item_data["id"], amount) for item_data, amount in self.cart]
        # Я привел к такому виду потому, что это минимальные данные которые нужно вставить в БД для записи в order_items.
        # При условии, что order_id мы получим в процессе операции заполнения заказа
        order_id = db.create_order(
            user_id, order_date, total_amount, order_items
        )  # Создаем заказ
        QMessageBox.information(
            self, "Успех", f"Заказ успешно оформлен. Номер заказа: {order_id}"
        )

        self.cart = []  # обнуляем корзину
        self.load_cart()  # Обновляем отображение корзины
        self.set_total_amount_cart()  # Обновляем итоговую стоимость
        self.load_user_orders()  # Обновляем список заказов пользователя

    def load_user_orders(self):
        orders = db.get_user_orders(self.user["id"])
        while self.user_orders_layout.count():
            widget = self.user_orders_layout.takeAt(0).widget()
            if widget is not None:
                widget.deleteLater()

        if len(orders) == 0:
            self.user_orders_layout.addWidget(QLabel("Нет заказов"))
            return

        for order in orders:
            order_item = OrderItem(order)
            self.user_orders_layout.addWidget(order_item)


if __name__ == "__main__":
    app = QApplication([])
    wid = MainWindow()
    wid.show()
    app.exec()
