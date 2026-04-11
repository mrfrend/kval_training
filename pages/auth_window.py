from PyQt6.QtWidgets import QApplication, QWidget, QMessageBox
from py_ui.auth_window import Ui_Form
from database.dao import db
from pages.main_window import MainWindow


class AuthWindow(QWidget, Ui_Form):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
        self.main_window = None
        self.loginButton.clicked.connect(self.login)
        self.guestButton.clicked.connect(self.guest_login)

    def login(self):
        username = self.usernameLineEdit.text().strip()
        password = self.passwordLineEdit.text().strip()

        user = db.login(username=username, password=password)

        if user is None:
            QMessageBox.critical(self, "Ошибка", "Неправильный логин или пароль")
            return

        QMessageBox.information(self, "Успех", "Авторизован")
        self.main_window = MainWindow(user)
        self.main_window.show()
        self.close()

    def guest_login(self):
        self.main_window = MainWindow()
        self.main_window.show()
        self.close()
        


if __name__ == "__main__":
    app = QApplication([])
    wid = AuthWindow()
    wid.show()
    app.exec()
