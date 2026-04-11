DROP DATABASE IF EXISTS training_pizzeria;
CREATE DATABASE IF NOT EXISTS training_pizzeria;
use training_pizzeria;

CREATE TABLE roles (
    id int primary key auto_increment,
    name VARCHAR(255) NOT NULL
);

CREATE TABLE users (
    id int primary key auto_increment,  
    username VARCHAR(255) NOT NULL,
    password VARCHAR(255) NOT NULL,
    contact_info VARCHAR(255),
    role_id INT NOT NULL,
    FOREIGN KEY (role_id ) REFERENCES roles(id) ON DELETE RESTRICT
);

CREATE TABLE orders (
    id int primary key auto_increment,
    user_id INT NOT NULL,
    order_date DATE NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0,
    status ENUM("Ожидает приготовления", "Готово", "Доставляется"),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE menu_items (
    id int primary key auto_increment,
    name VARCHAR(255) NOT NULL,
    description VARCHAR(255) NULL,
    price DECIMAL(6, 2) NOT NULL,
    image VARCHAR(255) NULL,
    category ENUM("Пицца", "Закуски", "Салаты")
);

CREATE TABLE order_items (
    id int primary key auto_increment,
    order_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES  menu_items(id) ON DELETE CASCADE
);

INSERT INTO roles(name) VALUES
("Админ"),
("Клиент"),
("Оператор"),
("Менеджер");

INSERT INTO users (username, password, role_id)
VALUES ("admin", "test", 1),
("client", "test", 2),
("operator", "test", 3),
("manager", "test", 4);

INSERT INTO menu_items (name, description, price, image, category)
VALUES
("Маргарита", "Очень вкусная пицца, обожают", 500, "Маргарита.jpg", "Пицца"),
("Греческий салат", "Салат ну такой себе", 500, "Греческий салат.jpg", "Салаты"),
("Дьябло", "Ненавижу острое", 500, "Дьябло.jpg", "Пицца");

INSERT INTO orders (user_id, order_date, total_amount, status)
VALUES
(2, "2026-04-08", 2000, "Ожидает приготовления"),
(2, "2026-04-06", 1767, "Готово"),
(2, "2026-04-09", 2000, "Доставляется");