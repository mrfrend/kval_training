from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog, QFileDialog
from py_ui.menu_dialog import Ui_Dialog
from database.dao import db
from pathlib import Path


class MenuDialog(QDialog, Ui_Dialog):
    def __init__(self, item: dict | None = None) -> None:
        super().__init__()
        self.setupUi(self)
        self.item = item
        if self.item is not None:
            self.set_data()
        self.categoryComboBox.addItems(["Пицца", "Закуски", "Салаты"])
        self.uploadImagebutton.clicked.connect(self.upload_image)
        self.actionButton.clicked.connect(self.accept)  # Встроенный

    def set_data(self):
        if self.item is not None:
            self.nameLineEdit.setText(self.item["name"])
            self.descriptionText.setText(self.item["description"])
            self.priceDoubleSpinBox.setValue(self.item["price"])
            self.imageLineEdit.setText(self.item["image"])
            self.categoryComboBox.setCurrentText(self.item["category"])

    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Выбор изображения", None)
        image_path = Path(file_path)
        image_name = image_path.name  # E:/pizza/test.jpg -> test.jpg
        self.imageLineEdit.setText(str(image_path))

    def get_data(self):
        name = self.nameLineEdit.text().strip()
        description = self.descriptionText.toPlainText()
        price = self.priceDoubleSpinBox.value()
        image_path = self.imageLineEdit.text()
        category = self.categoryComboBox.currentText()

        return name, description, price, image_path, category
