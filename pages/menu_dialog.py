from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog, QFileDialog
from py_ui.menu_dialog import Ui_Dialog
from database.dao import db
from pathlib import Path


class MenuDialog(QDialog, Ui_Dialog):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
        self.categoryComboBox.addItems(["Пицца", "Закуски", "Салаты"])
        self.uploadImagebutton.clicked.connect(self.upload_image)
        self.actionButton.clicked.connect(self.accept) # Встроенный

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
